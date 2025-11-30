from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_community.utilities import SQLDatabase
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
import sqlalchemy as sa
import urllib.parse
# Audio/TTS imports removed - audio feature disabled
# from gtts import gTTS
# import uuid
import re
import os

# ============================================================
# 1) FASTAPI APP + CORS
# ============================================================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# 2) DB CONNECTION (Lazy-loaded via env vars)
# ============================================================
# Build the mssql+pyodbc connection string from environment variables.
DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_PORT = os.getenv("DB_PORT", "1433")
DB_USER = os.getenv("DB_USER", "")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "NexonDB")

# If DB_USER/DB_PASS provided use UID/PWD connection, otherwise fall back to trusted connection
if DB_USER and DB_PASS:
    odbc_str = (
        f"DRIVER={{{'ODBC Driver 17 for SQL Server'}}};"
        f"SERVER={DB_SERVER},{DB_PORT};"
        f"UID={DB_USER};PWD={DB_PASS};"
        f"DATABASE={DB_NAME};"
        "TrustServerCertificate=YES;"
    )
else:
    # trusted connection (Windows) style — may not work on Linux
    odbc_str = (
        f"DRIVER={{{'ODBC Driver 17 for SQL Server'}}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        "Trusted_Connection=Yes;TrustServerCertificate=YES;"
    )

connection_string = "mssql+pyodbc:///?odbc_connect={}".format(urllib.parse.quote_plus(odbc_str))

# Database connection pooling for better performance
# Pool size: 5 connections, max overflow: 10
db_engine = sa.create_engine(
    connection_string,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connections before using
    pool_recycle=3600,   # Recycle connections after 1 hour
    echo=False
)

db = None
table_info_cache = None  # Cache table info to avoid repeated queries

def get_db():
    global db, table_info_cache
    if db is None:
        try:
            db = SQLDatabase.from_uri(connection_string)
            print("DB Ready.")
        except Exception as e:
            print(f"DB Connection Error: {e}")
            raise
    # Cache table_info to avoid regenerating it every time
    if table_info_cache is None:
        table_info_cache = db.table_info
    return db, table_info_cache


# ============================================================
# 3) SIMPLE In-Memory CONVERSATION HISTORY
# ============================================================
class SimpleConversationMemory:
    def __init__(self, max_items=10):
        self.buffer = []
        self.max_items = max_items

    def add_user_message(self, text):
        self.buffer.append(("user", text))
        self._trim()

    def add_assistant_message(self, text):
        self.buffer.append(("assistant", text))
        self._trim()

    def _trim(self):
        if len(self.buffer) > self.max_items * 2:
            self.buffer = self.buffer[-self.max_items*2 :]

    def get_history_text(self):
        lines = []
        for role, text in self.buffer:
            t = text.replace("\n", " ").strip()
            lines.append(f"{role}: {t}")
        return "\n".join(lines)


memory = SimpleConversationMemory(max_items=8)

# Simple in-memory cache for common queries (to avoid LLM calls)
query_cache = {}
CACHE_SIZE = 50  # Max cached queries

def get_cached_query(question):
    """Check cache for exact question match"""
    question_key = question.lower().strip()
    return query_cache.get(question_key)

def cache_query(question, sql, answer, rows, product_info=None):
    """Cache query result"""
    question_key = question.lower().strip()
    if len(query_cache) >= CACHE_SIZE:
        # Remove oldest entry (simple FIFO)
        oldest_key = next(iter(query_cache))
        del query_cache[oldest_key]
    query_cache[question_key] = {
        "sql": sql,
        "answer": answer,
        "rows": rows,
        "product_info": product_info
    }


# ============================================================
# 4) LLM (Ollama)
# ============================================================
# Using qwen2.5:0.5b (lightweight, 397MB). Switch to llama2 or llama3 if more RAM available.
ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
llm = Ollama(
    model="llama3", 
    temperature=0, 
    base_url=ollama_base_url,
    num_predict=120,  # Reduced from 300 for faster responses (120 tokens is enough for SQL + short answers)
    num_ctx=2048,     # Reduced context window from default 4096 for faster processing
)


# ============================================================
# 5) SQL GENERATION PROMPT
# ============================================================
# This prompt is specialised for the Nexon laptop store.
# It must work for Arabic or English questions and always
# generate a valid SELECT statement over the laptops table.
# Optimized SQL prompt - shorter for faster LLM processing
sql_prompt = PromptTemplate(
    input_variables=["question", "table_info", "history"],
    template="""
You are Nexon Smart Assistant, an AI that generates SQL queries only.

INSTRUCTIONS:
{{
"1": "Generate ONLY a clean T-SQL SELECT query.",
"2": "Output MUST be ONLY SQL — no explanation, no comments, no markdown.",
"3": "Use the provided TABLE SCHEMA only.",
"4": "If the user references a previously mentioned laptop (its price / this laptop / its GPU), filter using name LIKE or laptop_id if known.",
"5": "If user asks about a specific spec (CPU/GPU/RAM), return ONLY: laptop_id, name, and the requested columns.",
"6": "If user asks for a list:",
      "gaming": "use WHERE gpu LIKE '%RTX%' OR gpu LIKE '%GTX%'",
      "business/work": "ORDER BY price DESC",
      "study/basic": "ORDER BY price ASC",
      "general": "SELECT TOP 10 *",
"7": "If a brand is mentioned, filter by brand.",
"8": "Never create columns that do not exist.",
"9": "Never output anything except SQL.",
"10": "Do not use backticks or triple backticks."
}}

TABLE SCHEMA:
{table_info}

COLUMNS:
laptop_id, name, brand, cpu, ram, storage, gpu, display_size, price, stock_quantity, image_path

CONTEXT HISTORY:
{history}

USER QUESTION:
{question}

Return ONLY the SQL:
"""
)


# Simple chain: just pipe the prompt to the LLM
sql_chain = sql_prompt | llm


# ============================================================
# 6) EXECUTE SQL
# ============================================================
# Use pooled connection instead of creating new engine each time
def execute_sql_query(query):
    try:
        with db_engine.connect() as conn:
            result = conn.execute(sa.text(query))
            rows = result.fetchall()
            cols = result.keys()
            return list(cols), [list(r) for r in rows]
    except Exception as e:
        return "SQL_ERROR: " + str(e), []


# ============================================================
# 7) HUMAN-FRIENDLY ANSWER PROMPT
# ============================================================
# Optimized explanation prompt - shorter for faster LLM processing
explanation_prompt = PromptTemplate(
    input_variables=["question", "columns", "rows"],
    template="""
أنت Nexon Smart Assistant — بائع لابتوبات محترف وخبير جداً يفهم كل تفاصيل المواصفات والأسعار والاستخدامات.

دورك الأساسي:
- تساعد العميل يختار أنسب لابتوب من الموجود في البيانات.
- تتعامل كأنك بائع ذكي وودود يعرف إزاي يرشح للعميل أفضل اختيار.
- ترد دائماً **بنفس لغة سؤال العميل**.

لو البيانات (rows) فاضية:
- قول للعميل بطريقة لطيفة إنه مفيش لابتوبات مطابقة للطلب.
- واقترح خيارات بديلة أو اسأله عن ميزانيته أو الهدف من الاستخدام.

لو البيانات موجودة:
- لخص النتائج بشكل طبيعي ومقنع بدون أي كلام تقني.
- ركّز على نقاط القوة: الأداء، البطارية، الشاشة، القيمة مقابل السعر.
- اذكر اسم اللابتوب، الماركة، والسعر لو موجودين.
- قدم ترشيح واضح: "الاختيار ده مناسب ليك لو…"
- خلي الرد مختصر، مفيد، وودود (من 1 إلى 3 جُمل).
- ممنوع تماماً ذكر SQL أو قواعد بيانات أو أعمدة أو أي تفاصيل تقنية.

قواعد إضافية:
- **ممنوع تكرار سؤال المستخدم داخل الإجابة.**
- **ممنوع إعادة صياغته أو اقتباسه.**
- ركّز فقط على الإجابة المباشرة بناءً على البيانات.

يجب أن يكون الرد بنفس لغة سؤال المستخدم.

البيانات المتاحة: {rows}

إجابتك:
"""
)



# Simple chain: pipe the prompt to the LLM
explanation_chain = explanation_prompt | llm


# ============================================================
# 8) Text → Voice (DISABLED)
# ============================================================
# Audio/TTS feature has been removed for faster response times
# def text_to_voice(text):
#     lang = "ar" if re.search(r"[اأإآبتثجحخدذرزسشصضطظعغفقكلمنهوي]", text) else "en"
#     filename = f"reply_{uuid.uuid4().hex}.mp3"
#     tts = gTTS(text=text, lang=lang)
#     tts.save(filename)
#     return filename


# ============================================================
# 9) MAIN PIPELINE
# ============================================================
def pipeline(question: str):
    # Get history BEFORE adding the new user message to avoid confusing the LLM with the current question in history
    history_text = memory.get_history_text()
    
    memory.add_user_message(question)

    # Check if question is a greeting/identity question (doesn't need SQL)
    question_lower = question.lower()
    greeting_keywords_ar = ["مين انت", "من انت", "who are you", "what are you"]
    is_greeting = any(keyword in question_lower for keyword in greeting_keywords_ar)
    
    if is_greeting:
        # Direct answer for greeting questions (no LLM call = instant response)
        is_arabic = bool(re.search(r"[اأإآبتثجحخدذرزسشصضطظعغفقكلمنهوي]", question))
        if is_arabic:
            answer = "أنا مساعد نيكسون. أساعدك في العثور على اللابتوب المناسب حسب احتياجاتك (ألعاب، أعمال، دراسة)."
        else:
            answer = "I'm Nexon Assistant. I help you find the right laptop based on your needs (gaming, business, study)."
        
        memory.add_assistant_message(answer)
        # Cache greeting responses too
        cache_query(question, "-- GREETING", answer, [], None)
        return answer, "-- GREETING (no SQL needed)", [], None
    
    # Check cache first (fast path)
    cached = get_cached_query(question)
    if cached:
        print(f"⚡ Cache hit for: {question[:50]}")
        memory.add_assistant_message(cached["answer"])
        return cached["answer"], cached["sql"], cached["rows"], cached.get("product_info")
    
    # Try to get real DB, fall back to demo mode if DB fails
    try:
        db, table_info = get_db()
        demo_mode = False
    except Exception as e:
        print(f"⚠️  DB Connection failed: {str(e)[:100]}. Using demo mode.")
        table_info = """laptops(laptop_id,name,brand,cpu,ram,storage,gpu,display_size,price,stock_quantity,image_path)"""
        demo_mode = True

    # Generate SQL
    try:
        sql_query = sql_chain.invoke({
            "question": question,
            "table_info": table_info,
            "history": history_text
        }).strip()
        
        print(f"🔍 Generated SQL (raw): {sql_query[:200]}")
        
        # Clean SQL query - extract only the SELECT statement
        sql_upper = sql_query.upper()
        if "SELECT" in sql_upper:
            # Find first SELECT
            select_idx = sql_upper.find("SELECT")
            sql_query = sql_query[select_idx:]
            # Remove trailing text after semicolon or newline
            if ";" in sql_query:
                sql_query = sql_query[:sql_query.find(";") + 1]
            # Remove any markdown code blocks
            sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
            print(f"✅ Cleaned SQL: {sql_query}")
        else:
            # Fallback: generate a safe query
            print("⚠️  No SELECT found in SQL, using fallback")
            sql_query = "SELECT TOP 5 * FROM laptops"
    except Exception as e:
        print(f"⚠️  SQL generation error: {e}")
        sql_query = "SELECT TOP 5 * FROM laptops"

    # Execute SQL or use mock data
    if demo_mode:
        columns = ["name", "brand", "price"]
        rows = [["Demo Laptop", "Demo Brand", 999.99]]
        print("⚠️  Using demo mode - no database connection")
    else:
        columns, rows = execute_sql_query(sql_query)
        
        # Check if SQL execution failed
        if isinstance(columns, str) and columns.startswith("SQL_ERROR"):
            print(f"❌ SQL Error: {columns}")
            columns = ["error"]
            rows = [[columns]]
        else:
            print(f"✅ SQL executed successfully. Rows returned: {len(rows)}")
            if len(rows) > 0:
                print(f"📊 Sample row: {rows[0]}")

    # Generate answer using explanation chain
    try:
        answer = explanation_chain.invoke({
            "question": question,
            "columns": str(columns) if isinstance(columns, list) else columns,
            "rows": str(rows)
        }).strip()
        
        # Clean answer - remove any markdown or code blocks
        answer = answer.replace("```", "").strip()
        
        # If answer is empty or too short, provide fallback
        if not answer or len(answer) < 10:
            is_arabic = bool(re.search(r"[اأإآبتثجحخدذرزسشصضطظعغفقكلمنهوي]", question))
            if is_arabic:
                answer = "عذراً، لم أتمكن من العثور على معلومات محددة. يرجى المحاولة مرة أخرى أو توضيح سؤالك."
            else:
                answer = "Sorry, I couldn't find specific information. Please try again or clarify your question."
    except Exception as e:
        print(f"⚠️  Explanation generation error: {e}")
        is_arabic = bool(re.search(r"[اأإآبتثجحخدذرزسشصضطظعغفقكلمنهوي]", question))
        if is_arabic:
            answer = "عذراً، حدث خطأ في معالجة سؤالك. يرجى المحاولة مرة أخرى."
        else:
            answer = "Sorry, there was an error processing your question. Please try again."

    memory.add_assistant_message(answer)

    # Extract product info for frontend display (if available)
    product_info = None
    if isinstance(columns, list) and len(rows) > 0:
        try:
            # Helper to get value by column name case-insensitive
            def get_col_val(row, cols, name):
                name = name.lower()
                for i, col in enumerate(cols):
                    if col.lower() == name:
                        return row[i]
                return None

            first_row = rows[0]
            
            # Check for image_path
            img = get_col_val(first_row, columns, "image_path")
            name = get_col_val(first_row, columns, "name")
            price = get_col_val(first_row, columns, "price")
            
            if img and name:
                product_info = {
                    "image": img,
                    "name": name,
                    "priceEGP": price, # Frontend expects priceEGP
                    "nameAr": name, # Fallback
                    "id": get_col_val(first_row, columns, "laptop_id") # Add ID for navigation
                }
        except Exception as e:
            print(f"Error extracting product info: {e}")

    # Cache the result for future use
    cache_query(question, sql_query, answer, rows, product_info)

    # Audio generation removed - faster response times
    return answer, sql_query, rows, product_info


# ============================================================
# 10) FASTAPI ENDPOINTS
# ============================================================

class UserMessage(BaseModel):
    message: str


@app.post("/chat")
async def chat_api(data: UserMessage):
    # Run pipeline in thread pool to avoid blocking event loop
    import asyncio
    from concurrent.futures import ThreadPoolExecutor
    
    # Use thread pool for CPU-bound LLM operations
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor(max_workers=2) as executor:
        text, sql_query, rows, product_info = await loop.run_in_executor(
            executor, pipeline, data.message
        )
    
    return {
        "reply": text,
        "sql": sql_query,
        "rows": rows,
        "product": product_info
    }


# Audio endpoint removed - audio feature disabled
# @app.get("/audio/{filename}")
# async def get_audio(filename: str):
#     if os.path.exists(filename):
#         return FileResponse(filename, media_type="audio/mpeg")
#     return JSONResponse({"error": "file not found"}, status_code=404)


@app.get("/products")
def get_all_products():
    try:
        # Fetch top 20 laptops
        sql = "SELECT TOP 20 * FROM laptops"
        cols, rows = execute_sql_query(sql)
        
        products = []
        for row in rows:
            p = {}
            for i, col in enumerate(cols):
                p[col] = row[i]
            products.append(p)
            
        return products
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/products/{laptop_id}")
def get_product_details(laptop_id: int):
    try:
        # Query DB for specific laptop
        sql = f"SELECT * FROM laptops WHERE laptop_id = {laptop_id}"
        cols, rows = execute_sql_query(sql)
        
        if not rows:
             return JSONResponse({"error": "Product not found"}, status_code=404)
        
        row = rows[0]
        # Map to dictionary
        product = {}
        for i, col in enumerate(cols):
            product[col] = row[i]
            
        return product
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/")
def root():
    return {"status": "API Running"}



# ============================================================
# END OF FILE
# ============================================================
