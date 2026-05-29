"""Print wiki status: page counts, most connected, orphans, pending.

Usage:
    python wiki_status.py <wiki-dir>
"""
import sys
import json
from pathlib import Path


EXCLUDED_FILES = {'index.md', 'log.md'}
EXCLUDED_PREFIX = '_'


def count_files(directory: Path) -> int:
    if not directory.is_dir():
        return 0
    return sum(1 for f in directory.rglob('*.md') if not f.name.startswith(EXCLUDED_PREFIX))


def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    if len(sys.argv) < 2:
        print('Usage: python wiki_status.py <wiki-dir>')
        sys.exit(1)

    wiki_dir = Path(sys.argv[1])
    if not wiki_dir.is_dir():
        print(f'Error: {wiki_dir} is not a directory')
        sys.exit(1)

    summaries = count_files(wiki_dir / 'summaries')
    concepts = count_files(wiki_dir / 'concepts')
    queries = count_files(wiki_dir / 'queries')
    output = count_files(wiki_dir / 'output')
    total = summaries + concepts + queries + output + 2  # index + log

    backlinks_raw = load_json(wiki_dir / '_backlinks.json')
    # Support both flat {page: {outgoing, backlinks}} and nested {pages: {page: ...}} formats
    backlinks_data = backlinks_raw.get('pages', backlinks_raw) if isinstance(backlinks_raw, dict) else {}

    most_connected = sorted(
        [(page, len(data.get('backlinks', []))) for page, data in backlinks_data.items()],
        key=lambda x: -x[1],
    )[:5]

    orphans = [
        page for page, data in backlinks_data.items()
        if not data.get('backlinks') and Path(page).name not in EXCLUDED_FILES
    ]

    sep = '─' * 45
    print(sep)
    print(f'  Wiki: {wiki_dir}')
    print(sep)
    print(f'  Summaries:      {summaries}')
    print(f'  Concepts:       {concepts}')
    print(f'  Queries filed:  {queries}')
    print(f'  Output files:   {output}')
    print(f'  Total pages:    {total}')
    print()

    if most_connected:
        print('  Most connected (backlinks):')
        for i, (page, refs) in enumerate(most_connected, 1):
            print(f'    {i}. {page} — {refs} refs')
        print()

    if orphans:
        print(f'  Orphans ({len(orphans)}):')
        for page in orphans[:10]:
            print(f'    - {page}')
        if len(orphans) > 10:
            print(f'    ... and {len(orphans) - 10} more')
        print()

    print(sep)


if __name__ == '__main__':
    main()
