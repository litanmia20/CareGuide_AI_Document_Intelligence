# CareGuide AI Document Intelligence

An AI-assisted invoice document management and validation MVP.

## Features
- Invoice upload: PDF, JPG, PNG, TIFF, XLSX, XLS, CSV
- Text extraction and OCR fallback implementation
- AI-based invoice data extraction
- Invoice validation and duplicate checks
- Document listing, keyword search and details
- Manual correction and processing history
- FastAPI backend and React frontend
- SQLite database

## Technology Stack
- Python, FastAPI, SQLite
- React, Vite, JavaScript
- OpenAI API
- PyMuPDF, Tesseract OCR, Pandas

## Run Backend
```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

## Run Frontend
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Frontend: http://localhost:5173/
Backend API documentation: http://127.0.0.1:8001/docs

## Tests
Last recorded backend test result: 7 passed.

## Known Limitations
- OpenAI API extraction could not be verified in the final run because the API account had no remaining credits.
- OCR and spreadsheet extraction are implemented but not fully verified.
- Search uses keyword matching, not semantic search.
- No unmeasured accuracy claims are made.

## Security
Keep API credentials in the local .env file. Never commit API keys or secrets.
