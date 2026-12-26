# Architecture and Database Notes

## Architecture
```mermaid
flowchart LR
 U[User] --> FE[React + Vite Dashboard]
 FE -->|HTTP /api| API[FastAPI REST API]
 API --> DP[Document Processor]
 DP --> PDF[Digital PDF Text]
 DP --> OCR[OCR Fallback / Tesseract]
 DP --> XLS[Excel / CSV Parser]
 API --> AI[LLM Invoice Extractor]
 AI --> VAL[Validation Rules]
 DP --> DB[(SQLite)]
 AI --> DB
 VAL --> DB
 API --> DB
 DB --> API
 API --> FE
```

## API endpoints
- `GET /`, `GET /health`
- `POST /api/v1/documents/upload`
- `GET /api/v1/documents`
- `GET /api/v1/documents/search?keyword=...`
- `GET /api/v1/documents/{document_id}`
- `GET /api/v1/documents/{document_id}/history`
- `PUT /api/v1/documents/{document_id}/correction`
- `POST /api/v1/documents/{document_id}/reprocess`

## Logical database entities
- **documents:** document metadata, processing status, extracted text, structured invoice data, validation results, timestamps.
- **processing_history:** processing/correction events linked to a document, including status/error context and event timestamps.

This is a logical summary. `app/database.py` in the repository is authoritative for exact column definitions.
