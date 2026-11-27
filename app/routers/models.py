from fastapi import APIRouter, Depends
from ..dependencies import get_ollama
from ..services.ollama_client import OllamaClient

router = APIRouter(prefix="/api", tags=["models"])

@router.get("/models")
async def models(ollama: OllamaClient = Depends(get_ollama)):
    return {"models": await ollama.list_models()}
