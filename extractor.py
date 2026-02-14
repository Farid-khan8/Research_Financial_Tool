import pdfplumber
import pandas as pd
import re
import pytesseract
from PIL import Image


# ===============================
# Line Item Mapping
# ===============================

LINE_ITEM_MAP = {
    "revenue from operations": "Revenue",
    "revenue": "Revenue",
    "other income": "Other Income",
    "total income": "Total Income",
    "cost of materials": "COGS",
    "cost of material": "COGS",
    "cost": "COGS",
    "employee benefits": "Employee Expense",
    "employee benefit": "Employee Expense",
    "employee": "Employee Expense",
    "finance cost": "Finance Cost",
    "finance": "Finance Cost",
    "depreciation": "Depreciation",
    "profit before tax": "PBT",
    "profit before": "PBT",
    "tax expense": "Tax",
    "tax": "Tax",
    "profit for the year": "Net Profit",
    "net profit": "Net Profit",
}


# ===============================
# Helper Functions
# ===============================

def clean_number(value):
    if not value:
        return None

    value = value.replace(",", "")
    value = value.replace("(", "-").replace(")", "")

    try:
        return float(value)
    except Exception:
        return None


def standardize(label):
    if not label:
        return None

    label_lower = label.lower()

    for key, value in LINE_ITEM_MAP.items():
        if key in label_lower:
            return value

    return None


def extract_numbers_from_line(line):
    numbers = re.findall(r"[-]?\(?\d[\d,]*\.?\d*\)?", line)

    cleaned = []

    for n in numbers:
        val = clean_number(n)

        if val is None:
            continue

        # Filter out likely year values
        if 1900 < val < 2100:
            continue

        cleaned.append(val)

    return cleaned[:6]


# ===============================
# Main Processing Function
# ===============================

def process_pdf(input_path, output_path):

    extracted_data = {}

    with pdfplumber.open(input_path) as pdf:

        for page in pdf.pages:

            # ---- Try normal text extraction first ----
            text = page.extract_text()

            if text:
                lines = text.split("\n")

            else:
                # ---- Fallback to OCR if no text layer ----
                page_image = page.to_image(resolution=300)
                pil_image = page_image.original
                ocr_text = pytesseract.image_to_string(pil_image)
                lines = ocr_text.split("\n")

            for line in lines:

                standardized = standardize(line)

                if standardized:

                    values = extract_numbers_from_line(line)

                    if values:
                        extracted_data[standardized] = values

    # ===============================
    # Create DataFrame
    # ===============================

    if extracted_data:
        df = pd.DataFrame.from_dict(extracted_data, orient="index")
        df.columns = [f"Period_{i+1}" for i in range(df.shape[1])]
    else:
        # Safe empty structure
        df = pd.DataFrame(columns=["Period_1", "Period_2", "Period_3"])

    df.index.name = "Line Item"

    df.to_excel(output_path, engine="openpyxl")


