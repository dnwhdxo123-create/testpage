"""Validate crawlable URLs and real draft/publish/edit/delete build behavior."""
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
from urllib.parse import urlsplit
import argparse
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from prepare_pages import prepare
from site_seo import NS, PageSEO, SourceDates, parse_date

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://koreaai-sinchon.com'


def validate(site, artifact=False):
    manifest = json.loads((ROOT / 'build-manifest.json').read_text(encoding='utf-8'))
    data = (site / 'sitemap.xml').read_bytes()
    assert not data.startswith(b'\xef\xbb\xbf')
    tree = ET.fromstring(data.decode('utf-8'))
    assert tree.tag == '{' + NS + '}urlset'
    urls = [node.find('{' + NS + '}loc').text for node in tree]
    assert len(urls) == len(set(urls)) and urls
    assert set(urls) == {DOMAIN + p for p in manifest['indexable_pages']}
    assert DOMAIN + '/' in urls and DOMAIN + '/courses/' in urls
    for route in manifest['pages']:
        target = site / ('index.html' if route == '/' else route.strip('/') + '/index.html')
        seo = PageSEO()
        seo.feed(target.read_text(encoding='utf-8'))
        assert seo.canonicals == [DOMAIN + route], route
        assert (DOMAIN + route in urls) != seo.noindex, route
    for node in tree:
        url = node.find('{' + NS + '}loc').text
        u = urlsplit(url)
        assert u.scheme == 'https' and u.netloc == 'koreaai-sinchon.com'
        assert not u.query and not u.fragment and not u.path.endswith('index.html')
        assert not any(p in u.path for p in ['/admin/', '/private/', '/test/', '/tests/', '/demos/', '/backups/'])
        lastmod = node.find('{' + NS + '}lastmod')
        if lastmod is not None:
            parse_date(lastmod.text)
    assert DOMAIN + '/sitemap.xml' in (site / 'robots.txt').read_text(encoding='utf-8')
    if artifact:
        assert (site / '.nojekyll').exists()
        for directory in ('backend', 'content', 'tools', 'site-source', 'backups'):
            assert not (site / directory).exists(), directory
        for file in [site / 'academy.html', *(site / 'demos').rglob('*.html')]:
            seo = PageSEO()
            seo.feed(file.read_text(encoding='utf-8'))
            assert seo.noindex, file
    print(f'PASS: {len(urls)} canonical HTTPS URLs; XML/UTF-8; no duplicate, private, demo, empty or noindex URLs; robots discovery.')


def check_source_dates():
    # Editing B must not falsely update A's article-specific change date.
    a_old = {'category': 'data-analysis', 'slug': 'a', 'title': 'Old', 'date': '2026-01-01'}
    a = dict(a_old, title='New')
    b_old = dict(a_old, slug='b')
    b = dict(b_old, title='New B')
    responses = {
        ('rev-parse', '--show-toplevel'): ROOT.as_posix(),
        ('log', '--format=%H', '--', 'content/articles.json'): 'c3\nc2\nc1',
        ('show', 'c3:content/articles.json'): json.dumps([a, b]),
        ('show', 'c2:content/articles.json'): json.dumps([a, b_old]),
        ('show', 'c1:content/articles.json'): json.dumps([a_old, b_old]),
        ('show', '-s', '--format=%cI', 'c2'): '2026-01-02T10:00:00+09:00',
        ('log', '-1', '--format=%cI', '--', 'tools/build_site.py', 'tools/article_media.py'): '2026-01-01T10:00:00+09:00',
    }
    class History(SourceDates):
        def git(self, *args):
            return responses.get(args, '')
    assert History(ROOT).article(a) == '2026-01-02T10:00:00+09:00'
    print('PASS: article modification date follows its own Git content history, not another article or checkout time.')


def check_lifecycle():
    with TemporaryDirectory(prefix='stackon-seo-') as temporary:
        # The only cleanup target is this freshly created system-temp folder.
        assert Path(temporary).resolve().parent == Path(gettempdir()).resolve()
        sandbox = Path(temporary) / 'site'
        sandbox.mkdir()
        for directory in ('content', 'site-source', 'tools', 'assets', 'css', 'js', 'demos'):
            shutil.copytree(ROOT / directory, sandbox / directory,
                            ignore=shutil.ignore_patterns('__pycache__'))
        for file in ('CNAME', 'academy.html'):
            shutil.copy2(ROOT / file, sandbox / file)
        article_file = sandbox / 'content/articles.json'
        articles = json.loads(article_file.read_text(encoding='utf-8'))
        fixture = dict(next(a for a in articles if a.get('format') != 'data-guide'))
        fixture.update(slug='seo-lifecycle-fixture', title='SEO lifecycle fixture', status='draft')
        route = f'/insights/{fixture["category"]}/{fixture["slug"]}/'
        shelf_file = sandbox / 'content/home-shelf.json'
        shelf = json.loads(shelf_file.read_text(encoding='utf-8'))
        shelf['article_slugs'] = [fixture['slug']]
        shelf_file.write_text(json.dumps(shelf, ensure_ascii=False), encoding='utf-8')

        def build(present, indexable, include=True):
            article_file.write_text(json.dumps(articles + ([fixture] if include else []), ensure_ascii=False), encoding='utf-8')
            subprocess.run([sys.executable, str(sandbox / 'tools/build_site.py')],
                           check=True, capture_output=True, text=True, encoding='utf-8')
            manifest = json.loads((sandbox / 'build-manifest.json').read_text(encoding='utf-8'))
            assert (route in manifest['pages']) == present
            assert (route in manifest['indexable_pages']) == indexable
            rss = (sandbox / 'rss.xml').read_text(encoding='utf-8')
            assert (DOMAIN + route in rss) == present
            home = (sandbox / 'index.html').read_text(encoding='utf-8')
            assert ('class="manuscript-card"' in home) == present

        build(False, False)
        fixture['status'] = 'published'
        build(True, True)
        fixture['title'] = 'Edited SEO lifecycle fixture'
        build(True, True)
        assert fixture['title'] in (sandbox / route.strip('/') / 'index.html').read_text(encoding='utf-8')
        fixture['indexable'] = False
        build(True, False)
        fixture['status'] = 'private'
        build(False, False)
        build(False, False, include=False)
        # The old generated file still exists in the checkout; it must not ship.
        assert (sandbox / route.strip('/') / 'index.html').exists()
        artifact = prepare(sandbox, sandbox / '_site')
        assert not (artifact / route.strip('/') / 'index.html').exists()
    print('PASS: draft → publish → edit → noindex → private → delete; homepage/RSS/sitemap update and stale files do not deploy.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--artifact')
    args = parser.parse_args()
    validate(ROOT / args.artifact if args.artifact else ROOT, bool(args.artifact))
    if not args.artifact:
        check_source_dates()
        check_lifecycle()
