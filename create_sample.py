from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

file_path = "sample_data/sample_invoice.pdf"

c = canvas.Canvas(file_path, pagesize=A4)

lines = [
    "SAMPLE TAX INVOICE",
    "Invoice Number: CG-2026-001",
    "Invoice Date: 2026-12-25",
    "Supplier: ABC Technology Ltd.",
    "Customer: Care Guide",
    "",
    "Item                 Quantity    Unit Price    Amount",
    "Laptop                2           500.00       1000.00",
    "Mouse                 2            25.00         50.00",
    "",
    "Subtotal: 1050.00",
    "Tax: 52.50",
    "Total: 1102.50",
    "Currency: USD",
]

y = 780

for line in lines:
    c.drawString(70, y, line)
    y -= 30

c.save()

print("Sample invoice created:", file_path)
