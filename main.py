#!/usr/bin/env python3
# FastAPI backend for advising logs
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from datetime import datetime
import os

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

# === CONFIG ===
BASE_DIR = Path("/Users/jon/Library/CloudStorage/OneDrive-DeltaStateUniversity/College of Education, Arts, and Humanities - Psychology/! Active Students")
LOG_FILENAME = "advising.log.txt"
TIMEZONE = "America/Chicago"
API_TOKEN = os.getenv("ADVISING_TOKEN", "change-me")  # set ENV before running

def now_local_str():
    if ZoneInfo and TIMEZONE:
        return datetime.now(ZoneInfo(TIMEZONE)).strftime("%Y-%m-%d %H:%M:%S %Z")
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def require_token(authorization: str | None = Header(default=None)):
    # Expect "Bearer <token>"
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing/invalid token")
    token = authorization.split(" ", 1)[1].strip()
    if token != API_TOKEN:
        raise HTTPException(status_code=403, detail="Forbidden")
    return True

def student_dirs():
    if not BASE_DIR.exists():
        raise HTTPException(500, f"Base dir not found: {BASE_DIR}")
    return sorted([p for p in BASE_DIR.iterdir() if p.is_dir()], key=lambda p: p.name.lower())

def resolve_student(name: str) -> Path:
    # exact match first
    for p in student_dirs():
        if p.name == name:
            return p
    # substring all-terms fallback
    terms = [t for t in name.lower().split() if t]
    matches = [p for p in student_dirs() if all(t in p.name.lower() for t in terms)]
    if not matches:
        raise HTTPException(404, f"No student folder matches '{name}'")
    if len(matches) > 1:
        raise HTTPException(409, {"message": "Ambiguous", "candidates": [m.name for m in matches]})
    return matches[0]

class AddNoteIn(BaseModel):
    note: str

app = FastAPI(title="Advising Log API")

# serve the single-page UI
app.mount("/ui", StaticFiles(directory=".", html=True), name="ui")

@app.get("/api/students", dependencies=[Depends(require_token)])
def list_students(q: str = ""):
    dirs = student_dirs()
    if q.strip():
        terms = [t for t in q.lower().split() if t]
        dirs = [p for p in dirs if all(t in p.name.lower() for t in terms)]
    return {
        "count": len(dirs),
        "students": [{"name": p.name, "log_exists": (p/LOG_FILENAME).exists()} for p in dirs]
    }

@app.get("/api/students/{student}/log", response_class=PlainTextResponse, dependencies=[Depends(require_token)])
def get_log(student: str, tail: int | None = None):
    folder = resolve_student(student)
    log_path = folder / LOG_FILENAME
    if not log_path.exists():
        return ""
    if not tail or tail <= 0:
        return log_path.read_text(encoding="utf-8", errors="replace")
    # quick tail
    with log_path.open("rb") as f:
        f.seek(0, 2)
        size = f.tell()
        chunk = 2048
        data = b""
        lines = 0
        pos = size
        while pos > 0 and lines <= tail:
            read_size = min(chunk, pos)
            pos -= read_size
            f.seek(pos)
            data = f.read(read_size) + data
            lines = data.count(b"\n")
    return "\n".join(data.decode("utf-8", errors="replace").splitlines()[-tail:])

@app.post("/api/students/{student}/log", dependencies=[Depends(require_token)])
def add_log(student: str, body: AddNoteIn):
    note = (body.note or "").strip()
    if not note:
        raise HTTPException(400, "Note cannot be empty")
    folder = resolve_student(student)
    folder.mkdir(parents=True, exist_ok=True)
    log_path = folder / LOG_FILENAME
    stamp = now_local_str()
    entry = f"--- {stamp} ---\n{note}\n\n"
    with log_path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(entry)
    return {"status": "ok", "student": folder.name, "timestamp": stamp, "log_path": str(log_path)}

# Optional: download log file as attachment
@app.get("/api/students/{student}/log/download", dependencies=[Depends(require_token)])
def download_log(student: str):
    folder = resolve_student(student)
    log_path = folder / LOG_FILENAME
    if not log_path.exists():
        raise HTTPException(404, "No log yet")
    return FileResponse(str(log_path), media_type="text/plain", filename=f"{folder.name} - advising.log.txt")
