# from fastapi import FastAPI, UploadFile, File
# from fastapi.responses import FileResponse
# from fastapi.responses import HTMLResponse
# from fastapi.staticfiles import StaticFiles
# import shutil
# import uuid
# from extractor import process_pdf

# app = FastAPI()

# @app.get("/", response_class=HTMLResponse)
# def home():
#     with open("index.html") as f:
#         return f.read()

# @app.post("/extract-income-statement")
# async def extract_income_statement(file: UploadFile = File(...)):

#     file_id = str(uuid.uuid4())
#     input_path = f"/tmp/{file_id}.pdf"
#     output_path = f"/tmp/{file_id}.xlsx"

#     with open(input_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     process_pdf(input_path, output_path)

#     return FileResponse(
#         output_path,
#         media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
#         filename="income_statement.xlsx"
#     )

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
import shutil
import uuid
import os
from extractor import process_pdf

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
def home():
    try:
        with open("index.html") as f:
            return f.read()
    except Exception:
        return "<h2>Research Financial Tool</h2>"


@app.post("/extract-income-statement")
async def extract_income_statement(file: UploadFile = File(...)):

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_id = str(uuid.uuid4())
    input_path = f"/tmp/{file_id}.pdf"
    output_path = f"/tmp/{file_id}.xlsx"

    try:
        # Save uploaded file
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Process PDF
        process_pdf(input_path, output_path)

        # Ensure file was created
        if not os.path.exists(output_path):
            raise HTTPException(status_code=500, detail="Failed to generate Excel file")

        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename="income_statement.xlsx"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

    finally:
        # Optional cleanup (safe for Render)
        if os.path.exists(input_path):
            os.remove(input_path)