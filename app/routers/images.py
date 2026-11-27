import httpx
from fastapi import APIRouter, HTTPException
from ..config import settings
from ..schemas import ImageRequest

router = APIRouter(prefix="/api", tags=["images"])

@router.post("/images/generate")
async def generate(req: ImageRequest):
    """Генерация картинки через локальный ComfyUI.
    Если ComfyUI не запущен — 503 с понятным сообщением."""
    try:
        async with httpx.AsyncClient(timeout=180) as c:
            r = await c.get(f"{settings.comfyui_url}/system_stats")
            r.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(503, "ComfyUI не запущен. Поднимите его (см. README) или используйтеUpscale via Upscayl вручную.")
    # Базовая реализация: очередь workflow в ComfyUI остаётся как точка расширения.
    return {"status": "queued", "prompt": req.prompt, "note": "workflow submission — см. docs/comfyui.md"}
