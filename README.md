# Resume-JD Matching Platform

An AI-powered resume screening and job description matching platform that automatically analyzes candidate resumes against job descriptions using advanced NLP and vector embeddings.

## Features

- **Multi-format Resume Upload**: Support for PDF, Word documents (.docx, .doc), and image files with OCR
- **AI-Powered Analysis**: Uses GPT-4o to evaluate candidate suitability
- **Vector Embeddings**: Stores resume analyses as vector embeddings for semantic search
- **Match Scoring**: Provides a 0-100 match score with detailed reasoning
- **Strengths & Concerns**: AI-identified candidate strengths and potential concerns
- **Interview Questions**: Generates relevant interview questions for qualified candidates
- **Chat Interface**: Recruiters can chat with the AI about candidate analyses
- **History Dashboard**: View past analyses and search through all evaluations
- **Database Storage**: PostgreSQL with pgvector for efficient semantic search

## Tech Stack

### Backend
- **Framework**: FastAPI 0.111.0
- **Database**: PostgreSQL with pgvector extension
- **AI/ML**: OpenAI API (GPT-4o), Sentence-Transformers
- **Document Processing**: pdfplumber, python-docx, Pillow, pytesseract (OCR)
- **Async**: asyncpg, SQLAlchemy 2.0
- **Server**: Uvicorn

### Frontend
- **Framework**: React 18+ with TypeScript
- **Build Tool**: Vite
- **Styling**: CSS3 with custom design system
- **HTTP Client**: Axios
- **Icons**: Lucide React
- **Package Manager**: npm

### DevOps
- **Containerization**: Docker & Docker Compose
- **Database Image**: ankane/pgvector (PostgreSQL with pgvector)

## Prerequisites

### System Requirements
- Python 3.10+
- Node.js 18+ and npm
- Docker & Docker Compose
- Git

### Required API Keys
- OpenAI API key (for GPT-4o and embeddings)

### Optional (for image OCR)
- Tesseract OCR installation:
  - **Windows**: [Download installer](https://github.com/UB-Mannheim/tesseract/wiki)
  - **Mac**: `brew install tesseract`
  - **Linux**: `sudo apt-get install tesseract-ocr`

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/resume-jd.git
cd resume-jd
```

### 2. Backend Setup

#### 2.1 Create Virtual Environment

```powershell
cd backend
python -m venv .venv

# Activate virtual environment
.\.venv\Scripts\Activate.ps1
```

#### 2.2 Install Dependencies

```powershell
pip install -r requirements.txt
```


#### 2.4 Start PostgreSQL Database

```powershell
cd ..
docker-compose up -d
```

This starts a PostgreSQL database with pgvector extension on port 5433.

**Note**: On first run, the database tables will be automatically created by the FastAPI initialization (via `init_db()` in `main.py`).

#### 2.5 Run Backend Server

```powershell
cd backend
.\.venv\Scripts\Activate.ps1  # Activate venv if not already active
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs** (interactive Swagger UI)

### 3. Frontend Setup

#### 3.1 Install Dependencies

```powershell
cd frontend
npm install
```

#### 3.2 Configure API Endpoint

The frontend is configured to communicate with the backend at `http://localhost:8000`. If you need to change this, edit `frontend/src/services/api.ts`:

```typescript
export const apiClient = axios.create({
  baseURL: 'http://localhost:8000',
  // ... other config
});
```

#### 3.3 Run Frontend Development Server

```powershell
npm run dev
```

The frontend will be available at: **http://localhost:5173**

## Running the Full Application

### Development Mode (All Services)

**Terminal 1 - Database**:
```powershell
cd resume-jd
docker-compose up
```

**Terminal 2 - Backend**:
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn main:app --reload
```

**Terminal 3 - Frontend**:
```powershell
cd frontend
npm run dev
```

Then open your browser to **http://localhost:5173**

### Production Build

#### Frontend Build
```powershell
cd frontend
npm run build
# Output: dist/ directory with production-ready files
```

## API Endpoints

### Resume Analysis
- **POST** `/api/analyze` - Upload resume and analyze against job description
  - Accepts: PDF, DOCX, DOC, PNG, JPG, JPEG, GIF, BMP, TIFF
  - Returns: Structured analysis with match score, reasoning, strengths, concerns, interview questions

### Analysis History
- **GET** `/api/analyses` - List all stored analyses with search, filtering, and pagination
  - Query params: `search`, `min_score`, `sort_by`, `page`, `limit`

### Chat
- **POST** `/api/chat` - Chat with AI about candidate analyses

## Project Structure

```
resume-jd/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── requirements.txt         # Python dependencies
│   ├── .env                    # Environment variables (not in git)
│   ├── database/
│   │   ├── db.py              # Database connection & initialization
│   │   └── __init__.py
│   ├── models/
│   │   ├── resume_analysis.py # SQLAlchemy models
│   │   └── __init__.py
│   ├── routes/
│   │   ├── analyze.py         # Resume analysis endpoint
│   │   ├── chat.py            # Chat endpoint
│   │   └── __init__.py
│   ├── services/
│   │   ├── openai_service.py  # OpenAI API integration
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── validation.py      # Pydantic schemas
│   │   └── __init__.py
│   ├── rag/
│   │   ├── embeddings.py      # Vector embedding generation
│   │   ├── retriever.py       # Semantic search retriever
│   │   └── __init__.py
│   └── utils/
│       ├── pdf_parser.py      # PDF, DOCX, Image parsing
│       ├── security.py        # Security utilities
│       └── __init__.py
├── frontend/
│   ├── src/
│   │   ├── main.tsx           # React entry point
│   │   ├── App.tsx            # Main app component
│   │   ├── components/
│   │   │   ├── UploadForm.tsx     # Resume upload form
│   │   │   ├── AnalysisResult.tsx # Analysis display
│   │   │   ├── RecruiterChat.tsx  # Chat interface
│   │   │   └── HistoryDashboard.tsx # Past analyses
│   │   ├── services/
│   │   │   └── api.ts         # Axios API client
│   │   ├── types/
│   │   │   └── index.ts       # TypeScript types
│   │   └── assets/            # Images and icons
│   ├── package.json           # Node dependencies
│   ├── vite.config.ts        # Vite configuration
│   └── tsconfig.json          # TypeScript configuration
├── docker-compose.yml         # Docker services configuration
└── .gitignore                # Git ignore rules
```

## Supported File Formats

### Resume Formats
| Format | Extension | Support |
|--------|-----------|---------|
| PDF | .pdf | ✅ Full support |
| Word (Modern) | .docx | ✅ Full support |
| Word (Legacy) | .doc | ✅ Full support |
| PNG Image | .png | ✅ OCR extraction |
| JPEG Image | .jpg, .jpeg | ✅ OCR extraction |
| GIF Image | .gif | ✅ OCR extraction |
| BMP Image | .bmp | ✅ OCR extraction |
| TIFF Image | .tiff | ✅ OCR extraction |

**Max File Size**: 10 MB

## Database Schema

### ResumeAnalysis Table
```
candidate_name      | VARCHAR
resume_text         | TEXT
job_description     | TEXT
match_score         | INTEGER (0-100)
reasoning           | TEXT
strengths           | ARRAY[TEXT]
concerns            | ARRAY[TEXT]
interview_questions | ARRAY[TEXT]
embedding           | vector (1536 dimensions)
created_at          | TIMESTAMP
updated_at          | TIMESTAMP
```


## Development Tips

### Hot Reload
- **Backend**: Uvicorn automatically reloads on file changes with `--reload` flag
- **Frontend**: Vite provides instant HMR (Hot Module Replacement)

### Database Management
Reset the database:
```powershell
cd backend
python reset_db.py
```

### View API Documentation
Navigate to: http://localhost:8000/docs

### TypeScript Compilation
```powershell
cd frontend
npm run build  # Compile TypeScript
npm run preview  # Preview production build
```

## Troubleshooting

### Issue: Database Connection Error
**Solution**: Ensure Docker is running and database is initialized
```powershell
docker-compose up -d
docker-compose logs db  # Check database logs
```

### Issue: OpenAI API Error
**Solution**: Verify API key is set correctly in `.env`
```powershell
# Test API key
curl -H "Authorization: Bearer $env:OPENAI_API_KEY" https://api.openai.com/v1/models
```

### Issue: CORS Errors in Frontend
**Solution**: Update `CORS_ORIGINS` in backend `.env` to include your frontend URL

### Issue: OCR Not Working
**Solution**: Install Tesseract OCR
- **Windows**: Download and install from [here](https://github.com/UB-Mannheim/tesseract/wiki)
- Then restart your backend server

### Issue: Port Already in Use
```powershell
# Find and kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

## Performance Considerations

- **Vector Embeddings**: Uses Sentence-Transformers for semantic search (slow on first query, cached thereafter)
- **Large Documents**: Files over 10 MB are rejected to prevent memory issues
- **Concurrent Requests**: FastAPI handles async requests efficiently with asyncpg

## Security Notes

- API includes prompt injection detection
- File size validation (max 10 MB)
- Database credentials should never be committed (use `.env`)
- CORS is configured to whitelist specific origins
- All user inputs are validated and sanitized

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Commit changes: `git commit -m "Add your feature"`
3. Push to branch: `git push origin feature/your-feature`
4. Open a Pull Request

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Resume templates and formatting suggestions
- [ ] Bulk resume uploads and batch processing
- [ ] Custom matching criteria and weights
- [ ] Integration with ATS systems (LinkedIn, Greenhouse, etc.)
- [ ] Resume parsing and structured data extraction
- [ ] Advanced analytics and reporting
- [ ] Mobile application

## License

This project is provided as-is for educational and commercial use.

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation in the `docs/` directory (if available)

---

**Last Updated**: May 2026
**Version**: 1.0.0
