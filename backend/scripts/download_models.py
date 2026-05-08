"""Download ML model weights on first startup"""

import os
import sys
import subprocess
import requests

STORAGE = os.environ.get("STORAGE_DIR", "/app/storage")
MODELS_DIR = f"{STORAGE}/models"


def download_file(url: str, dest: str):
    if os.path.exists(dest):
        print(f"[SKIP] {dest} already exists")
        return
    print(f"[DL] {url} -> {dest}")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    resp = requests.get(url, stream=True, timeout=300)
    resp.raise_for_status()
    with open(dest, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"[OK] {dest}")


def download_whisper():
    print("[Whisper] Pre-loading model (will download on first import)...")
    import whisper
    whisper.load_model("base", download_root=f"{MODELS_DIR}/whisper-base")
    print("[Whisper] Done")


def download_wav2lip():
    repo_dir = f"{MODELS_DIR}/Wav2Lip"
    if not os.path.exists(repo_dir):
        print("[Wav2Lip] Cloning repo...")
        subprocess.run([
            "git", "clone", "https://github.com/Rudrabha/Wav2Lip.git", repo_dir
        ], check=True)
    ckpt = f"{repo_dir}/wav2lip_gan.pth"
    download_file(
        "https://github.com/Rudrabha/Wav2Lip/releases/download/v0.1/wav2lip_gan.pth",
        ckpt,
    )
    print("[Wav2Lip] Done")


if __name__ == "__main__":
    task = sys.argv[1] if len(sys.argv) > 1 else "all"
    tasks = {
        "whisper": download_whisper,
        "wav2lip": download_wav2lip,
    }
    if task == "all":
        for fn in tasks.values():
            fn()
    elif task in tasks:
        tasks[task]()
    else:
        print(f"Unknown task: {task}, available: {list(tasks.keys())}")
