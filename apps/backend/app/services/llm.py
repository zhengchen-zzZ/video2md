from loguru import logger

from app.core.config import settings

SYSTEM_PROMPT = """You are a content analysis assistant. Given a video transcript, extract structured information.

Return a JSON object with these fields:
- summary: A concise summary (200-500 characters)
- key_points: Array of 5-10 objects with {point, detail}
- timeline: Array of key timestamped moments with {timestamp (seconds), title, detail}
- concepts: Array of key concepts with {term, explanation}
- action_items: Array of actionable suggestions with {action, priority (high/medium/low)}

Base timeline timestamps on the transcript segment timestamps when available.
Be thorough but concise. Extract only meaningful content."""


def structure_transcript(transcript_text: str, segments: list[dict] | None = None) -> dict:
    """Call LLM to structure transcript into summary, key_points, timeline, etc."""
    from openai import OpenAI

    client = OpenAI(
        base_url=settings.OPENAI_BASE_URL,
        api_key=settings.OPENAI_API_KEY,
    )

    user_content = transcript_text
    if segments:
        # Include timestamp info for better timeline extraction
        timestamped = "\n".join(
            f"[{s['start']:.0f}s - {s['end']:.0f}s] {s['text']}"
            for s in segments
        )
        user_content = f"Transcript with timestamps:\n{timestamped}"

    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
        max_tokens=4096,
    )

    import json
    result = json.loads(response.choices[0].message.content)
    logger.info(f"LLM structured transcript: {len(result.get('key_points', []))} key points extracted")
    return result
