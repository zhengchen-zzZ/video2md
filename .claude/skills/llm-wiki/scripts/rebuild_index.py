"""Rebuild wiki/index.md from all wiki pages.

Usage:
    python rebuild_index.py <wiki-dir>

Scans wiki/ for all .md files (excluding index.md, log.md, _*.json),
extracts title, frontmatter, wikilinks, and generates an organized index.
"""
import sys
import re
from pathlib import Path
from datetime import datetime


WIKILINK_RE = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]')
FRONTMATTER_RE = re.compile(r'^---\n(.*?)\n---', re.DOTALL)
EXCLUDED_FILES = {'index.md', 'log.md'}


def parse_frontmatter(content: str) -> dict:
    m = FRONTMATTER_RE.match(content)
    if not m:
        return {}
    text = m.group(1)
    result = {}
    for line in text.split('\n'):
        if ':' in line:
            key, _, val = line.partition(':')
            val = val.strip().strip('"').strip("'")
            if val:
                result[key.strip()] = val
    return result


def extract_wikilinks(content: str) -> list[str]:
    return WIKILINK_RE.findall(content)


def categorize_pages(pages: list[dict]) -> dict:
    categories = {'concepts': [], 'summaries': [], 'queries': [], 'other': []}
    for p in pages:
        rel = p['relative_path']
        if rel.startswith('concepts/'):
            categories['concepts'].append(p)
        elif rel.startswith('summaries/'):
            categories['summaries'].append(p)
        elif rel.startswith('queries/'):
            categories['queries'].append(p)
        else:
            categories['other'].append(p)
    return categories


def generate_aliases(title: str, tags: list[str], links: list[str]) -> str:
    parts = [title]
    parts.extend(tags[:3])
    seen = {title.lower()}
    aliases = []
    for p in parts:
        if p.lower() not in seen:
            aliases.append(p)
            seen.add(p.lower())
    return ', '.join(aliases[:5])


def build_index(wiki_dir: Path) -> str:
    pages = []
    for md_file in wiki_dir.rglob('*.md'):
        if md_file.name.startswith('_') or md_file.name in EXCLUDED_FILES:
            continue
        rel = md_file.relative_to(wiki_dir)
        content = md_file.read_text(encoding='utf-8')
        fm = parse_frontmatter(content)
        links = extract_wikilinks(content)
        tags = [t.strip() for t in fm.get('tags', '').split(',') if t.strip()]
        pages.append({
            'relative_path': str(rel),
            'title': fm.get('title', md_file.stem),
            'tags': tags,
            'links': links,
            'created': fm.get('created', ''),
            'source': fm.get('source', ''),
            'concepts': fm.get('concepts', ''),
        })

    cats = categorize_pages(pages)
    lines = [
        f'# Wiki Index',
        f'',
        f'> Auto-generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}',
        f'> Pages: {len(pages)} | Concepts: {len(cats["concepts"])} | Summaries: {len(cats["summaries"])} | Queries: {len(cats["queries"])}',
        f'',
    ]

    if cats['concepts']:
        lines.append('## Concepts')
        lines.append('')
        for p in sorted(cats['concepts'], key=lambda x: x['title']):
            aliases = generate_aliases(p['title'], p['tags'], p['links'])
            lines.append(f'## [[{p["title"]}]]')
            lines.append(f'also: {aliases}')
            lines.append(f'updated: {p["created"] or "unknown"}')
            lines.append('')

    if cats['summaries']:
        lines.append('## Summaries')
        lines.append('')
        for p in sorted(cats['summaries'], key=lambda x: x['title']):
            lines.append(f'- [[{p["title"]}]] — _{p["relative_path"]}_')
        lines.append('')

    if cats['queries']:
        lines.append('## Queries')
        lines.append('')
        for p in sorted(cats['queries'], key=lambda x: x['created'], reverse=True):
            lines.append(f'- [[{p["title"]}]] — {p["created"] or "unknown"}')
        lines.append('')

    if cats['other']:
        lines.append('## Other Pages')
        lines.append('')
        for p in sorted(cats['other'], key=lambda x: x['title']):
            lines.append(f'- [[{p["title"]}]]')
        lines.append('')

    return '\n'.join(lines)


def main():
    if len(sys.argv) < 2:
        print('Usage: python rebuild_index.py <wiki-dir>')
        sys.exit(1)

    wiki_dir = Path(sys.argv[1])
    if not wiki_dir.is_dir():
        print(f'Error: {wiki_dir} is not a directory')
        sys.exit(1)

    index_content = build_index(wiki_dir)
    index_path = wiki_dir / 'index.md'

    if index_path.exists():
        existing = index_path.read_text(encoding='utf-8')
        fm_match = FRONTMATTER_RE.match(existing)
        if fm_match:
            fm = fm_match.group(0)
            index_content = fm + '\n\n' + index_content

    index_path.write_text(index_content, encoding='utf-8')
    print(f'Index written to {index_path} ({len(index_content)} bytes)')


if __name__ == '__main__':
    main()
