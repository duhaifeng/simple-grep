"""Data management API – list / upload / preview jsonl files."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from ..core.config import DATA_DIR

router = APIRouter(prefix="/api/data", tags=["data"])

UPLOAD_DIR = DATA_DIR / "uploads"


class FileInfo(BaseModel):
    path: str
    size_bytes: int
    message_count: int
    modified_at: str


class FilesResponse(BaseModel):
    files: list[FileInfo]


class MessagePreview(BaseModel):
    file: str
    total: int
    messages: list[dict]


@router.get("/files", response_model=FilesResponse)
async def list_files():
    """List all available jsonl files under data/."""
    files: list[FileInfo] = []
    for p in sorted(DATA_DIR.rglob("*.jsonl")):
        count = 0
        try:
            with open(p, "r", encoding="utf-8") as f:
                count = sum(1 for line in f if line.strip())
        except Exception:
            pass
        import datetime
        mtime = datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat()
        files.append(FileInfo(
            path=str(p.relative_to(DATA_DIR)),
            size_bytes=p.stat().st_size,
            message_count=count,
            modified_at=mtime,
        ))
    return FilesResponse(files=files)


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a jsonl file into data/uploads/."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    content = await file.read()
    text = content.decode("utf-8")

    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        raise HTTPException(status_code=422, detail="File is empty")

    for sample_line in lines[:3]:
        try:
            obj = json.loads(sample_line)
            if "conversation_id" not in obj or "text" not in obj:
                raise HTTPException(
                    status_code=422,
                    detail="Each line must contain at least 'conversation_id' and 'text' fields",
                )
        except json.JSONDecodeError:
            raise HTTPException(status_code=422, detail="File contains invalid JSON lines")

    dest = UPLOAD_DIR / (file.filename or "upload.jsonl")
    dest.write_text(text, encoding="utf-8")

    return {"path": str(dest.relative_to(DATA_DIR)), "message_count": len(lines)}


@router.get("/preview", response_model=MessagePreview)
async def preview_file(file: str, limit: int = 50, offset: int = 0):
    """Preview messages from a jsonl file."""
    path = DATA_DIR / file
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {file}")

    messages: list[dict] = []
    total = 0
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            total += 1
            if total - 1 < offset:
                continue
            if len(messages) >= limit:
                continue
            try:
                messages.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    with open(path, "r", encoding="utf-8") as f:
        total = sum(1 for line in f if line.strip())

    return MessagePreview(file=file, total=total, messages=messages)
