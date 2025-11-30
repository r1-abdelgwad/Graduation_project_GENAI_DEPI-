# Running the Nexon Laptop Shop Project

## Quick Start

### 1. Prerequisites Check
```bash
# Ollama should already be running (you can verify with):
ps aux | grep ollama
# You should see: ollama serve running

# Docker should be installed
docker --version
```

### 2. Start the Application
```bash
cd /home/basant/Desktop/AI\ Apps/grad_Project_DEPI

# Start all services
docker compose up -d
```

### 3. Access the Application
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### 4. Test the Chatbot
1. Open http://localhost:5173
2. Click the chat bubble (💬) in the bottom right
3. Ask questions like:
   - "Do you have any HP laptops?"
   - "Show me gaming laptops"
   - "عايزة لابتوب للألعاب"

## Services Status
Check if all services are running:
```bash
docker ps
```

You should see:
- `grad-project-api` (Backend)
- `grad-project-nexon` (Frontend)
- `grad-project-mssql` (Database)

## Stopping the Application
```bash
docker compose down
```

## Viewing Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f api
```

## Troubleshooting

### Chatbot Connection Error
1. Verify Ollama is running: `ps aux | grep ollama`
2. Check API logs: `docker logs grad-project-api`
3. Restart API: `docker compose restart api`

### Database Issues
Wait 10-15 seconds after starting for SQL Server to initialize.

### Rebuild After Changes
```bash
docker compose up --build -d
```

## Current Configuration
- **LLM Model**: qwen2.5:0.5b (fast, lightweight)
- **Database**: SQL Server 2019
- **Frontend**: React + Vite + TailwindCSS
- **Backend**: FastAPI + LangChain
