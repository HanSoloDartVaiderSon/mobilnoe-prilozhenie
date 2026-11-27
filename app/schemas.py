from typing import Literal, Optional
from pydantic import BaseModel, Field

class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str

class ChatRequest(BaseModel):
    model: str = "llama3:8b"
    messages: list[Message] = Field(min_length=1)
    stream: bool = False
    temperature: float = Field(default=0.7, ge=0, le=2)

class ChatResponse(BaseModel):
    model: str
    reply: str

class TranscribeResponse(BaseModel):
    file: str
    duration_sec: float
    segments: list[dict]

class ImageRequest(BaseModel):
    prompt: str
    width: int = 512
    height: int = 512
