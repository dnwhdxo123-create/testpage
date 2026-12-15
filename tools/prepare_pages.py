"""Prepare a clean Pages artifact from the current build manifest only."""
from pathlib import Path
import argparse
import json
import re
import shutil


def noindex_html(text):
    meta = '<meta name="robots" content="noindex, follow">'
    if re.search(r'<meta\s+[^>]*name=[\"\']robots[\"\']', text, re.I):
        return re.sub(r'<meta\s+[^>]*name=[\"\']robots[\"\'][^>]*>', meta, text, flags=re.I)
    if re.search(r'</head\s*>', text, re.I):
        return re.sub(r'</head\s*>', lambda m: meta + m.group(0), text, count=1, flags=re.I)
    # Some legacy demo documents use HTML's implicit head element.
    return re.sub(r'<html\b[^>]*>', lambda m: m.group(0) + meta, text, count=1, flags=re.I)


def prepare(root, output):
    root, output = Path(root).resolve(), Path(output).resolve()
    # No recursive deletion: use a new, empty build folder every time.
    if output == root or root not in output.parents or output.exists():
        raise ValueError('Output must be a new folder inside the checkout')
    output.mkdir(parents=True)
    manifest = json.loads((root / 'build-manifest.json').read_text(encoding='utf-8'))
    paths = ['index.html' if p == '/' else p.strip('/') + '/index.html' for p in manifest['pages']]
    paths += ['sitemap.xml', 'robots.txt', 'rss.xml', 'CNAME', 'academy.html']
    for path in paths:
        src, dest = root / path, output / path
        if not src.is_file():
            raise ValueError('Missing public file: ' + path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    for directory in ('assets', 'css', 'js', 'demos'):
        shutil.copytree(root / directory, output / directory)
    # Keep old pages accessible through existing links without indexing copies
    # of the main site or interactive sample screens.
    for path in [output / 'academy.html', *(output / 'demos').rglob('*.html')]:
        path.write_text(noindex_html(path.read_text(encoding='utf-8')), encoding='utf-8')
    (output / '.nojekyll').write_text('', encoding='utf-8')
    # No backend, source files, backups, stale deleted articles, or test scripts.
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='_site')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    print('Prepared Pages artifact:', prepare(root, root / args.output))
