from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ollama_url: str = "http://localhost:11434"
    comfyui_url: str = "http://localhost:8188"
    whisper_model: str = "small"
    upload_dir: Path = Path("./uploads")

    class Config:
        env_file = ".env"

settings = Settings()
