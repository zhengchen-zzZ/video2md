from loguru import logger


def generate_markdown(
    title: str,
    summary: str,
    key_points: list[dict],
    timeline: list[dict],
    concepts: list[dict],
    action_items: list[dict],
) -> str:
    """Render structured data into a Markdown document with all 6 sections."""
    sections = []

    # Section 1: Title
    sections.append(f"# {title}\n")

    # Section 2: Summary
    sections.append("## Summary\n")
    sections.append(f"{summary}\n")

    # Section 3: Key Points
    sections.append("## Key Points\n")
    for i, kp in enumerate(key_points, 1):
        sections.append(f"### {i}. {kp.get('point', '')}\n")
        sections.append(f"{kp.get('detail', '')}\n")

    # Section 4: Timeline
    sections.append("## Timeline\n")
    for entry in timeline:
        ts = entry.get("timestamp", 0)
        timestamp_str = _format_timestamp(ts)
        sections.append(f"### {timestamp_str} — {entry.get('title', '')}\n")
        sections.append(f"{entry.get('detail', '')}\n")

    # Section 5: Concepts
    if concepts:
        sections.append("## Concepts\n")
        for concept in concepts:
            sections.append(f"- **{concept.get('term', '')}**: {concept.get('explanation', '')}\n")

    # Section 6: Action Items
    if action_items:
        sections.append("## Action Items\n")
        for item in action_items:
            priority = item.get("priority", "medium")
            sections.append(f"- [{priority.upper()}] {item.get('action', '')}\n")

    result = "\n".join(sections)
    logger.info(f"Generated markdown: {len(result)} chars, {len(key_points)} key points")
    return result


def _format_timestamp(seconds: int | float) -> str:
    """Format seconds into HH:MM:SS or MM:SS string."""
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
