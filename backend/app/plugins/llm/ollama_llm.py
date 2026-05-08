import httpx
from app.plugins import LLMEngine
from app.settings import settings
from typing import Optional


class OllamaLLM(LLMEngine):
    def __init__(self, model: str = "qwen2.5:7b"):
        self.model = model
        self.base_url = settings.ollama_base_url

    async def rewrite(self, text: str, style_prompt: Optional[str] = None) -> str:
        prompt = style_prompt or (
            "你是一个短视频文案改写专家。请将下面的视频文案进行改写，"
            "保持口语化、有节奏感，适合口播。直接返回改写后的文案，不要任何额外说明。\n\n"
            f"原文：\n{text}"
        )
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": False,
                },
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()
            if "message" not in data or "content" not in data.get("message", {}):
                raise RuntimeError(f"Unexpected Ollama response: {data}")
            return data["message"]["content"].strip()
