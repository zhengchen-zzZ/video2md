import re

import httpx
from loguru import logger


def detect_platform(url: str) -> tuple[str, str] | None:
    """Return (platform, video_id) or None if unsupported."""
    yt_match = re.match(
        r"(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})",
        url,
    )
    if yt_match:
        return ("youtube", yt_match.group(1))

    yt_short = re.match(
        r"(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})",
        url,
    )
    if yt_short:
        return ("youtube", yt_short.group(1))

    bili_match = re.match(
        r"(?:https?://)?(?:www\.)?bilibili\.com/video/(BV[a-zA-Z0-9]+)",
        url,
    )
    if bili_match:
        return ("bilibili", bili_match.group(1))

    return None


def extract_subtitles(url: str, lang: str = "en") -> dict | None:
    """Try to extract subtitles from video URL. Returns subtitle data or None."""
    import yt_dlp

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        if not info:
            return None

        subtitles = info.get("subtitles", {})
        auto_captions = info.get("automatic_captions", {})

        # Filter out danmaku on Bilibili
        filtered_subs = {
            k: v for k, v in subtitles.items()
            if "danmaku" not in k.lower()
        }

        # Priority 1: manual subtitles
        sub_data = _pick_subtitle(filtered_subs, lang)
        if sub_data:
            return {"source": "manual_subtitle", "data": sub_data, "info": info}

        # Priority 2: auto captions (check ai-* keys for Bilibili)
        sub_data = _pick_subtitle(auto_captions, lang)
        if sub_data:
            return {"source": "auto_caption", "data": sub_data, "info": info}

        # Bilibili: check ai-generated subs in subtitles dict
        ai_subs = {k: v for k, v in subtitles.items() if k.startswith("ai-")}
        sub_data = _pick_subtitle(ai_subs, lang)
        if sub_data:
            return {"source": "auto_caption", "data": sub_data, "info": info}

    return None


def _pick_subtitle(subs_dict: dict, lang: str) -> list | None:
    """Pick the best subtitle entry for the requested language."""
    # Exact language match
    if lang in subs_dict:
        return subs_dict[lang]

    # Try language prefix (e.g., 'en' matches 'en-US')
    for key in subs_dict:
        if key.startswith(lang):
            return subs_dict[key]

    return None


async def download_subtitle_content(url: str) -> str:
    """Download subtitle text content from URL."""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text
