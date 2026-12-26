# CareGuide AI Document Intelligence — Evaluation Report

**Candidate:** Liton Mia  
**Repository:** https://github.com/litanmia20/CareGuide_AI_Document_Intelligence  
**Branch / commit:** `main` / `f40536b`  
**Date:** 26 December 2026

## 1. Executive summary
CareGuide is an MVP for invoice document intake, text extraction, structured extraction, validation, keyword search, manual correction, and processing-history review. It uses FastAPI, React/Vite, and SQLite. The dashboard displayed **Backend connected** and a snapshot of 9 documents: 4 completed and 5 failed. This is a development-state snapshot, not a controlled benchmark.

## 2. Implemented scope
- Upload workflow for PDF, JPG, PNG, TIFF, XLSX, XLS, and CSV.
- Digital PDF text extraction, OCR fallback implementation, and spreadsheet parsing implementation.
- LLM-based invoice extraction workflow.
- Validation for required fields, numeric values, totals consistency, and duplicate/review conditions.
- REST endpoints for upload, listing, keyword search, details, history, manual correction, and reprocessing.
- SQLite persistence for documents and processing history.
- React dashboard for overview, upload, document listing/search, details, correction, and history.

## 3. Test evidence
| Check | Result | Qualification |
|---|---|---|
| Backend automated tests | 7 passed | Last recorded `python -m pytest -q` run. |
| Python syntax compilation | Passed | `ai_extractor.py`, `main.py`, `database.py`. |
| Backend health | Healthy | `/health` returned healthy in prior verification. |
| Frontend/backend connection | Connected | Dashboard displayed “Backend connected”. |
| Manual correction | Passed | Test invoice correction persisted. |
| Sample digital PDF | Passed | Invoice text extracted from sample PDF. |
| Dashboard snapshot | 4 completed / 5 failed | 9 development records; not a benchmark. |

## 4. Metrics not established
The task requests extraction accuracy, processing time, document success rate, and failure rate measured on a labeled dataset. A controlled labeled evaluation set and repeatable benchmark were not completed. Therefore field-level extraction accuracy, average/median processing time, benchmark document success rate, and benchmark failure rate are **not measured**. The dashboard's 4/9 and 5/9 counts must not be presented as benchmark rates.

## 5. Known limitations
1. The final live OpenAI extraction attempt returned HTTP 429 because the API account had no remaining credits. Integration code is present, but successful live extraction could not be demonstrated in the final run.
2. OCR and spreadsheet parsing are implemented but were not fully verified against representative scanned-image, multi-sheet Excel, and CSV test suites.
3. Search is keyword-based; semantic/vector search is not implemented.
4. A distributed background queue/worker infrastructure was not implemented.
5. Large-scale throughput, 1,000-page PDFs, corrupted-file resilience, and production scalability were not benchmarked.
6. SQLite is an MVP persistence choice, not a production multi-user database deployment.

## 6. Conclusion
The submission demonstrates an integrated MVP with a working dashboard, backend API, persistence, validation, manual correction, processing history, and a passing backend test suite. It does not establish production-grade extraction accuracy, throughput, semantic search, or large-scale reliability. The API quota limitation is disclosed rather than masked.

## 7. Reproduction
Backend: `python -m uvicorn app.main:app --host 127.0.0.1 --port 8001`  
Frontend: `cd frontend; npm.cmd install; npm.cmd run dev`  
Tests: `python -m pytest -q`  
API docs: http://127.0.0.1:8001/docs  
Frontend: http://localhost:5173/
