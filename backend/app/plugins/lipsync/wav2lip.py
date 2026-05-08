import asyncio
import os
import subprocess
import requests
from app.plugins import LipSyncEngine
from app.settings import settings


class Wav2Lip(LipSyncEngine):
    def __init__(self):
        self.repo_dir = f"{settings.storage_dir}/models/Wav2Lip"
        self.checkpoint = f"{self.repo_dir}/wav2lip_gan.pth"
        self._repo_ready = False
        self._checkpoint_ready = False

    def _ensure_repo_sync(self):
        if self._repo_ready and self._checkpoint_ready:
            return
        if not os.path.exists(self.repo_dir):
            subprocess.run([
                "git", "clone", "https://github.com/Rudrabha/Wav2Lip.git",
                self.repo_dir
            ], check=True, capture_output=True)
            self._repo_ready = True
        else:
            self._repo_ready = True
        if not os.path.exists(self.checkpoint):
            print(f"[Wav2Lip] Downloading checkpoint to {self.checkpoint}...")
            resp = requests.get(
                "https://github.com/Rudrabha/Wav2Lip/releases/download/v0.1/wav2lip_gan.pth",
                stream=True, timeout=300,
            )
            resp.raise_for_status()
            os.makedirs(os.path.dirname(self.checkpoint), exist_ok=True)
            with open(self.checkpoint, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
            self._checkpoint_ready = True
        else:
            self._checkpoint_ready = True

    async def _ensure_repo(self):
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._ensure_repo_sync)

    async def sync(self, video_path: str, audio_path: str, output_path: str) -> str:
        await self._ensure_repo()
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        cmd = [
            "python3", f"{self.repo_dir}/inference.py",
            "--checkpoint_path", self.checkpoint,
            "--face", video_path,
            "--audio", audio_path,
            "--outfile", output_path,
        ]
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: subprocess.run(cmd, check=True, cwd=self.repo_dir, capture_output=True)
        )
        return output_path
