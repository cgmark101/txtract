#!/usr/bin/env python3
"""
txtract — Universal document text extraction service.

Accepts PDF, DOCX, PPTX, XLSX files via HTTP POST and returns extracted plain text.
Designed to be self-hosted, stateless, and framework-agnostic.
"""

import os
import re
import subprocess
import tempfile
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

API_KEY = os.environ.get("TXTRACT_API_KEY", "")
HOST = os.environ.get("TXTRACT_HOST", "0.0.0.0")
PORT = int(os.environ.get("TXTRACT_PORT", "9091"))
MAX_SIZE = int(os.environ.get("TXTRACT_MAX_SIZE_MB", "50")) * 1024 * 1024
PDFTOTEXT_TIMEOUT = int(os.environ.get("TXTRACT_PDF_TIMEOUT", "30"))

SUPPORTED = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
}


def check_auth(request: Request):
    if not API_KEY:
        return
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer ") or auth.removeprefix("Bearer ") != API_KEY:
        raise HTTPException(401, "Invalid or missing API key")


def extract_pdf(path: str) -> str:
    out = path + ".txt"
    subprocess.run(
        ["pdftotext", "-layout", "-nopgbrk", path, out],
        timeout=PDFTOTEXT_TIMEOUT,
        capture_output=True,
    )
    text = Path(out).read_text(encoding="utf-8", errors="replace")
    Path(out).unlink(missing_ok=True)
    return text


def extract_office(path: str) -> str:
    result = subprocess.run(
        ["python3", "-m", "markitdown", path],
        timeout=60,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"markitdown failed: {result.stderr.strip()}")
    return result.stdout


EXTRACTORS = {
    "application/pdf": extract_pdf,
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": extract_office,
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": extract_office,
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": extract_office,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    for mime, ext in SUPPORTED.items():
        print(f"  {mime} -> {ext}")
    yield


app = FastAPI(title="txtract", version="1.0.0", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "txtract", "version": "1.0.0"}


@app.post("/extract")
async def extract(request: Request, file: UploadFile = File(...)):
    check_auth(request)

    if not file.filename:
        raise HTTPException(400, "No filename provided")

    mime = file.content_type or ""
    ext = SUPPORTED.get(mime) or Path(file.filename).suffix.lower()

    if not ext:
        raise HTTPException(415, f"Unsupported file type: {mime or file.filename}")

    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(413, f"File exceeds maximum size of {MAX_SIZE // (1024*1024)}MB")

    mime_key = mime if mime in EXTRACTORS else None
    if not mime_key:
        for supported_mime, supported_ext in SUPPORTED.items():
            if supported_ext == ext:
                mime_key = supported_mime
                break

    if not mime_key:
        raise HTTPException(415, f"Unsupported file type: {mime or file.filename}")

    tmp = Path(tempfile.gettempdir()) / f"txtract-{uuid.uuid4().hex}{ext}"
    try:
        tmp.write_bytes(contents)
        text = EXTRACTORS[mime_key](str(tmp))
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Document extraction timed out")
    except Exception as e:
        raise HTTPException(500, f"Extraction failed: {e}")
    finally:
        tmp.unlink(missing_ok=True)

    return JSONResponse({"text": text})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host=HOST, port=PORT, log_level="info")
