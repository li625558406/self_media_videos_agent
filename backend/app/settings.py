import json
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # LLM
    llm_engine: str = "openai"
    openai_api_key: Optional[str] = None
    openai_base_url: str = "https://api.openai.com/v1"
    claude_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"

    # TTS
    tts_engine: str = "edge"

    # ASR
    asr_engine: str = "whisper"

    # LipSync
    lipsync_engine: str = "wav2lip"

    # Storage
    storage_dir: str = "/app/storage"

    @property
    def db_path(self) -> str:
        return f"{self.storage_dir}/db/app.db"

    @property
    def settings_file(self) -> str:
        return f"{self.storage_dir}/settings.json"

    def load_persisted(self):
        """Load persisted settings from JSON file."""
        path = self.settings_file
        if os.path.exists(path):
            try:
                with open(path) as f:
                    data = json.load(f)
                for key, val in data.items():
                    if hasattr(self, key) and val is not None:
                        setattr(self, key, val)
            except Exception as e:
                print(f"[Settings] Failed to load persisted settings: {e}")

    def save(self):
        """Save runtime settings to JSON file for persistence."""
        keys = [
            "openai_api_key", "claude_api_key", "ollama_base_url",
            "llm_engine", "tts_engine",
        ]
        data = {k: getattr(self, k, None) for k in keys}
        os.makedirs(os.path.dirname(self.settings_file), exist_ok=True)
        with open(self.settings_file, "w") as f:
            json.dump(data, f, indent=2)


settings = Settings()
