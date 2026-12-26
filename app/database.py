import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "careguide.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_database():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            status TEXT NOT NULL,
            extracted_text TEXT,
            invoice_data TEXT,
            validation_result TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS processing_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(document_id) REFERENCES documents(id)
                ON DELETE CASCADE
        );
        """)


def save_document(
    document_id,
    filename,
    status,
    extracted_text="",
    invoice_data=None,
    validation_result=None
):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO documents (
                id, filename, status, extracted_text,
                invoice_data, validation_result, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            document_id,
            filename,
            status,
            extracted_text,
            json.dumps(invoice_data, ensure_ascii=False) if invoice_data is not None else None,
            json.dumps(validation_result, ensure_ascii=False) if validation_result is not None else None,
            now,
            now
        ))

        conn.execute("""
            INSERT INTO processing_history
            (document_id, action, details, created_at)
            VALUES (?, ?, ?, ?)
        """, (document_id, "document_saved", status, now))


def get_document(document_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM documents WHERE id = ?",
            (document_id,)
        ).fetchone()

    if row is None:
        return None

    result = dict(row)
    result["invoice_data"] = json.loads(result["invoice_data"]) if result["invoice_data"] else None
    result["validation_result"] = json.loads(result["validation_result"]) if result["validation_result"] else None
    return result


def list_documents(limit=100):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM documents ORDER BY created_at DESC LIMIT ?",
            (limit,)
        ).fetchall()

    results = []
    for row in rows:
        item = dict(row)
        item["invoice_data"] = json.loads(item["invoice_data"]) if item["invoice_data"] else None
        item["validation_result"] = json.loads(item["validation_result"]) if item["validation_result"] else None
        results.append(item)

    return results


def search_documents(keyword):
    pattern = f"%{keyword}%"

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM documents
            WHERE filename LIKE ?
               OR extracted_text LIKE ?
               OR invoice_data LIKE ?
            ORDER BY created_at DESC
        """, (pattern, pattern, pattern)).fetchall()

    results = []
    for row in rows:
        item = dict(row)
        item["invoice_data"] = json.loads(item["invoice_data"]) if item["invoice_data"] else None
        item["validation_result"] = json.loads(item["validation_result"]) if item["validation_result"] else None
        results.append(item)

    return results


def update_invoice(document_id, invoice_data, validation_result):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE documents
            SET invoice_data = ?,
                validation_result = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            json.dumps(invoice_data, ensure_ascii=False),
            json.dumps(validation_result, ensure_ascii=False),
            now,
            document_id
        ))

        if cursor.rowcount == 0:
            return False

        conn.execute("""
            INSERT INTO processing_history
            (document_id, action, details, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            document_id,
            "manual_correction",
            "Invoice data updated",
            now
        ))

    return True


def get_processing_history(document_id):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT action, details, created_at
            FROM processing_history
            WHERE document_id = ?
            ORDER BY created_at DESC
        """, (document_id,)).fetchall()

    return [dict(row) for row in rows]



def add_processing_history(document_id, action, details=""):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO processing_history
            (document_id, action, details, created_at)
            VALUES (?, ?, ?, ?)
        """, (document_id, action, details, now))
