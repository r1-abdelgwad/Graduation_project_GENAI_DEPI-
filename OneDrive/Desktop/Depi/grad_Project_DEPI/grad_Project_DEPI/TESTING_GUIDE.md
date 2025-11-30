# Testing & Debugging Guide - Nexon Chatbot Integration

This guide helps you verify that the FastAPI backend and Nexon React frontend are communicating correctly.

## Prerequisites

1. **Backend running**: FastAPI at `http://localhost:8000`
2. **Frontend running**: React/Vite at `http://localhost:5173`
3. **Database**: SQL Server with `laptops` table created and populated
4. **Ollama**: Running with `qwen2.5:0.5b` model

---

## Step 1: Verify Database Setup

### 1.1 Create the laptops table

Run the SQL script:

```bash
# Option 1: Using sqlcmd (if installed)
sqlcmd -S localhost,1433 -U SA -P "YourStrong!Passw0rd" -d atliq_tshirts_SQLServer -i add_laptops_table.sql

# Option 2: Using Azure Data Studio / SSMS
# Open add_laptops_table.sql and execute it
```

### 1.2 Verify data exists

```sql
SELECT TOP 5 name, brand, price, gpu FROM laptops;
```

Expected output: Should show 6 laptops including Lenovo Legion 5 Pro and Asus ROG Zephyrus G14 (gaming laptops).

---

## Step 2: Test Backend API Directly

### 2.1 Test root endpoint

```bash
curl http://localhost:8000/
```

**Expected response:**
```json
{"status": "API Running"}
```

### 2.2 Test /chat endpoint with Arabic query

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "عايزة لابتوب للألعاب"}'
```

**Expected response structure:**
```json
{
  "reply": "عندنا لابتوبات للألعاب مثل Lenovo Legion 5 Pro و Asus ROG Zephyrus G14...",
  "audio": "/audio/reply_xxxxx.mp3",
  "sql": "SELECT TOP 5 * FROM laptops WHERE gpu LIKE '%RTX%' OR gpu LIKE '%GTX%'...",
  "rows": [[...], [...]]
}
```

### 2.3 Test with English query

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What laptops are available?"}'
```

**Expected:** English reply with list of laptops.

### 2.4 Test audio endpoint

After getting a response, test the audio file:

```bash
# Replace xxxxx with actual filename from response
curl http://localhost:8000/audio/reply_xxxxx.mp3 --output test_audio.mp3
```

**Expected:** Downloads an MP3 file that plays Arabic TTS.

---

## Step 3: Test Frontend Connection

### 3.1 Start frontend dev server

```bash
cd external/Nexon/frontend
npm install  # First time only
npm run dev
```

### 3.2 Open browser DevTools

1. Open `http://localhost:5173` in Chrome/Firefox
2. Press `F12` to open DevTools
3. Go to **Network** tab
4. Filter by `XHR` or `Fetch`

### 3.3 Test chatbot

1. Click the chat bubble icon (bottom-right)
2. Type: `عايزة لابتوب للألعاب`
3. Click "إرسال" (Send)

### 3.4 Verify network request

In DevTools Network tab, you should see:

- **Request URL**: `http://localhost:8000/chat`
- **Method**: `POST`
- **Status**: `200 OK`
- **Request Payload**: `{"message": "عايزة لابتوب للألعاب"}`
- **Response**: JSON with `reply`, `audio`, `sql`, `rows`

### 3.5 Check console for errors

In DevTools **Console** tab, look for:
- ✅ No red errors
- ✅ Audio playback may show a warning (browser autoplay policy) - this is normal

---

## Step 4: Common Issues & Solutions

### Issue 1: "عذراً، حدث خطأ في الاتصال" (Connection error)

**Possible causes:**

1. **Backend not running**
   ```bash
   # Check if backend is running
   curl http://localhost:8000/
   # If fails, start backend:
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **CORS error** (check Console tab)
   - Backend already has CORS enabled, but verify it's running
   - Restart backend if you just added CORS middleware

3. **Wrong API URL**
   - Check `apiClient.js` - should default to `http://localhost:8000`
   - Create `.env` file in `external/Nexon/frontend/`:
     ```
     VITE_API_URL=http://localhost:8000
     ```
   - Restart Vite dev server after creating `.env`

4. **Network error (ECONNREFUSED)**
   - Backend is not listening on port 8000
   - Check if another process is using port 8000:
     ```bash
     lsof -i :8000  # Linux/Mac
     netstat -ano | findstr :8000  # Windows
     ```

### Issue 2: Backend returns 422 Unprocessable Entity

**Cause:** Request body format is wrong.

**Solution:** Ensure frontend sends:
```json
{"message": "your question"}
```

Not:
```json
{"text": "your question"}  // WRONG
{"query": "your question"}  // WRONG
```

### Issue 3: SQL errors in backend logs

**Cause:** Database connection or table doesn't exist.

**Solution:**
1. Verify database connection:
   ```bash
   # Check environment variables
   echo $DB_SERVER $DB_NAME
   ```
2. Verify `laptops` table exists:
   ```sql
   SELECT TOP 1 * FROM laptops;
   ```
3. Check backend logs for SQL errors

### Issue 4: LLM returns invalid SQL

**Cause:** Ollama not running or wrong model.

**Solution:**
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# Pull the model if missing
ollama pull qwen2.5:0.5b
```

### Issue 5: Audio not playing

**Cause:** Browser autoplay policy or wrong audio URL.

**Solution:**
- Audio autoplay is blocked by browsers - user must interact first (click send button)
- Check audio URL in Network tab - should be `http://localhost:8000/audio/reply_xxx.mp3`
- Verify audio file exists on backend filesystem

---

## Step 5: Docker Compose Testing

If using Docker Compose:

### 5.1 Update docker-compose.yml

Add environment variable for frontend:

```yaml
nexon:
  environment:
    - NODE_ENV=production
    - VITE_API_URL=http://api:8000  # Use service name in Docker network
```

### 5.2 Rebuild and start

```bash
docker compose build
docker compose up
```

### 5.3 Test from host

```bash
# Backend
curl http://localhost:8000/

# Frontend (if exposed)
curl http://localhost:5173/
```

---

## Step 6: Verify End-to-End Flow

### Complete test scenario:

1. ✅ Database has laptops table with data
2. ✅ Backend `/chat` endpoint responds correctly
3. ✅ Frontend can reach backend (no CORS errors)
4. ✅ Chatbot sends Arabic query → Backend returns Arabic reply
5. ✅ Audio file is generated and accessible
6. ✅ Chatbot displays reply correctly

### Expected user experience:

1. User types: `عايزة لابتوب للألعاب`
2. Frontend sends POST to `http://localhost:8000/chat`
3. Backend generates SQL, executes it, returns Arabic reply
4. Frontend displays: `عندنا لابتوبات للألعاب مثل Lenovo Legion 5 Pro...`
5. Audio plays automatically (if browser allows)

---

## Quick Debug Checklist

- [ ] Backend running on port 8000?
- [ ] Frontend running on port 5173?
- [ ] Database `laptops` table exists and has data?
- [ ] Ollama running with `qwen2.5:0.5b` model?
- [ ] No CORS errors in browser console?
- [ ] Network request shows 200 OK?
- [ ] Response has `reply` field with Arabic text?
- [ ] Audio URL is accessible?

---

## Additional Commands

### Check backend logs
```bash
# If running directly
tail -f logs/app.log  # or check terminal output

# If Docker
docker logs grad-project-api -f
```

### Test SQL generation manually
```python
# In Python shell
from main import sql_chain, get_db
db = get_db()
sql = sql_chain.invoke({
    "question": "عايزة لابتوب للألعاب",
    "table_info": db.table_info
})
print(sql)
```

### Verify frontend API client
```javascript
// In browser console (on localhost:5173)
import('./src/components/services/apiClient.js').then(m => {
  console.log('API Base URL:', m.API_BASE_URL);
});
```

---

## Success Criteria

✅ **Backend test**: `curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"message": "test"}'` returns JSON with `reply` field

✅ **Frontend test**: Chatbot sends message → Network tab shows 200 OK → Reply appears in chat UI

✅ **Arabic test**: Arabic query → Arabic reply (not English)

✅ **Gaming filter test**: "عايزة لابتوب للألعاب" → Returns laptops with RTX/GTX GPUs

---

## Need Help?

1. Check backend logs for SQL errors
2. Check browser console for JavaScript errors
3. Check Network tab for HTTP errors
4. Verify all services are running (backend, frontend, database, Ollama)

