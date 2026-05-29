"""Rebuild wiki/_backlinks.json from all wikilinks.

Usage:
    python rebuild_backlinks.py <wiki-dir>

Scans all .md files in wiki/ for [[wikilinks]], builds forward and reverse
link maps, writes _backlinks.json.
"""
import sys
import json
import re
from datetime import datetime
from pathlib import Path


WIKILINK_RE = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]')
# Only exclude system files from backlink scanning, not from link source scanning
EXCLUDED_PREFIX = '_'
# index.md and log.md are scanned for outgoing links but not tracked as target pages
SYSTEM_FILES = {'index.md', 'log.md'}


def extract_context(content: str, target: str, chars: int = 60) -> str:
    idx = content.find(f'[[{target}')
    if idx == -1:
        return ''
    start = max(0, idx - chars)
    end = min(len(content), idx + len(target) + chars + 2)
    return content[start:end].replace('\n', ' ').strip()


def build_stem_lookup(wiki_dir: Path) -> dict[str, str]:
    """Build a mapping: file stem (no ext, no dir) -> relative path from wiki_dir."""
    lookup = {}
    for md_file in wiki_dir.rglob('*.md'):
        if md_file.name.startswith(EXCLUDED_PREFIX):
            continue
        rel_path = str(md_file.relative_to(wiki_dir))
        stem = md_file.stem
        # If multiple files share the same stem, keep the one with shortest path
        if stem not in lookup or len(rel_path) < len(lookup[stem]):
            lookup[stem] = rel_path
    return lookup


def resolve_wikilink(target: str, stem_lookup: dict[str, str]) -> str:
    """Resolve a wikilink target to an actual file path.

    Tries matching strategies in order:
    1. Exact match against relative path
    2. Stem match (filename without .md)
    3. Stem suffix match (target is a suffix of the stem)
    """
    # 1. Exact relative path match
    normalized = target.replace('/', '\\') if sys.platform == 'win32' else target
    if normalized in stem_lookup.values():
        return normalized

    # 2. Stem match: [[Agent架构与编排]] -> concepts/Agent架构与编排.md
    if target in stem_lookup:
        return stem_lookup[target]

    # 3. Suffix match: target may be a partial name
    for stem, path in stem_lookup.items():
        if stem.endswith(target) or target.endswith(stem):
            return path

    return ''  # Unresolved link


def build_backlinks(wiki_dir: Path) -> dict:
    stem_lookup = build_stem_lookup(wiki_dir)
    forward = {}
    backward = {}

    for md_file in wiki_dir.rglob('*.md'):
        if md_file.name.startswith(EXCLUDED_PREFIX):
            continue

        content = md_file.read_text(encoding='utf-8')
        links = WIKILINK_RE.findall(content)
        rel_path = str(md_file.relative_to(wiki_dir))

        # Resolve wikilinks to actual file paths
        resolved_links = []
        for target in links:
            resolved = resolve_wikilink(target, stem_lookup)
            if resolved:
                resolved_links.append(resolved)
                backward.setdefault(resolved, []).append({
                    'source': rel_path,
                    'context': extract_context(content, target),
                })
            else:
                # Keep unresolved as-is for transparency
                resolved_links.append(target)

        forward[rel_path] = resolved_links

    result = {}
    for page in forward:
        result[page] = {
            'backlinks': backward.get(page, []),
            'outgoing': forward.get(page, []),
        }

    return result


def main():
    if len(sys.argv) < 2:
        print('Usage: python rebuild_backlinks.py <wiki-dir>')
        sys.exit(1)

    wiki_dir = Path(sys.argv[1])
    if not wiki_dir.is_dir():
        print(f'Error: {wiki_dir} is not a directory')
        sys.exit(1)

    backlinks = build_backlinks(wiki_dir)
    output_path = wiki_dir / '_backlinks.json'

    # Write in nested format with metadata for consistency
    output_data = {
        'last_updated': datetime.now().isoformat(timespec='seconds'),
        'pages': backlinks,
    }
    output_path.write_text(json.dumps(output_data, ensure_ascii=False, indent=2), encoding='utf-8')

    total_links = sum(len(v['outgoing']) for v in backlinks.values())
    unresolved = sum(1 for v in backlinks.values() for link in v['outgoing'] if '\\' not in link and '/' not in link)
    print(f'Backlinks written to {output_path}')
    print(f'Pages: {len(backlinks)} | Total links: {total_links} | Unresolved: {unresolved}')


if __name__ == '__main__':
    main()
