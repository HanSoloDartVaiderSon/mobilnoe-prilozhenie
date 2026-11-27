from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from .routers import chat, models, audio, images
from .dependencies import get_ollama
from .services.ollama_client import OllamaClient

app = FastAPI(title="AI Hub PC", version="1.0.0",
              description="Локальный ИИ-хаб: чат, транскрипция, изображения")

app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(chat.router)
app.include_router(models.router)
app.include_router(audio.router)
app.include_router(images.router)

@app.get("/health", tags=["system"])
async def health(ollama: OllamaClient = Depends(get_ollama)):
    return {"status": "ok", "ollama": await ollama.health()}
