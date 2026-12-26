from app.validation import validate_invoice


def sample_invoice():
    return {
        "invoice_number": "INV-1001",
        "invoice_date": "2026-12-25",
        "supplier_name": "ABC Ltd",
        "customer_name": "XYZ Ltd",
        "subtotal": 1000,
        "tax": 100,
        "total": 1100,
        "line_items": [
            {
                "description": "Product A",
                "quantity": 2,
                "unit_price": 500,
                "amount": 1000
            }
        ],
        "uncertain_fields": []
    }


def test_valid_invoice():
    result = validate_invoice(sample_invoice())
    assert result["is_valid"] is True
    assert result["manual_review_required"] is False


def test_missing_invoice_number():
    invoice = sample_invoice()
    invoice["invoice_number"] = None
    result = validate_invoice(invoice)
    assert result["is_valid"] is False


def test_total_mismatch():
    invoice = sample_invoice()
    invoice["total"] = 1200
    result = validate_invoice(invoice)
    assert result["is_valid"] is False


def test_duplicate_invoice():
    invoice = sample_invoice()
    existing = [{
        "invoice_number": "INV-1001",
        "supplier_name": "ABC Ltd"
    }]
    result = validate_invoice(invoice, existing)
    assert result["is_valid"] is False


def test_line_item_mismatch():
    invoice = sample_invoice()
    invoice["line_items"][0]["amount"] = 900
    result = validate_invoice(invoice)
    assert result["is_valid"] is False


def test_uncertain_fields():
    invoice = sample_invoice()
    invoice["uncertain_fields"] = ["invoice_date"]
    result = validate_invoice(invoice)
    assert result["manual_review_required"] is True
