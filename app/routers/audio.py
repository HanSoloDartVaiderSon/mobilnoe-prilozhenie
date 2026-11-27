import shutil
import uuid
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File
from ..config import settings
from ..schemas import TranscribeResponse
from ..services import whisper_service

router = APIRouter(prefix="/api", tags=["audio"])
ALLOWED = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".webm"}

@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe(file: UploadFile = File(...)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(415, f"Unsupported format {ext}, allowed: {sorted(ALLOWED)}")

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    path = settings.upload_dir / f"{uuid.uuid4().hex}{ext}"
    with path.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    try:
        result = whisper_service.transcribe(str(path), settings.whisper_model)
    except Exception as e:
        raise HTTPException(500, f"Transcription failed: {e}")
    finally:
        path.unlink(missing_ok=True)  # файл с голосом не храним — приватность

    return TranscribeResponse(file=file.filename or "audio", **result)
