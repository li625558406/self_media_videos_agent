import asyncio
import edge_tts
from app.plugins import TTSEngine


class EdgeTTS(TTSEngine):
    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural"):
        self.voice = voice

    async def synthesize(self, text: str, output_path: str) -> str:
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_path)
        return output_path
