from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urlsplit
import json, re, xml.etree.ElementTree as ET
from site_seo import public_articles

ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'build-manifest.json').read_text(encoding='utf-8'))
class Parse(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[]; self.links=[]; self.assets=[]; self.h1=0; self.titles=[]; self.scripts=[]; self.json=False; self.buffer=''; self.main=False; self.main_text=''; self.foot=False; self.footer=''; self.canon=[]; self.description=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='h1':self.h1+=1
        if tag=='a':self.links.append(a.get('href',''))
        if tag=='script' and 'src' in a:self.assets.append(a['src'])
        if tag in ['img','iframe','source'] and 'src' in a:self.assets.append(a['src'])
        if tag=='video' and 'poster' in a:self.assets.append(a['poster'])
        if tag=='script' and a.get('type')=='application/ld+json':self.json=True; self.buffer=''
        if tag=='meta' and a.get('name')=='description':self.description=bool(a.get('content'))
        if tag=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
        if tag=='link' and a.get('rel')=='stylesheet':self.assets.append(a['href'])
        if tag=='main':self.main=True
        if tag=='footer':self.foot=True
    def handle_endtag(self,tag):
        if tag=='script' and self.json:self.scripts.append(json.loads(self.buffer)); self.json=False
        if tag=='main':self.main=False
        if tag=='footer':self.foot=False
    def handle_data(self,data):
        if self.json:self.buffer+=data
        if self.main:self.main_text+=data
        if self.foot:self.footer+=data

parsers={}
for route in manifest['pages']:
    path=ROOT/('index.html' if route=='/' else route.strip('/')+'/index.html')
    content=path.read_text(encoding='utf-8')
    p=Parse();p.feed(content);parsers[route]=p
    assert p.h1==1,(route,'H1',p.h1)
    assert all(n==1 for n in Counter(p.ids).values()),(route,'duplicate IDs')
    assert p.canon==['https://koreaai-sinchon.com'+route],(route,'canonical')
    assert p.description and p.scripts,(route,'metadata')
    assert len(p.main_text)>40,(route,'missing static body')
    assert all(old not in content for old in ['넥스트빌드','NEXT BUILD']),(route,'old brand')
    site_header=re.search(r'<header class="site-header.*?</header>',content,re.S).group(0)
    assert '코리아AI아카데미' not in site_header,(route,'site header retains STACKON branding; physical classrooms have their proper institution name')
    assert 'STACKON.' in content,(route,'missing brand')
    general_content=re.sub(r'<section class="campus-visit.*?</section>','',content,flags=re.S)
    assert '신촌' not in general_content and 'SINCHON' not in general_content,(route,'campus-specific branding outside the requested visit information')
    assert '사업자등록번호' not in p.footer and '신촌점' not in p.footer,(route,'removed footer')
    for src in p.assets:
        u=urlsplit(src)
        if not u.netloc:assert (ROOT/u.path.lstrip('/')).is_file(),(route,'missing asset',src)

for route,p in parsers.items():
    for link in p.links:
        u=urlsplit(link)
        if u.scheme or u.netloc:continue
        dest=u.path or route
        if dest=='/academy.html':continue
        if dest in ['/rss.xml','/sitemap.xml']:assert (ROOT/dest[1:]).is_file();continue
        if dest.startswith('/assets/'):
            assert (ROOT/dest.lstrip('/')).is_file(),(route,'missing linked media',dest)
            continue
        assert dest in parsers,(route,'broken route',dest)
        if u.fragment:assert u.fragment in parsers[dest].ids,(route,'missing fragment',dest,u.fragment)

ns={'sm':'http://www.sitemaps.org/schemas/sitemap/0.9'}
sitemap=ET.parse(ROOT/'sitemap.xml')
assert len(sitemap.findall('sm:url',ns))==len(manifest['indexable_pages'])
feed=ET.parse(ROOT/'rss.xml')
articles=public_articles(json.loads((ROOT/'content/articles.json').read_text(encoding='utf-8')))
assert len(feed.findall('./channel/item'))==len(articles)
for a in articles:
    route=f'/insights/{a["category"]}/{a["slug"]}/'
    assert len(parsers[route].main_text)>1000
    graph=parsers[route].scripts[0]['@graph']
    assert any(x['@type']=='Article' for x in graph)
    assert any(x['@type']=='BreadcrumbList' for x in graph)

print(f'PASS: {len(parsers)} static pages; local links/fragments/assets, single H1, metadata/JSON-LD, renamed brand, removed footer, {len(articles)} complete articles, sitemap and RSS.')
home=(ROOT/'index.html').read_text(encoding='utf-8')
shelf=json.loads((ROOT/'content/home-shelf.json').read_text(encoding='utf-8'))
available_slugs={a['slug'] for a in articles}
assert home.count('class="manuscript-placeholder"')==10-sum(slug in available_slugs for slug in shelf['article_slugs'][:10])
assert 'id="latest-guides"' in home
assert home.index('class="stackon-hero"') < home.index('id="latest-guides"') < home.index('class="section-block problem-section"')
assert '<h2 id="manuscript-title">교육 인사이트</h2>' in home
print('PASS: no campus wording; education insight articles and remaining slots immediately between the hero and learning concerns.')
consult=(ROOT/'consultation/index.html').read_text(encoding='utf-8')
assert '개인정보 수집·이용 동의' in consult and '광고 유입 분석 동의' in consult
assert 'Google 스프레드시트' not in consult and '스프레드시트' not in consult and '저장 위치' not in consult
assert consult.index('/js/consultation-submit.js') < consult.index('/js/consultation-form.js')
assert 'id="message-result"' not in consult and 'id="consult-message"' not in consult
assert 'id="draft-controls"' not in consult and 'id="copy-consult"' not in consult
assert '문의 남기기</button>' in consult
assert '/js/consultation-store.js' not in consult
assert 'id="required-consent" type="checkbox" required' in consult
assert 'id="ads-consent" type="checkbox" name="adsConsent"' in consult
print('PASS: required/optional consent separation, storage module order, and no storage-provider/location wording.')

for route in manifest['pages']:
    html=(ROOT/('index.html' if route=='/' else route.strip('/')+'/index.html')).read_text(encoding='utf-8')
    assert html.count('/js/analytics.js?')==1
    assert html.count('id="analytics-choice"')==1
    assert '/privacy/' in html
assert 'id="analytics"' in (ROOT/'privacy/index.html').read_text(encoding='utf-8')
assert 'data-analytics-settings' in (ROOT/'privacy/index.html').read_text(encoding='utf-8')
for route,p in parsers.items():
    assert 'RSS' not in p.footer and '방문 통계 설정' not in p.footer,(route,'removed footer controls')
print('PASS: GA4 choice controls on every page with a linked privacy notice.')

assert 'id="consult-date"' not in consult and 'id="consult-note"' not in consult
print('PASS: retired visit-date and free-text fields removed from the form.')

for route in manifest['pages']:
    html=(ROOT/('index.html' if route=='/' else route.strip('/')+'/index.html')).read_text(encoding='utf-8')
    assert 'class="reserve-button" href="/consultation/">문의 남기기</a>' in html
print('PASS: header inquiry label is consistent across all pages.')

first_article='/insights/data-analysis/python-data-analysis-machine-learning/'
if 'python-data-analysis-machine-learning' in available_slugs:
    if 'python-data-analysis-machine-learning' in shelf['article_slugs'][:10]:
        assert first_article in home and '/assets/articles/data-workbench-cover.png' in home
    feature=(ROOT/first_article.strip('/')/'index.html').read_text(encoding='utf-8')
    assert feature.count('role="tab"')==5 and feature.count('role="tabpanel"')==5
    assert '/css/data-guide.css?' in feature and '/js/data-guide.js?' in feature
    assert 'data-guide-prose' in feature and 'learn-project' in feature
    assert '가상 예시' in feature
print('PASS: published manuscripts populate the homepage; unpublished/deleted items are omitted.')

assert 'class="hero-inquiry-button" href="/consultation/"' in home
assert '카카오톡으로 교육 상담하기' not in home
assert 'class="learning-carousel"' in home and home.count('class="problem-card"')==4
assert 'data-carousel-prev' in home and 'data-carousel-next' in home and 'data-carousel-toggle' in home
for route in manifest['pages']:
    path=ROOT/('index.html' if route=='/' else route.strip('/')+'/index.html')
    content=path.read_text(encoding='utf-8')
    for band in re.findall(r'<section class="consult-band">.*?</section>',content):
        assert '카카오톡 상담' not in band and '문의 남기기' in band
print('PASS: hero opens the inquiry form; concerns carousel has four cards and controls; shared consultation banners show a single inquiry action.')
