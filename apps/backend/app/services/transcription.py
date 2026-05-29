import os
import tempfile

from loguru import logger

from app.core.config import settings


def transcribe_audio(video_url: str) -> dict:
    """Download audio from video URL and transcribe with faster-whisper.

    Returns dict with 'content' (text) and 'segments' (list of {start, end, text}).
    """
    import yt_dlp
    from faster_whisper import WhisperModel

    segments_list = []
    full_text_parts = []

    with tempfile.TemporaryDirectory() as tmpdir:
        audio_path = os.path.join(tmpdir, "audio.%(ext)s")
        out_template = os.path.join(tmpdir, "audio")

        # Download audio
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
            }],
            "outtmpl": audio_path,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video_url])

        # Find the actual output file
        wav_files = [f for f in os.listdir(tmpdir) if f.startswith("audio.")]
        if not wav_files:
            raise RuntimeError("Audio download failed — no output file found")
        wav_path = os.path.join(tmpdir, wav_files[0])

        # Transcribe
        model = WhisperModel(settings.WHISPER_MODEL, device=settings.WHISPER_DEVICE, compute_type="int8")
        segments, info = model.transcribe(wav_path, beam_size=5)

        logger.info(f"Transcription language: {info.language} ({info.language_probability:.2f})")

        for seg in segments:
            segments_list.append({
                "start": round(seg.start, 2),
                "end": round(seg.end, 2),
                "text": seg.text.strip(),
            })
            full_text_parts.append(seg.text.strip())

    return {
        "content": " ".join(full_text_parts),
        "segments": segments_list,
        "language": info.language,
    }
