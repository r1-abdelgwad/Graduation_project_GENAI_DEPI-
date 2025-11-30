# Grad Project DEPI - FastAPI LLM SQL Query Application

A FastAPI-based application that uses LangChain and Ollama to convert natural language questions into SQL queries, execute them against a SQL Server database, and provide human-friendly responses with text-to-speech capabilities.

## Features

- **Natural Language to SQL**: Convert user questions to SQL queries using Ollama LLM
- **Multi-language Support**: Supports both English and Arabic
- **Text-to-Speech**: Generates audio responses in the appropriate language
- **Conversation Memory**: Maintains conversation history for context-aware responses
- **CORS Enabled**: Ready for frontend integration

## Prerequisites

### Local Setup
- Python 3.12+
- Virtual environment (ai_env)
- SQL Server with ODBC Driver 17
- Ollama (with llama3 model)

### Docker Setup
- Docker
- Docker Compose

## Installation & Running

### Option 1: Local Setup

1. Activate the virtual environment:
```bash
source ~/Desktop/AI\ Apps/ai_env/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### Option 2: Docker Setup

1. Build and run with Docker Compose:
```bash
docker-compose up --build
```

2. Access the API:
```bash
curl http://localhost:8000
```

3. To stop the container:
```bash
docker-compose down
```

## API Endpoints

### GET /
Health check endpoint
```bash
curl http://localhost:8000/
```

### POST /chat
Send a user message and get a response
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me black t-shirts"}'
```

Response:
```json
{
  "reply": "We have 10 black t-shirts available",
  "audio": "/audio/reply_uuid.mp3",
  "sql": "SELECT COUNT(*) FROM products WHERE color='black'",
  "rows": [[10]]
}
```

### GET /audio/{filename}
Download generated audio file
```bash
curl http://localhost:8000/audio/reply_uuid.mp3 --output reply.mp3
```

## API Documentation

Visit the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Environment Variables

Create a `.env` file if needed:
```
DATABASE_URL=mssql+pyodbc://@SHERIF/atliq_tshirts_SQLServer?trusted_connection=yes&driver=ODBC+Driver+17+for+SQL+Server
OLLAMA_MODEL=llama3
```

## Database Setup

The application expects a SQL Server database with the following connection string:
```
mssql+pyodbc://@SHERIF/atliq_tshirts_SQLServer?trusted_connection=yes&driver=ODBC+Driver+17+for+SQL+Server
```

**Note**: ODBC Driver 17 for SQL Server must be installed for database connectivity.

## File Structure

```
grad_Project_DEPI/
├── main.py                 # Main FastAPI application
├── requirements.txt        # Python dependencies
├── Dockerfile             # Docker image configuration
├── docker-compose.yml     # Docker Compose configuration
├── .dockerignore          # Files to exclude from Docker image
├── SQLBD_LLM_Project.ipynb # Jupyter notebook (development)
└── SQLQuery1.sql          # SQL queries reference
```

## Project Components

### 1. **FastAPI App & CORS**
- FastAPI server with CORS middleware enabled for cross-origin requests

### 2. **Database Connection**
- Lazy-loaded SQLDatabase connection using SQLAlchemy
- Connects to SQL Server with pyodbc

### 3. **Conversation Memory**
- In-memory buffer to maintain conversation history
- Configurable max items (default: 8 pairs)

### 4. **LLM Integration**
- Ollama LLM with llama3 model
- Generates SQL queries from natural language
- Provides human-friendly explanations

### 5. **SQL Generation & Execution**
- Converts user questions to SQL using LangChain prompts
- Executes queries against the database
- Handles errors gracefully

### 6. **Text-to-Speech**
- Uses gTTS (Google Text-to-Speech)
- Auto-detects language (Arabic/English)
- Generates MP3 audio files

## Troubleshooting

### ODBC Driver Not Found (Local Setup)
If you get: `Can't open lib 'ODBC Driver 17 for SQL Server'`
- Install ODBC Driver: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
- For Linux: `apt-get install odbc-mssql-server`

### Ollama Connection Issues
- Ensure Ollama is running: `ollama serve`
- Check that llama3 model is available: `ollama pull llama3`

### Port Already in Use
- Change the port in docker-compose.yml or use: `uvicorn main:app --port 8001`

## Development

### Adding New Prompts
Edit the `sql_prompt` or `explanation_prompt` in `main.py` to customize behavior.

### Extending Conversation Memory
Modify the `SimpleConversationMemory` class to change history management.

### Testing
```bash
# In Python
import requests
response = requests.post('http://localhost:8000/chat', 
    json={'message': 'Your question here'})
print(response.json())
```

## License

[Your License Here]

## Support

For issues or questions, contact the development team.
