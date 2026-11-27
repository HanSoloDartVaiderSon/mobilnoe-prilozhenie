"""Обёртка над faster-whisper. Модель лениво грузится один раз (singleton)."""
import threading
from typing import Any

_model = None
_lock = threading.Lock()

def get_model(name: str) -> Any:
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from faster_whisper import WhisperModel  # тяжёлый импорт — только при первом вызове
                _model = WhisperModel(name, device="auto", compute_type="auto")
    return _model

def transcribe(path: str, model_name: str) -> dict:
    model = get_model(model_name)
    segments_iter, info = model.transcribe(path)
    segments = [
        {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
        for s in segments_iter
    ]
    return {"duration_sec": round(info.duration, 2), "segments": segments}
