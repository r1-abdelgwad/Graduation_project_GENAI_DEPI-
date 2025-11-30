# Integration Summary - Nexon Chatbot Backend Connection

## ✅ What Was Fixed

### 1. Frontend API Connection ✅

**Files Created/Updated:**
- ✅ `external/Nexon/frontend/src/components/services/apiClient.js` - Centralized API client with configurable base URL
- ✅ `external/Nexon/frontend/src/components/services/chatService.js` - Chat service functions (`sendChatMessage`, `buildAudioUrl`)
- ✅ `external/Nexon/frontend/src/components/chat/NexonAssistant.jsx` - Updated to use `chatService` instead of direct `fetch`

**Key Changes:**
- Frontend now uses `axios` via `apiClient` for consistent API calls
- API base URL configurable via `VITE_API_URL` environment variable (defaults to `http://localhost:8000`)
- Proper error handling and audio URL building
- CORS already handled by backend middleware

### 2. Backend Laptop-Specific Prompts ✅

**File Updated:**
- ✅ `main.py` - SQL generation prompt updated for laptop queries

**Key Changes:**
- SQL prompt now understands:
  - Arabic gaming queries: "للألعاب" → filters for RTX/GTX/Radeon GPUs
  - Business queries: "للعمل" → general laptops ordered by price
  - Study queries: "للدراسة" → cheaper laptops first
- Explanation prompt already handles Arabic/English language matching
- Database connection still uses `atliq_tshirts_SQLServer` database (laptops table added to same DB)

### 3. Database Schema ✅

**File Updated:**
- ✅ `add_laptops_table.sql` - Complete laptops table schema with sample data

**Schema:**
```sql
laptops (
    laptop_id INT PRIMARY KEY,
    name NVARCHAR(150),
    brand NVARCHAR(50),
    cpu NVARCHAR(100),
    ram NVARCHAR(50),
    storage NVARCHAR(100),
    gpu NVARCHAR(100),
    display_size NVARCHAR(50),
    price DECIMAL(10, 2),
    stock_quantity INT,
    image_path NVARCHAR(255)
)
```

**Sample Data:**
- 6 laptops including gaming models (Lenovo Legion 5 Pro, Asus ROG Zephyrus G14)
- Business laptops (Dell XPS 13, Lenovo ThinkPad)
- Budget options (Acer Swift 3, HP Pavilion)

### 4. Docker Configuration ✅

**File Updated:**
- ✅ `docker-compose.yml` - Added `VITE_API_URL` environment variable for nexon service

**Key Changes:**
- Frontend container now has `VITE_API_URL=http://api:8000` for Docker network communication
- Backend and frontend on same Docker network (`grad-network`)

### 5. Testing & Documentation ✅

**Files Created:**
- ✅ `TESTING_GUIDE.md` - Comprehensive testing guide with curl commands and debugging steps
- ✅ `test_backend.sh` - Automated test script for backend endpoints

---

## 🚀 Quick Start Guide

### Step 1: Setup Database

```bash
# Run SQL script to create laptops table
sqlcmd -S localhost,1433 -U SA -P "YourStrong!Passw0rd" \
  -d atliq_tshirts_SQLServer -i add_laptops_table.sql
```

Or use Azure Data Studio / SSMS to execute `add_laptops_table.sql`.

### Step 2: Start Backend

```bash
# Option A: Direct Python
cd /home/basant/Desktop/AI\ Apps/grad_Project_DEPI
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Option B: Docker Compose
docker compose up api
```

Verify backend is running:
```bash
curl http://localhost:8000/
# Should return: {"status": "API Running"}
```

### Step 3: Start Frontend

```bash
cd external/Nexon/frontend

# Install dependencies (first time only)
npm install

# Start dev server
npm run dev
```

Frontend will be available at `http://localhost:5173`

### Step 4: Test Integration

**Option A: Use test script**
```bash
./test_backend.sh
```

**Option B: Manual testing**
```bash
# Test backend directly
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "عايزة لابتوب للألعاب"}'

# Test frontend
# 1. Open http://localhost:5173
# 2. Open DevTools (F12) → Network tab
# 3. Click chat bubble → Type: "عايزة لابتوب للألعاب"
# 4. Verify request shows 200 OK
```

---

## 📁 File Structure

```
grad_Project_DEPI/
├── main.py                          # FastAPI backend (UPDATED)
├── add_laptops_table.sql            # Database migration script (UPDATED)
├── docker-compose.yml               # Docker config (UPDATED)
├── test_backend.sh                  # Test script (NEW)
├── TESTING_GUIDE.md                 # Testing documentation (NEW)
├── INTEGRATION_SUMMARY.md           # This file (NEW)
└── external/Nexon/frontend/
    └── src/
        └── components/
            ├── services/
            │   ├── apiClient.js     # API client (NEW)
            │   └── chatService.js   # Chat service (NEW)
            └── chat/
                └── NexonAssistant.jsx  # Chatbot component (UPDATED)
```

---

## 🔧 Configuration

### Frontend Environment Variables

Create `external/Nexon/frontend/.env` (optional, defaults work for local dev):

```bash
# For local development
VITE_API_URL=http://localhost:8000

# For Docker Compose (if frontend needs to reach backend container)
# VITE_API_URL=http://api:8000
```

**Note:** Vite requires restart after creating/modifying `.env` file.

### Backend Environment Variables

Backend uses these environment variables (already set in `docker-compose.yml`):

- `DB_SERVER` - SQL Server hostname (default: "localhost")
- `DB_PORT` - SQL Server port (default: "1433")
- `DB_USER` - SQL Server username (default: "SA")
- `DB_PASS` - SQL Server password
- `DB_NAME` - Database name (default: "atliq_tshirts_SQLServer")
- `OLLAMA_BASE_URL` - Ollama API URL (default: "http://localhost:11434")

---

## 🐛 Troubleshooting

### Issue: "عذراً، حدث خطأ في الاتصال" (Connection error)

**Checklist:**
1. ✅ Backend running? `curl http://localhost:8000/`
2. ✅ Frontend running? Open `http://localhost:5173`
3. ✅ CORS enabled? Backend already has CORS middleware
4. ✅ Network tab shows request? Check DevTools → Network
5. ✅ API URL correct? Check `apiClient.js` or `.env` file

**Solution:**
- Restart both backend and frontend
- Check browser console for errors
- Verify `VITE_API_URL` in `.env` matches backend URL

### Issue: Backend returns SQL errors

**Checklist:**
1. ✅ Database connected? Check backend logs
2. ✅ `laptops` table exists? Run `SELECT TOP 1 * FROM laptops;`
3. ✅ Ollama running? `curl http://localhost:11434/api/tags`

**Solution:**
- Run `add_laptops_table.sql` to create table
- Verify database connection string in backend logs
- Check Ollama is running with `qwen2.5:0.5b` model

### Issue: Arabic queries return English replies

**Solution:**
- Backend explanation prompt already handles language matching
- If issue persists, check LLM model supports Arabic (qwen2.5:0.5b does)
- Verify question contains Arabic characters

---

## ✅ Verification Checklist

- [ ] Database `laptops` table created and populated
- [ ] Backend responds to `curl http://localhost:8000/`
- [ ] Backend `/chat` endpoint returns JSON with `reply` field
- [ ] Frontend loads at `http://localhost:5173`
- [ ] Chatbot UI appears (chat bubble icon)
- [ ] Network tab shows POST to `http://localhost:8000/chat`
- [ ] Arabic query → Arabic reply
- [ ] Gaming query ("للألعاب") → Returns RTX/GTX laptops
- [ ] Audio file plays (or at least URL is accessible)

---

## 📚 Additional Resources

- **Testing Guide**: See `TESTING_GUIDE.md` for detailed testing steps
- **Backend API Docs**: `http://localhost:8000/docs` (Swagger UI)
- **Frontend Dev Server**: `http://localhost:5173`

---

## 🎯 Expected Behavior

When user types **"عايزة لابتوب للألعاب"**:

1. ✅ Frontend sends `POST http://localhost:8000/chat` with `{"message": "عايزة لابتوب للألعاب"}`
2. ✅ Backend LLM generates SQL: `SELECT * FROM laptops WHERE gpu LIKE '%RTX%' OR ...`
3. ✅ Backend executes SQL and gets rows (Lenovo Legion 5 Pro, Asus ROG Zephyrus G14)
4. ✅ Backend LLM generates Arabic reply: "عندنا لابتوبات للألعاب مثل..."
5. ✅ Backend generates TTS audio file
6. ✅ Backend returns: `{"reply": "...", "audio": "/audio/reply_xxx.mp3", ...}`
7. ✅ Frontend displays Arabic reply in chat UI
8. ✅ Frontend plays audio file (if browser allows)

---

## 📝 Notes

- **Database**: Uses existing `atliq_tshirts_SQLServer` database, adds `laptops` table
- **Language**: Fully bilingual - Arabic queries get Arabic replies, English gets English
- **CORS**: Already configured in backend, no changes needed
- **Audio**: Generated using `gTTS` (Google Text-to-Speech), supports Arabic
- **LLM**: Uses `qwen2.5:0.5b` via Ollama (lightweight, 397MB)

---

## 🎉 Success!

If all checks pass, your Nexon chatbot is now fully integrated with the FastAPI backend! Users can ask about laptops in Arabic or English, and the chatbot will query the database and respond appropriately.

