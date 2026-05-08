import asyncio
import os
from app.plugins import TTSEngine
from app.settings import settings


class CosyVoiceTTS(TTSEngine):
    def __init__(self, model_dir: str = ""):
        self.model_dir = model_dir or f"{settings.storage_dir}/models/CosyVoice"
        self._model = None

    def _lazy_load(self):
        if self._model is None:
            from cosyvoice.cli.cosyvoice import CosyVoice
            self._model = CosyVoice(self.model_dir)

    async def synthesize(self, text: str, output_path: str) -> str:
        self._lazy_load()
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        import functools
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            functools.partial(self._model.inference, text, output_path)
        )
        return output_path
