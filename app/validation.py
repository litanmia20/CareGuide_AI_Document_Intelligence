from decimal import Decimal, InvalidOperation
from typing import Any


REQUIRED_FIELDS = [
    "invoice_number",
    "invoice_date",
    "supplier_name",
    "total",
]


def to_decimal(value: Any):
    if value is None or isinstance(value, bool):
        return None

    try:
        cleaned = str(value).strip().replace(",", "")
        for symbol in ["$", "৳", "€", "£"]:
            cleaned = cleaned.replace(symbol, "")
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def validate_invoice(
    invoice: dict,
    existing_invoices: list | None = None
) -> dict:

    errors = []
    warnings = []
    manual_review = False

    if not isinstance(invoice, dict):
        return {
            "is_valid": False,
            "manual_review_required": True,
            "errors": ["Invoice data must be a JSON object."],
            "warnings": [],
        }

    # 1. Required field validation
    for field in REQUIRED_FIELDS:
        value = invoice.get(field)

        if value is None or str(value).strip() == "":
            errors.append(f"Missing required field: {field}")
            manual_review = True

    # 2. Numeric field validation
    numeric_fields = ["subtotal", "tax", "total"]

    numbers = {}

    for field in numeric_fields:
        value = invoice.get(field)

        if value is None:
            numbers[field] = None
            if field != "total":
                warnings.append(f"{field} is missing.")
                manual_review = True
            continue

        number = to_decimal(value)

        if number is None:
            errors.append(f"Invalid numeric value: {field}")
            manual_review = True
        elif number < 0:
            errors.append(f"Negative numeric value: {field}")
            manual_review = True
        else:
            numbers[field] = number

    # 3. Subtotal + tax = total
    subtotal = numbers.get("subtotal")
    tax = numbers.get("tax")
    total = numbers.get("total")

    if subtotal is not None and tax is not None and total is not None:
        calculated_total = subtotal + tax

        if abs(calculated_total - total) > Decimal("0.02"):
            errors.append(
                "Subtotal + tax does not match invoice total."
            )
            manual_review = True

    # 4. Line-item calculations
    line_items = invoice.get("line_items") or []

    if not isinstance(line_items, list):
        errors.append("Line items must be a list.")
        manual_review = True
        line_items = []

    calculated_items = []

    for index, item in enumerate(line_items, start=1):
        if not isinstance(item, dict):
            errors.append(f"Invalid line item at position {index}.")
            manual_review = True
            continue

        quantity = to_decimal(item.get("quantity"))
        unit_price = to_decimal(item.get("unit_price"))
        amount = to_decimal(item.get("amount"))

        if item.get("quantity") is not None and quantity is None:
            errors.append(f"Invalid quantity in line item {index}.")
            manual_review = True

        if item.get("unit_price") is not None and unit_price is None:
            errors.append(f"Invalid unit price in line item {index}.")
            manual_review = True

        if item.get("amount") is not None and amount is None:
            errors.append(f"Invalid amount in line item {index}.")
            manual_review = True

        if any(
            value is not None and value < 0
            for value in [quantity, unit_price, amount]
        ):
            errors.append(f"Negative value in line item {index}.")
            manual_review = True

        if quantity is not None and unit_price is not None:
            expected = quantity * unit_price
            calculated_items.append(expected)

            if amount is not None and abs(expected - amount) > Decimal("0.02"):
                errors.append(
                    f"Line item {index}: quantity x unit price "
                    "does not match amount."
                )
                manual_review = True

    # 5. Line items versus subtotal
    if (
        line_items
        and len(calculated_items) == len(line_items)
        and subtotal is not None
    ):
        item_sum = sum(calculated_items, Decimal("0"))

        if abs(item_sum - subtotal) > Decimal("0.02"):
            warnings.append(
                "Calculated line-item sum does not match subtotal."
            )
            manual_review = True

    # 6. Duplicate invoice detection
    invoice_number = invoice.get("invoice_number")
    supplier = invoice.get("supplier_name")

    if invoice_number and supplier:
        for existing in existing_invoices or []:
            if not isinstance(existing, dict):
                continue

            same_number = (
                str(existing.get("invoice_number", "")).strip().lower()
                == str(invoice_number).strip().lower()
            )

            same_supplier = (
                str(existing.get("supplier_name", "")).strip().lower()
                == str(supplier).strip().lower()
            )

            if same_number and same_supplier:
                errors.append("Duplicate invoice detected.")
                manual_review = True
                break

    # 7. AI uncertainty
    uncertain_fields = invoice.get("uncertain_fields") or []

    if uncertain_fields:
        warnings.append(
            "AI identified uncertain fields: "
            + ", ".join(map(str, uncertain_fields))
        )
        manual_review = True

    return {
        "is_valid": len(errors) == 0,
        "manual_review_required": manual_review,
        "errors": errors,
        "warnings": warnings,
    }
