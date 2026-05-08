import os
import subprocess
import re
from app.settings import settings
from app.models.database import SessionLocal
from app.models.tables import Project, Transcript, ProjectVideo, EngineConfig, SubtitleConfig
from app.plugins.registry import get_engine
from app.api.ws import broadcast


async def task_extract(project_id: str):
    """Download Douyin video -> Whisper ASR -> save original_text"""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project or not project.douyin_url:
            raise ValueError("No douyin_url set")

        await broadcast(project_id, {"type": "task_done", "task": "extract", "progress": 10, "message": "正在下载抖音视频..."})

        # 1. Download video
        dl_dir = f"{settings.storage_dir}/downloads/{project_id}"
        os.makedirs(dl_dir, exist_ok=True)
        subprocess.run([
            "yt-dlp", "-o", f"{dl_dir}/video.%(ext)s",
            "--merge-output-format", "mp4",
            project.douyin_url
        ], check=True, capture_output=True)

        await broadcast(project_id, {"type": "progress", "task": "extract", "progress": 40, "message": "视频下载完成，正在提取音频..."})

        # 2. Extract audio
        video_files = [f for f in os.listdir(dl_dir) if f.endswith(".mp4")]
        if not video_files:
            raise FileNotFoundError("No video downloaded")
        video_path = os.path.join(dl_dir, video_files[0])
        audio_path = f"{dl_dir}/audio.wav"
        subprocess.run([
            "ffmpeg", "-i", video_path, "-vn", "-acodec", "pcm_s16le",
            "-ar", "16000", "-ac", "1", audio_path, "-y"
        ], check=True, capture_output=True)

        # Record source video
        src_video = ProjectVideo(project_id=project_id, video_type="source", file_path=video_path)
        db.add(src_video)

        await broadcast(project_id, {"type": "progress", "task": "extract", "progress": 60, "message": "正在语音识别..."})

        # 3. ASR
        cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
        asr = get_engine("asr", cfg.asr_engine if cfg else "whisper")
        text = await asr.transcribe(audio_path)

        await broadcast(project_id, {"type": "progress", "task": "extract", "progress": 90, "message": "文案提取完成"})

        # 4. Save transcript
        t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
        if not t:
            t = Transcript(project_id=project_id)
            db.add(t)
        t.original_text = text
        t.status = "raw"
        project.status = "rewriting"
        db.commit()

        await broadcast(project_id, {"type": "task_done", "task": "extract", "progress": 100, "message": "文案提取完成"})
    finally:
        db.close()


async def task_rewrite(project_id: str):
    """LLM rewrite transcript"""
    db = SessionLocal()
    try:
        t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
        if not t or not t.original_text:
            raise ValueError("No original text")

        cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
        llm = get_engine("llm", cfg.llm_engine if cfg else "openai")

        await broadcast(project_id, {"type": "progress", "task": "rewrite", "progress": 30, "message": "AI 正在改写文案..."})

        rewritten = await llm.rewrite(t.original_text)

        await broadcast(project_id, {"type": "progress", "task": "rewrite", "progress": 80, "message": "改写完成"})

        t.rewritten_text = rewritten
        t.status = "rewritten"
        project = db.query(Project).filter(Project.id == project_id).first()
        project.status = "waiting_confirm"
        db.commit()

        await broadcast(project_id, {"type": "task_done", "task": "rewrite", "progress": 100, "message": "AI 改写完成，请确认文案"})
    finally:
        db.close()


async def task_full(project_id: str):
    """Full pipeline: TTS -> LipSync -> Package (subtitles + cover)"""
    db = SessionLocal()
    try:
        t = db.query(Transcript).filter(Transcript.project_id == project_id).first()
        text = t.edited_text or t.rewritten_text or t.original_text

        cfg = db.query(EngineConfig).filter(EngineConfig.project_id == project_id).first()
        tts_name = cfg.tts_engine if cfg else "edge"
        lipsync_name = cfg.lipsync_engine if cfg else "wav2lip"

        project = db.query(Project).filter(Project.id == project_id).first()
        project.status = "generating"

        # 1. TTS
        await broadcast(project_id, {"type": "progress", "task": "tts", "progress": 10, "message": "正在生成语音..."})
        audio_dir = f"{settings.storage_dir}/audio/{project_id}"
        os.makedirs(audio_dir, exist_ok=True)
        audio_path = f"{audio_dir}/speech.wav"
        tts = get_engine("tts", tts_name)
        await tts.synthesize(text, audio_path)

        await broadcast(project_id, {"type": "task_done", "task": "tts", "progress": 100, "message": "语音生成完成"})

        # 2. Find user-uploaded video
        upload_video = db.query(ProjectVideo).filter(
            ProjectVideo.project_id == project_id,
            ProjectVideo.video_type == "upload"
        ).first()
        if not upload_video:
            raise ValueError("No uploaded video for lip-sync")

        # 3. LipSync
        await broadcast(project_id, {"type": "progress", "task": "lipsync", "progress": 10, "message": "正在进行口型同步..."})
        output_dir = f"{settings.storage_dir}/output/{project_id}"
        os.makedirs(output_dir, exist_ok=True)
        sync_path = f"{output_dir}/lipsync.mp4"
        lipsync = get_engine("lipsync", lipsync_name)
        await lipsync.sync(upload_video.file_path, audio_path, sync_path)

        await broadcast(project_id, {"type": "task_done", "task": "lipsync", "progress": 100, "message": "口型同步完成"})

        # 4. Overlay subtitles
        sub_cfg = db.query(SubtitleConfig).filter(SubtitleConfig.project_id == project_id).first()
        final_path = f"{output_dir}/final.mp4"
        if sub_cfg and sub_cfg.enabled:
            srt_path = _generate_srt(text, audio_path, f"{output_dir}/subtitle.srt")
            subprocess.run([
                "ffmpeg", "-i", sync_path,
                "-vf", f"subtitles={srt_path}:force_style='FontSize={sub_cfg.font_size},PrimaryColour={sub_cfg.color[1:]},OutlineColour={sub_cfg.stroke_color[1:]},BorderStyle=3'",
                "-c:a", "copy", final_path, "-y"
            ], check=True, capture_output=True)
        else:
            subprocess.run(["ffmpeg", "-i", sync_path, "-c", "copy", final_path, "-y"], check=True)

        # 5. Record output
        output_video = ProjectVideo(project_id=project_id, video_type="output", file_path=final_path)
        db.add(output_video)
        project.status = "done"
        db.commit()

        await broadcast(project_id, {"type": "done", "progress": 100, "message": "视频生成完成！"})
    finally:
        db.close()


def _generate_srt(text: str, audio_path: str, srt_path: str) -> str:
    """Generate SRT subtitle file from text and audio duration"""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", audio_path],
        capture_output=True, text=True
    )
    total_duration = float(result.stdout.strip())

    sentences = re.split(r'[。！？\n]', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    if not sentences:
        sentences = [text]

    segment_duration = total_duration / len(sentences)

    def _ts(sec):
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = int(sec % 60)
        ms = int((sec - int(sec)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines = []
    for i, sentence in enumerate(sentences):
        start = i * segment_duration
        end = min((i + 1) * segment_duration, total_duration)
        lines.append(f"{i+1}\n{_ts(start)} --> {_ts(end)}\n{sentence}\n")

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return srt_path
