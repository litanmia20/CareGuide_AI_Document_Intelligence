import io
from pathlib import Path

import fitz
import pandas as pd
import pytesseract

from PIL import Image, ImageOps

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

def process_pdf(content: bytes) -> str:
    document = fitz.open(stream=content, filetype="pdf")
    extracted = []

    try:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()

            if len(text) < 30:
                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )
                image = Image.open(
                    io.BytesIO(pix.tobytes("png"))
                )

                text = pytesseract.image_to_string(
                    image,
                    config="--psm 6"
                ).strip()

            extracted.append(
                f"\n--- PAGE {page_number} ---\n{text}"
            )
    finally:
        document.close()

    return "\n".join(extracted)


def process_image(content: bytes) -> str:
    image = Image.open(io.BytesIO(content))
    image = ImageOps.exif_transpose(image)
    image = image.convert("RGB")

    return pytesseract.image_to_string(
        image,
        config="--psm 6"
    )


def process_spreadsheet(content: bytes, extension: str) -> str:
    output = []

    if extension == ".csv":
        dataframe = pd.read_csv(io.BytesIO(content))
        output.append(dataframe.to_string(index=False))
    else:
        sheets = pd.read_excel(
            io.BytesIO(content),
            sheet_name=None
        )

        for sheet_name, dataframe in sheets.items():
            output.append(
                f"\n--- SHEET: {sheet_name} ---\n"
            )
            output.append(dataframe.to_string(index=False))

    return "\n".join(output)


def extract_document_text(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        return process_pdf(content)

    if extension in {
        ".jpg", ".jpeg", ".png", ".tiff", ".tif"
    }:
        return process_image(content)

    if extension in {".xlsx", ".xls", ".csv"}:
        return process_spreadsheet(content, extension)

    raise ValueError("Unsupported document format")
