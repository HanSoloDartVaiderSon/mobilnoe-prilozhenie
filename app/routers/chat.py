import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from ..dependencies import get_ollama
from ..services.ollama_client import OllamaClient
from ..schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/api", tags=["chat"])

@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, ollama: OllamaClient = Depends(get_ollama)):
    payload = {"model": req.model, "messages": [m.model_dump() for m in req.messages],
               "options": {"temperature": req.temperature}}
    data = await ollama.chat(payload)
    return ChatResponse(model=req.model, reply=data["message"]["content"])

@router.post("/chat/stream")
async def chat_stream(req: ChatRequest, ollama: OllamaClient = Depends(get_ollama)):
    payload = {"model": req.model, "messages": [m.model_dump() for m in req.messages],
               "options": {"temperature": req.temperature}}

    async def sse():
        async for piece in ollama.chat_stream(payload):
            yield f"data: {json.dumps({'delta': piece}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(sse(), media_type="text/event-stream")
