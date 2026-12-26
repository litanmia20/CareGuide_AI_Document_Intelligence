import uuid
import json
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.config import (
    UPLOAD_DIR,
    MAX_FILE_SIZE_MB,
    ALLOWED_EXTENSIONS
)
from app.database import (
    init_database,
    save_document,
    get_document,
    list_documents,
    search_documents,
    update_invoice,
    get_processing_history,
    add_processing_history
)
from app.document_processor import extract_document_text
from app.ai_extractor import extract_invoice_data
from app.validation import validate_invoice


app = FastAPI(
    title="CareGuide AI Document Intelligence",
    description="AI-powered invoice extraction and validation API",
    version="1.0.0"
)


class CorrectionRequest(BaseModel):
    invoice_data: dict


def initialize():
    init_database()


@app.on_event("startup")
def startup_event():
    initialize()


@app.get("/")
def root():
    return {
        "message": "CareGuide AI Document Intelligence API",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/v1/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    document_id = str(uuid.uuid4())
    filename = Path(file.filename or "document").name
    extension = Path(filename).suffix.lower()
    file_path = UPLOAD_DIR / f"{document_id}{extension}"

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported document format."
        )

    content = await file.read(MAX_FILE_SIZE_MB * 1024 * 1024 + 1)
    await file.close()

    if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File exceeds maximum upload size."
        )

    extracted_text = ""

    try:
        file_path.write_bytes(content)

        extracted_text = extract_document_text(filename, content)

        if not extracted_text.strip():
            raise ValueError("No readable text found in document.")

        invoice_data = extract_invoice_data(extracted_text)

        existing_documents = list_documents(limit=500)

        existing_invoices = [
            item["invoice_data"]
            for item in existing_documents
            if item.get("invoice_data")
        ]

        validation_result = validate_invoice(
            invoice_data,
            existing_invoices
        )

        save_document(
            document_id=document_id,
            filename=filename,
            status="completed",
            extracted_text=extracted_text,
            invoice_data=invoice_data,
            validation_result=validation_result
        )

        return {
            "document_id": document_id,
            "filename": filename,
            "status": "completed",
            "extracted_text": extracted_text,
            "invoice_data": invoice_data,
            "validation": validation_result
        }

    except Exception as error:
        error_message = str(error)

        save_document(
            document_id=document_id,
            filename=filename,
            status="failed",
            extracted_text=extracted_text,
            invoice_data=None,
            validation_result={"error": error_message}
        )

        add_processing_history(
            document_id,
            "processing_failed",
            error_message
        )

        raise HTTPException(
            status_code=502,
            detail={
                "document_id": document_id,
                "filename": filename,
                "status": "failed",
                "error": error_message
            }
        )


@app.get("/api/v1/documents")
def get_documents(limit: int = 100):

    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 500."
        )

    return {
        "documents": list_documents(limit=limit)
    }


@app.get("/api/v1/documents/search")
def document_search(keyword: str):

    if not keyword.strip():
        raise HTTPException(
            status_code=400,
            detail="Search keyword cannot be empty."
        )

    return {
        "keyword": keyword,
        "results": search_documents(keyword)
    }


@app.get("/api/v1/documents/{document_id}")
def document_details(document_id: str):

    document = get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document


@app.get("/api/v1/documents/{document_id}/history")
def document_history(document_id: str):

    document = get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "document_id": document_id,
        "history": get_processing_history(document_id)
    }


@app.put("/api/v1/documents/{document_id}/correction")
def correct_invoice(
    document_id: str,
    request: CorrectionRequest
):

    document = get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    existing_documents = list_documents(limit=500)

    existing_invoices = [
        item["invoice_data"]
        for item in existing_documents
        if item.get("invoice_data")
        and item["id"] != document_id
    ]

    validation_result = validate_invoice(
        request.invoice_data,
        existing_invoices
    )

    updated = update_invoice(
        document_id,
        request.invoice_data,
        validation_result
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Document update failed."
        )

    return {
        "document_id": document_id,
        "message": "Invoice corrected successfully.",
        "invoice_data": request.invoice_data,
        "validation": validation_result
    }


@app.post("/api/v1/documents/{document_id}/reprocess")
def reprocess_document(document_id: str):

    document = get_document(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if document["status"] != "failed":
        raise HTTPException(
            status_code=400,
            detail="Only failed documents can be reprocessed."
        )

    file_path = UPLOAD_DIR / (
        document_id + Path(document["filename"]).suffix.lower()
    )

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Original uploaded file not found."
        )

    try:
        content = file_path.read_bytes()

        extracted_text = extract_document_text(
            document["filename"],
            content
        )

        invoice_data = extract_invoice_data(extracted_text)

        existing_documents = list_documents(limit=500)

        existing_invoices = [
            item["invoice_data"]
            for item in existing_documents
            if item.get("invoice_data")
            and item["id"] != document_id
        ]

        validation_result = validate_invoice(
            invoice_data,
            existing_invoices
        )

        # Update the existing document record.
        from app.database import get_connection
        from datetime import datetime, timezone

        now = datetime.now(timezone.utc).isoformat()

        with get_connection() as conn:
            conn.execute("""
                UPDATE documents
                SET status = ?,
                    extracted_text = ?,
                    invoice_data = ?,
                    validation_result = ?,
                    updated_at = ?
                WHERE id = ?
            """, (
                "completed",
                extracted_text,
                json.dumps(invoice_data, ensure_ascii=False),
                json.dumps(validation_result, ensure_ascii=False),
                now,
                document_id
            ))

            conn.execute("""
                INSERT INTO processing_history
                (document_id, action, details, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                document_id,
                "reprocessed",
                "Document successfully reprocessed",
                now
            ))

        return {
            "document_id": document_id,
            "status": "completed",
            "invoice_data": invoice_data,
            "validation": validation_result
        }

    except Exception as error:
        return {
            "document_id": document_id,
            "status": "failed",
            "error": str(error)
        }
