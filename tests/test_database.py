import uuid

from app.database import (
    init_database,
    save_document,
    get_document,
    list_documents,
    search_documents,
    update_invoice,
    get_processing_history
)


def test_database_workflow():
    init_database()

    document_id = str(uuid.uuid4())

    invoice = {
        "invoice_number": "TEST-1001",
        "supplier_name": "ABC Ltd",
        "total": 1100
    }

    validation = {
        "is_valid": True,
        "manual_review_required": False,
        "errors": [],
        "warnings": []
    }

    save_document(
        document_id=document_id,
        filename="invoice_test.pdf",
        status="completed",
        extracted_text="ABC Ltd Invoice TEST-1001",
        invoice_data=invoice,
        validation_result=validation
    )

    document = get_document(document_id)

    assert document is not None
    assert document["invoice_data"]["total"] == 1100

    assert any(
        item["id"] == document_id
        for item in list_documents()
    )

    results = search_documents("TEST-1001")
    assert any(item["id"] == document_id for item in results)

    corrected_invoice = {
        **invoice,
        "total": 1200
    }

    updated = update_invoice(
        document_id,
        corrected_invoice,
        validation
    )

    assert updated is True
    assert get_document(document_id)["invoice_data"]["total"] == 1200

    history = get_processing_history(document_id)
    assert len(history) >= 2
    assert history[0]["action"] == "manual_correction"
