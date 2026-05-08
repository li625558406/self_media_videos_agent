from openai import AsyncOpenAI
from app.plugins import LLMEngine
from app.settings import settings
from typing import Optional


class OpenAILLM(LLMEngine):
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.openai_api_key or "sk-placeholder",
            base_url=settings.openai_base_url,
        )
        self.model = "gpt-4o"

    async def rewrite(self, text: str, style_prompt: Optional[str] = None) -> str:
        prompt = style_prompt or (
            "你是一个短视频文案改写专家。请将下面的视频文案进行改写，"
            "保持口语化、有节奏感，适合口播。直接返回改写后的文案，不要任何额外说明。\n\n"
            f"原文：\n{text}"
        )
        resp = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()
