"""Canonical-only sitemaps and source-based article modification dates (stdlib)."""
from datetime import datetime, timezone
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import subprocess
import xml.etree.ElementTree as ET

NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'


def public_articles(items):
    return [a for a in items if a.get('status', 'published') == 'published']


class PageSEO(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonicals.append(a.get('href', ''))
        if tag == 'meta' and a.get('name', '').lower() in ('robots', 'googlebot'):
            tokens = a.get('content', '').lower().replace(',', ' ').split()
            self.noindex |= 'noindex' in tokens or 'none' in tokens


def excluded_route(route, config):
    return route in config['excluded_routes'] or any(
        route.startswith(prefix) for prefix in config['excluded_prefixes'])


class SourceDates:
    """Find the commit that last changed this article, not another JSON entry.

    Missing Git history falls back to explicit editorial dates; it never uses a
    file's checkout/build mtime, which would change on every deployment.
    """
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.git_available = self.git('rev-parse', '--show-toplevel') == self.root.as_posix()

    @lru_cache(maxsize=None)
    def git(self, *args):
        try:
            return subprocess.check_output(
                ['git', '-C', str(self.root), *args], encoding='utf-8',
                stderr=subprocess.DEVNULL, timeout=30).strip()
        except (OSError, subprocess.SubprocessError):
            return ''

    @lru_cache(maxsize=None)
    def revision_articles(self, sha):
        try:
            return json.loads(self.git('show', sha + ':content/articles.json'))
        except (ValueError, TypeError):
            return []

    def article(self, article):
        explicit = article.get('modified', article['date'])
        candidates = [explicit]
        if not self.git_available:
            return max(candidates)
        key = (article['category'], article['slug'])
        oldest_equal = None
        for sha in self.git('log', '--format=%H', '--', 'content/articles.json').splitlines():
            previous = next((a for a in self.revision_articles(sha)
                             if (a.get('category'), a.get('slug')) == key), None)
            if previous != article:
                break
            oldest_equal = sha
        if oldest_equal:
            candidates.append(self.git('show', '-s', '--format=%cI', oldest_equal))
        # Template and shared generator changes can also change the article.
        dependencies = ['tools/build_site.py', 'tools/article_media.py']
        if article.get('template'):
            dependencies.append('site-source/' + article['template'])
        changed = self.git('log', '-1', '--format=%cI', '--', *dependencies)
        if changed:
            candidates.append(changed)
        return max((v for v in candidates if v), key=parse_date)


def parse_date(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


def write_sitemap(root, pages, domain, article_dates):
    root = Path(root)
    ET.register_namespace('', NS)
    urlset = ET.Element('{' + NS + '}urlset')
    included = []
    for route in pages:
        target = root / ('index.html' if route == '/' else route.strip('/') + '/index.html')
        seo = PageSEO()
        seo.feed(target.read_text(encoding='utf-8'))
        if seo.canonicals != [domain + route]:
            raise ValueError('Canonical URL mismatch: ' + route)
        if seo.noindex:
            continue
        url = seo.canonicals[0]
        parsed = urlsplit(url)
        if parsed.query or parsed.fragment or parsed.scheme != 'https' or not url.startswith(domain + '/'):
            raise ValueError('Invalid sitemap URL: ' + url)
        if url in included:
            raise ValueError('Duplicate sitemap URL: ' + url)
        included.append(url)
        node = ET.SubElement(urlset, '{' + NS + '}url')
        ET.SubElement(node, '{' + NS + '}loc').text = url
        if route in article_dates:
            lastmod = article_dates[route]
            parse_date(lastmod)
            ET.SubElement(node, '{' + NS + '}lastmod').text = lastmod
    ET.indent(urlset, space='  ')
    ET.ElementTree(urlset).write(root / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    return included
