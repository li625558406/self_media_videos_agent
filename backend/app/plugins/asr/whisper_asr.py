import asyncio
import functools
from app.plugins import ASREngine
from app.settings import settings


class WhisperASR(ASREngine):
    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self._model = None

    def _lazy_load(self):
        if self._model is None:
            import whisper
            model_path = f"{settings.storage_dir}/models/whisper-{self.model_size}"
            self._model = whisper.load_model(self.model_size, download_root=model_path)

    async def transcribe(self, audio_path: str, lang: str = "zh") -> str:
        self._lazy_load()
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            functools.partial(self._model.transcribe, audio_path, language=lang)
        )
        return result.get("text", "").strip()
