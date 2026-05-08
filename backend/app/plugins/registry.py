from typing import Type
from app.plugins import ASREngine, LLMEngine, TTSEngine, LipSyncEngine
from app.plugins.asr.whisper_asr import WhisperASR
from app.plugins.llm.openai_llm import OpenAILLM
from app.plugins.llm.ollama_llm import OllamaLLM
from app.plugins.tts.edge_tts import EdgeTTS
from app.plugins.tts.cosyvoice_tts import CosyVoiceTTS
from app.plugins.lipsync.wav2lip import Wav2Lip

_registry = {
    "asr": {"whisper": WhisperASR},
    "llm": {"openai": OpenAILLM, "ollama": OllamaLLM},
    "tts": {"edge": EdgeTTS, "cosyvoice": CosyVoiceTTS},
    "lipsync": {"wav2lip": Wav2Lip},
}


def get_engine(category: str, name: str, **kwargs) -> object:
    engines = _registry.get(category, {})
    cls = engines.get(name)
    if not cls:
        raise ValueError(f"Unknown {category} engine: {name}, available: {list(engines.keys())}")
    return cls(**kwargs)
