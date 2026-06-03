import io
import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from markitdown import MarkItDown

app = FastAPI()

md_converter = MarkItDown()


@app.post("/convert")
async def convert_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file.")

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        result = md_converter.convert(tmp_path)
        markdown = result.text_content or ""
    finally:
        os.unlink(tmp_path)

    if not markdown.strip():
        return JSONResponse(
            status_code=422,
            content={"error": "No text found. This PDF may be scanned or image-based."},
        )

    stem = Path(file.filename).stem
    return JSONResponse(content={"markdown": markdown, "stem": stem})


app.mount("/", StaticFiles(directory="static", html=True), name="static")
