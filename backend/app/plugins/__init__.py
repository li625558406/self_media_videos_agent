from abc import ABC, abstractmethod
from typing import Optional


class ASREngine(ABC):
    @abstractmethod
    async def transcribe(self, audio_path: str, lang: str = "zh") -> str:
        ...


class LLMEngine(ABC):
    @abstractmethod
    async def rewrite(
        self, text: str, style_prompt: Optional[str] = None
    ) -> str:
        ...


class TTSEngine(ABC):
    @abstractmethod
    async def synthesize(self, text: str, output_path: str) -> str:
        """Returns the path to the generated audio file"""
        ...


class LipSyncEngine(ABC):
    @abstractmethod
    async def sync(
        self, video_path: str, audio_path: str, output_path: str
    ) -> str:
        """Returns the path to the lip-synced video file"""
        ...
