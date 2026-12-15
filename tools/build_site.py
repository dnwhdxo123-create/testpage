"""Build public HTML, article/category pages, sitemap and RSS from versioned sources."""
from pathlib import Path
from html import escape as e
from urllib.parse import quote
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta
import json, re, shutil
from xml.sax.saxutils import escape as xe
from site_seo import SourceDates, excluded_route, public_articles, write_sitemap
from curriculum_sections import build_curriculum_sections
from visit_section import visit_section
from article_media import article_cover, article_toc, live_example

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://koreaai-sinchon.com'
DATE = '2026-12-15'
VERSION = '20261214-8'
KAKAO = 'https://open.kakao.com/o/sD28nP0h'
PHOTO = 'https://ldb-phinf.pstatic.net/20190907_116/1567836397905e9Fhg_JPEG/1mLR3jFTRXXKLYyqhCiCJyOl.jpg'
ARTICLES = public_articles(json.loads((ROOT/'content/articles.json').read_text(encoding='utf-8')))
SEO = json.loads((ROOT/'content/seo.json').read_text(encoding='utf-8'))
CATEGORIES = {'technology':'IT 기술 트렌드','programming':'프로그래밍','ai-vibe-coding':'AI·바이브코딩','web-development':'웹 개발','data-analysis':'데이터·머신러닝','cloud-security':'클라우드·정보보안','certification':'IT 자격증','career':'취업·커리어'}
COURSES = [
 dict(slug='python-vibe-coding',name='파이썬·바이브코딩',en='PYTHON & AI DEVELOPMENT',title='AI와 함께 만드는<br>나의 첫 번째 프로그램',desc='프로그래밍의 첫걸음부터 AI 활용 개발까지. 코드를 이해하고 직접 구현하는 경험으로 연결합니다.',tags=['Python','Claude','Streamlit','GitHub'],audience=['코딩을 처음 시작하고 싶은 분','AI를 활용해 직접 프로그램을 만들고 싶은 분','문법 공부 이후의 학습 방향이 궁금한 분'],steps=['프로그래밍 기초','데이터 활용과 문제 해결','AI 협업 개발','나만의 프로젝트'],output='입력과 처리 흐름을 갖춘 작은 웹앱이나 개인용 도구',jobs='프로그래밍 입문 · AI 활용 개발 · 데이터 분석 연계',visual='python',note='세부 편성과 개설 일정은 상담 시 확인해주세요.'),
 dict(slug='fullstack-development',name='웹·풀스택 개발',en='WEB & FULL STACK',title='화면과 서버를 연결해<br>하나의 웹서비스로',desc='Java 기초와 데이터베이스, Spring Boot와 React를 연결하며 웹서비스의 전체 흐름을 이해합니다.',tags=['Java','Spring Boot','React','MySQL'],audience=['웹 개발을 체계적으로 시작하고 싶은 분','화면과 서버가 연결되는 과정이 궁금한 분','직접 동작하는 웹 프로젝트를 만들고 싶은 분'],steps=['언어와 객체지향 기초','데이터와 서버 처리','웹 화면과 API 연결','프로젝트 구현과 확인'],output='데이터베이스와 연결된 CRUD 게시판',jobs='프론트엔드 · 백엔드 · 풀스택 개발 학습',visual='web',note='학습 방향과 사용 기술을 소개하는 안내입니다. 자세한 수강 조건은 별도 확인해주세요.'),
 dict(slug='data-analysis',name='데이터 분석·AI',en='DATA & MACHINE LEARNING',title='데이터 속 질문을<br>설명할 수 있는 결과로',desc='Python과 데이터베이스의 기초를 바탕으로 데이터를 정리하고 분석해 결과를 해석하는 흐름을 배웁니다.',tags=['Python','SQL','Pandas','머신러닝'],audience=['데이터 분석을 시작하고 싶은 분','Python과 SQL의 활용 방법이 궁금한 분','공공데이터를 활용해 분석 결과를 만들고 싶은 분'],steps=['프로그래밍과 데이터 기초','수집과 정리','분석과 시각화','결과 해석과 프로젝트'],output='데이터 정리 과정과 해석을 담은 분석 프로젝트',jobs='데이터 분석 · 데이터 활용 업무 · AI 학습 연계',visual='data',note='개별 분석 주제와 실습 범위는 교육과정에 따라 달라집니다.'),
 dict(slug='cloud-security',name='클라우드·정보보안',en='CLOUD & SECURITY',title='서비스를 만드는 기술에서<br>안정적으로 운영하는 기술로',desc='네트워크와 Linux의 기초를 바탕으로 서버, 컨테이너와 클라우드의 연결 구조를 살펴봅니다.',tags=['Network','Linux','Docker','Cloud'],audience=['서버와 클라우드 구조가 궁금한 분','네트워크와 Linux의 기초를 다지고 싶은 분','인프라 운영과 보안 분야를 탐색하고 싶은 분'],steps=['네트워크와 운영체제','서버와 서비스 이해','컨테이너와 클라우드','운영·보안 실습'],output='서버와 컨테이너를 연결한 인프라 실습 기록',jobs='서버 운영 · 클라우드 인프라 · 정보보안 학습',visual='cloud',note='특정 자격 취득이나 취업 결과를 보장하는 과정 안내가 아닙니다.'),
 dict(slug='certification',name='IT 자격증',en='IT CERTIFICATION',title='자격증 공부도<br>나의 진로와 연결되도록',desc='관심 직무와 현재 학습 수준에 맞춰 자격증 준비 방향을 상담합니다.',tags=['학습 수준 점검','시험 범위 확인','개념과 문제 연결'],audience=['관심 직무에 필요한 자격증을 알아보는 분','개념 학습과 문제 풀이의 연결이 필요한 분','현재 수준에 맞는 준비 방향이 궁금한 분'],steps=['목표 자격 확인','응시 조건과 범위 점검','기초 개념 정리','학습 계획 수립'],output='현재 수준에 맞춘 자격증 학습 방향',jobs='관심 IT 직무와 연계한 학습 계획',visual='cert',note='자격증 분야는 상담 안내입니다. 운영 종목·개설 여부·일정은 별도 확인이 필요합니다.')
]
COURSE_MAP = {c['slug']:c for c in COURSES}
PAGES = {}
INTAKE_ENDPOINT = json.loads((ROOT/'content/intake.json').read_text(encoding='utf-8'))['endpoint']
INTAKE_ENABLED = bool(re.fullmatch(r'https://script\.google\.com/macros/s/[a-zA-Z0-9_-]+/exec', INTAKE_ENDPOINT))

def link(text, href, cls='text-link'):
    return f'<a class="{cls}" href="{e(href,quote=True)}">{text}</a>'
def label(s): return f'<span class="section-kicker">{s}</span>'
def intro(kicker,title,desc='',center=False):
    return f'<div class="block-heading {"center" if center else ""}">{label(kicker)}<h2>{title}</h2>'+ (f'<p>{desc}</p>' if desc else '')+'</div>'
def cta(title='당신의 목표에 맞는 학습 방향을<br>함께 설계합니다.',desc='현재 학습 수준부터 관심 분야까지, 가까운 교육 공간에서 편하게 이야기 나눠보세요.'):
    return f'<section class="consult-band"><div class="content-wrap"><div>{label("YOUR NEXT STEP")}<h2>{title}</h2><p>{desc}</p></div><div>{link("문의 남기기","/consultation/","primary-button")}</div></div></section>'
def art_url(a): return f'/insights/{a["category"]}/{a["slug"]}/'

source_dates = SourceDates(ROOT)
ARTICLE_DATES = {art_url(a): source_dates.article(a) for a in ARTICLES}

def visual(kind, compact=False):
    cls='tech-visual '+kind+(' compact' if compact else '')
    if kind in ('python','ai'):
        inside='<div class="visual-tabs"><i></i><i></i><i></i><span>idea.py</span></div><div class="code-lines"><span><em>def</em> build_idea(goal):</span><span>　steps = understand(goal)</span><span>　result = create(steps)</span><span>　<em>return</em> result</span></div><div class="code-result"><b>✦</b> 생각에서, 동작하는 결과로.</div>'
    elif kind=='web':
        inside='<div class="visual-tabs"><i></i><i></i><i></i><span>my-project.app</span></div><div class="web-preview"><b>Project workspace</b><span>할 일을 만들고, 진행 상황을 확인해요.</span><div><i>기획 정리</i><i>화면 개발</i><i>서버 연결</i></div><div class="web-preview-bottom">React <strong>API</strong> Spring <strong>DB</strong></div></div>'
    elif kind=='data':
        inside='<div class="visual-tabs"><i></i><i></i><i></i><span>data / insights</span></div><div class="data-preview"><span>질문에서 발견으로</span><b>Data tells a story.</b><div class="data-bars">'+''.join(f'<i style="--height:{h}%"></i>' for h in [32,55,43,78,65,91])+'</div></div>'
    elif kind=='cloud':
        inside='<div class="visual-tabs"><i></i><i></i><i></i><span>infrastructure</span></div><div class="infra-preview"><b>Cloud</b><div><span>Network</span><span>Linux</span><span>Security</span></div><p><i></i> Build. Connect. Operate.</p></div>'
    elif kind=='career':
        inside='<div class="visual-tabs"><i></i><i></i><i></i><span>my portfolio</span></div><div class="career-preview"><span>MY PROJECT</span><b>무엇을, 왜,<br>어떻게 만들었나요?</b><div>문제 발견　·　선택　·　검증</div></div>'
    else:
        inside='<div class="visual-tabs"><i></i><i></i><i></i><span>learning plan</span></div><div class="cert-preview"><b>나의 다음 목표</b><span>✓ 기초 개념 이해</span><span>✓ 문제와 연결하기</span><span>□ 학습 계획 세우기</span></div>'
    return f'<div class="{cls}" aria-hidden="true">{inside}</div>'

def course_cards():
    return '<div class="course-grid">'+''.join(f'<a class="course-card reveal" href="/courses/{c["slug"]}/">{visual(c["visual"],True)}<div class="course-card-body"><span>{c["en"]}</span><h3>{c["name"]}</h3><p>{c["desc"]}</p><b>교육 방향 알아보기</b></div></a>' for c in COURSES)+'</div>'
def article_image(a):
    if a.get('thumbnail'):
        return f'<img src="{e(a["thumbnail"],quote=True)}" width="800" height="800" loading="lazy" alt="{e(a.get("thumbnail_alt",a["title"]),quote=True)}">'
    return visual(a['visual'],True)

def article_cards(items):
    return '<div class="article-grid">'+''.join(f'<article class="article-card reveal" data-category="{a["category"]}" data-title="{e(a["title"])}">{link(article_image(a),art_url(a),"article-image")}<div class="article-card-body"><span>{CATEGORIES[a["category"]]}</span><h3>{link(e(a["title"]),art_url(a),"article-title")}</h3><p>{e(a["description"])}</p><small>교육 인사이트 · {a["date"]}</small></div></article>' for a in items)+'</div>'

def manuscript_shelf():
    config=json.loads((ROOT/'content/home-shelf.json').read_text(encoding='utf-8'))
    selected=[]
    for slug in config['article_slugs'][:10]:
        article=next((a for a in ARTICLES if a['slug']==slug),None)
        if article is None: continue  # Deleted/unpublished manuscripts leave an empty slot.
        selected.append(article)
    cards=[]
    for a in selected:
        image=(f'<img src="{e(a["thumbnail"],quote=True)}" width="440" height="440" loading="lazy" alt="{e(a.get("thumbnail_alt",a["title"]),quote=True)}">' if a.get('thumbnail') else visual(a['visual'],True))
        cards.append(f'<article class="manuscript-card"><a class="manuscript-image" href="{art_url(a)}">{image}</a><div class="manuscript-meta"><span>{CATEGORIES[a["category"]]}</span><time datetime="{a["date"]}">{a["date"]}</time></div><h3>{link(e(a["title"]),art_url(a),"manuscript-title")}</h3></article>')
    for _ in range(10-len(selected)):
        cards.append('<div class="manuscript-placeholder" aria-hidden="true"><div class="manuscript-placeholder-image"><svg viewBox="0 0 40 48" fill="none"><path d="M9 4h16l8 8v31H7V4h2Z"/><path d="M24 4v10h9M13 23h14M13 29h14M13 35h8"/></svg><span>이미지 등록 예정</span></div><div class="manuscript-meta"><span>원고 준비 중</span></div><p>원고 제목이 들어갈 자리</p><i class="manuscript-placeholder-line"></i></div>')
    empty='<p class="manuscript-empty-note">원고와 이미지가 준비되면 이곳에 한 편씩 소개합니다.</p>' if not selected else ''
    return f'<section class="manuscript-shelf" id="latest-guides" aria-labelledby="manuscript-title"><div class="content-wrap"><div class="manuscript-heading"><div><span>NEW ARTICLES</span><h2 id="manuscript-title">{e(config["title"])}</h2></div>{link("전체 글 보기","/insights/","manuscript-all")}</div><p class="manuscript-description">{e(config["description"])}</p>{empty}<div class="manuscript-grid">'+''.join(cards)+'</div></div></section>'

MENUS = [
 ('교육철학','/about/', [('우리가 다른 이유','/about/'),('교육 시스템','/about/#system'),('직무 중심 교육','/about/#career')]),
 ('교육과정','/courses/',[(c['name'],f'/courses/{c["slug"]}/') for c in COURSES]+[('학습 로드맵','/#curriculum-roadmap')]),
 ('IT 인사이트','/insights/',[(v,f'/insights/{k}/') for k,v in CATEGORIES.items()]),
 ('교육 스토리','/stories/', [('수업 현장','/stories/#classroom'),('프로젝트 예시','/stories/#projects'),('수강생 이야기','/stories/#students')]),
 ('학원안내','/academy/', [('교육기관 소개','/academy/'),('교육시설 안내','/academy/#facilities'),('공지사항','/notices/'),('오시는 길','/location/')])
]
def header():
    menus=''.join(f'<details class="nav-dropdown"><summary>{name}</summary><div class="dropdown-panel">{link(name+" 전체 보기",url,"dropdown-all")}{"".join(link(n,h,"dropdown-item") for n,h in items)}</div></details>' for name,url,items in MENUS)
    return f'''<a class="skip-link" href="#main">본문 바로가기</a><header class="site-header platform-header"><div class="header-inner"><div class="brand-group">{link('<span class="brand-mark" aria-hidden="true">S.</span><span class="brand-word">STACKON.</span><span class="sr-only">스택온</span>','/','brand')}{link('이동','/academy.html','move-link')}</div><nav id="platform-nav" class="platform-nav" aria-label="주요 메뉴">{menus}<button class="nav-login" data-open="login-dialog" type="button">로그인</button></nav><div class="header-actions"><a class="header-consult-phone" href="tel:023138040"><small>상담 전화</small><strong>02-313-8040</strong></a>{link('문의 남기기','/consultation/','reserve-button')}<button class="menu-toggle" aria-controls="platform-nav" aria-expanded="false" aria-label="전체 메뉴 열기" type="button"><span></span><span></span></button></div></div></header>'''

def footer():
    return f'''<footer class="site-footer"><div class="footer-inner"><div class="footer-heading"><div><b>STACKON. <small>스택온</small></b><p>기술을 쌓다. 가능성을 넓히다.</p></div><a href="tel:023138040">교육 상담 <strong>02-313-8040</strong></a></div><div class="footer-site-links">{link('교육철학','/about/')}{link('교육과정','/courses/')}{link('IT 인사이트','/insights/')}{link('교육 스토리','/stories/')}{link('오시는 길','/location/')}{link('기존 홈페이지','/academy.html')}</div><div class="footer-bottom"><span>© 2026 STACKON..</span><div>{link('이용자 정보 안내','/privacy/')}</div></div></div></footer><nav class="mobile-booking" aria-label="빠른 교육 상담">{link('전화 문의','tel:023138040','mobile-booking-call')}{link('문의 남기기','/consultation/','mobile-booking-reserve')}</nav><dialog id="login-dialog" class="site-dialog login-dialog" aria-labelledby="login-title"><button class="dialog-close" type="button" data-close aria-label="로그인 닫기">×</button><span class="dialog-kicker">STACKON.</span><h2 id="login-title">로그인</h2><p>로그인 없이 모든 교육 안내를<br>둘러보고 상담하실 수 있습니다.<br>별도의 회원 로그인은 운영하지 않습니다.</p>{link('문의 남기기','/consultation/','primary-button dialog-primary')}<button class="dialog-text-link" type="button" data-close>홈페이지 둘러보기</button></dialog>'''

def page(path,title,desc,body,crumbs=None,extra_schema=None):
    url=DOMAIN+path
    analytics_ui=(ROOT/'site-source/analytics-ui.html').read_text(encoding='utf-8')
    article=next((item for item in ARTICLES if art_url(item)==path),None)
    empty_category=path in [f'/insights/{k}/' for k in CATEGORIES] and not any(path==f'/insights/{a["category"]}/' for a in ARTICLES)
    noindex=excluded_route(path,SEO) or empty_category or (article and article.get('indexable') is False)
    guide_assets='<link rel="stylesheet" href="/css/data-guide.css?v=20261215-9"><script defer src="/js/data-guide.js?v=20261215-9"></script>' if article and article.get('format')=='data-guide' else ''
    og_image=f'<meta property="og:image" content="{DOMAIN+article["thumbnail"]}">' if article and article.get('thumbnail') else ''
    asset_version='20261215-8' if path in ['/consultation/','/privacy/'] else VERSION
    consent_assets='<link rel="stylesheet" href="/css/consultation-consent.css?v=20261214-10">' if path in ['/consultation/','/privacy/'] else ''
    draft_script='<script defer src="/js/consultation-form.js?v=20261215-8"></script>' if path=='/consultation/' else ''
    intake_script=('<meta name="stackon-intake-endpoint" content="'+e(INTAKE_ENDPOINT,quote=True)+'"><script defer src="/js/consultation-submit.js?v=20261215-8"></script>') if path=='/consultation/' else ''
    org={'@type':'Organization','@id':DOMAIN+'/#academy','name':'STACKON. 스택온','url':DOMAIN+'/','telephone':'+82-2-313-8040'}
    graph=[org,{'@type':'WebSite','@id':DOMAIN+'/#website','url':DOMAIN+'/','name':'STACKON. 스택온','inLanguage':'ko-KR'}]
    breadcrumb=''
    if crumbs:
        entries=[('홈','/')]+crumbs
        graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':DOMAIN+h} for i,(n,h) in enumerate(entries)]})
        breadcrumb='<nav class="breadcrumbs content-wrap" aria-label="현재 위치">'+'<span aria-hidden="true">/</span>'.join(link(e(n),h) for n,h in entries)+'</nav>'
    if extra_schema: graph+=extra_schema
    schema=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('</','<\\/')
    html=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#ffffff"><title>{e(title)} | STACKON. 스택온</title><meta name="description" content="{e(desc,quote=True)}"><link rel="canonical" href="{url}"><link rel="icon" type="image/svg+xml" href="/assets/stackon-mark.svg"><meta property="og:type" content="{'article' if extra_schema else 'website'}"><meta property="og:title" content="{e(title,quote=True)}"><meta property="og:description" content="{e(desc,quote=True)}"><meta property="og:url" content="{url}"><meta property="og:locale" content="ko_KR"><link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-dynamic-subset.min.css"><link rel="stylesheet" href="/css/home.css?v={asset_version}"><link rel="stylesheet" href="/css/platform.css?v={asset_version}"><link rel="stylesheet" href="/css/hero-frame.css?v={asset_version}"><link rel="stylesheet" href="/css/editorial-shelf.css?v=20261215-9"><link rel="alternate" type="application/rss+xml" title="스택온 IT 인사이트" href="/rss.xml"><script type="application/ld+json">{schema}</script><script defer src="/js/home.js?v={asset_version}"></script>{guide_assets}{og_image}{consent_assets}{intake_script}{draft_script}<link rel="stylesheet" href="/css/readability.css?v=20261215-10"><script defer src="/js/platform.js?v={asset_version}"></script><link rel="stylesheet" href="/css/analytics.css?v=20261215-2"><script defer src="/js/analytics.js?v=20261215-1"></script></head><body class="{'home-page' if path=='/' else 'interior-page'}">{header()}<main id="main">{breadcrumb}{body}</main>{footer()}{analytics_ui}</body></html>'''
    html=html.replace('</head>','<link rel="stylesheet" href="/css/home-interactions.css?v=20261216-1"><script defer src="/js/home-interactions.js?v=20261216-1"></script></head>',1)
    html=html.replace('/css/hero-frame.css?v='+asset_version,'/css/hero-frame.css?v=20261216-1')
    html=html.replace('</head>','<link rel="stylesheet" href="/css/portal-theme.css?v=20261216-5"><script defer src="/js/quick-actions.js?v=20261216-3"></script></head>',1)
    html=html.replace('</body>',(ROOT/'site-source/quick-actions.html').read_text(encoding='utf-8')+'</body>',1)
    if path=='/':
        curriculum_assets='<link rel="stylesheet" href="/css/curriculum.css?v=20261216-3"><script defer src="/js/learning-demos.js?v=20261216-3"></script><script defer src="/js/curriculum.js?v=20261216-3"></script>'
        html=html.replace('<link rel="stylesheet" href="/css/portal-theme.css',curriculum_assets+'<link rel="stylesheet" href="/css/portal-theme.css',1)
    if article:
        media_assets='<link rel="stylesheet" href="/css/article-rich.css?v=20261216-6"><script defer src="/js/learning-demos.js?v=20261216-3"></script><script defer src="/js/article-rich.js?v=20261216-6"></script>'
        html=html.replace('<link rel="stylesheet" href="/css/portal-theme.css',media_assets+'<link rel="stylesheet" href="/css/portal-theme.css',1)
    if noindex:
        html=html.replace('<head>','<head><meta name="robots" content="noindex, follow">',1)
    if INTAKE_ENABLED:
        html=html.replace('홈페이지 양식에서 문의를 남길 수 있습니다. 접수 완료 안내를 확인해주세요.','홈페이지 상담 양식으로 접수할 수 있습니다. 접수 완료 안내를 확인하고, 방문 일정은 담당자와 별도로 확정해주세요.')
    html=html.replace('스택온','스택온').replace('스택온','스택온').replace('KOREA AI ACADEMY','STACKON.')
    target=ROOT/('index.html' if path=='/' else path.strip('/')+'/index.html')
    target.parent.mkdir(parents=True,exist_ok=True); target.write_text(html,encoding='utf-8'); PAGES[path]=(title,desc)

def pagehero(kicker,title,desc):
    return f'<section class="page-hero"><div class="content-wrap">{label(kicker)}<h1>{title}</h1><p>{desc}</p></div></section>'

def philosophy_blocks():
    items=[('UPDATE','기술은 변화합니다.<br>교육도 변화해야 합니다.','달라지는 IT 기술과 개발 환경을 살펴보며, 기초와 활용을 함께 연결하는 교육을 지향합니다.','변화하는 기술 반영'),('ASK','질문에서 이해로,<br>이해에서 다음 단계로.','오류의 원인을 정리하고 질문하며, 답을 그대로 따르기보다 해결 과정을 이해하는 학습을 지향합니다.','질문과 피드백'),('CONNECT','흩어진 기술을<br>하나의 실력으로 연결합니다.','언어, 데이터베이스, 웹과 클라우드를 목표에 맞춰 연결하며 학습의 흐름을 만들어갑니다.','연결된 학습'),('CAREER','강의의 마지막이 아닌,<br>커리어의 시작을 준비합니다.','희망 직무의 역할과 필요한 역량을 살펴보며 다음 학습 방향을 구체화합니다.','직무 중심 학습'),('BUILD','배움이 끝난 자리에는<br>내가 만든 결과물이.','기술을 이해하는 것에서 멈추지 않고 작은 기능부터 직접 구현하고 검증하는 경험을 쌓아갑니다.','프로젝트와 결과물')]
    return '<div class="principles">'+''.join(f'<article class="principle reveal"><span>{en}</span><div><h3>{title}</h3><p>{desc}</p></div><b>{tag}</b></article>' for en,title,desc,tag in items)+'</div>'

hero=(ROOT/'site-source/hero.html').read_text(encoding='utf-8')
problems=[('변화하는 기술','지금 배우는 기술을 어디에 활용할 수 있을지 고민되나요?'),('해결되지 않는 질문','오류 앞에서 학습이 자꾸 멈추나요?'),('흩어진 학습 과정','다음에 무엇을 배워야 할지 막막한가요?'),('불명확한 진로','배운 기술을 어떤 직무와 연결할지 궁금한가요?')]
problem_cards=''.join(f'<article class="problem-card" role="group" aria-roledescription="슬라이드" aria-label="{i+1} / {len(problems)}"><div class="problem-card-top"><span class="problem-card-order">0{i+1} / 0{len(problems)}</span><span class="problem-mark" aria-hidden="true">{s}</span></div><h3>{t}</h3><p>{d}</p></article>' for i,(s,(t,d)) in enumerate(zip(['↻','?','⌘','◎'],problems)))
problem_carousel='<div class="learning-carousel" role="region" aria-roledescription="캐러셀" aria-label="학습 고민 안내"><div class="learning-carousel-viewport" id="learning-concerns"><div class="learning-carousel-track">'+problem_cards+'</div></div><div class="learning-carousel-controls" hidden><div class="learning-carousel-dots" aria-label="슬라이드 페이지 선택"></div><div class="learning-carousel-navigation"><button type="button" data-carousel-prev aria-label="이전 고민 보기" aria-controls="learning-concerns">‹</button><p>학습 고민 <b data-carousel-current>1</b><span aria-hidden="true"> / </span><span data-carousel-total>2</span></p><button type="button" data-carousel-next aria-label="다음 고민 보기" aria-controls="learning-concerns">›</button></div><button class="learning-carousel-toggle" type="button" data-carousel-toggle aria-label="자동 넘김 일시정지" aria-pressed="false"><span aria-hidden="true">Ⅱ</span></button></div><p class="carousel-announcement" aria-live="polite" aria-atomic="true"></p></div>'
home=hero+manuscript_shelf()+f'<section class="section-block problem-section"><div class="content-wrap">{intro("LEARNING, RECONNECTED","열심히 공부했는데,<br>왜 다음 단계가 막막할까요?",center=True)}{problem_carousel}</div></section>'
home+=f'<section class="section-block soft-blue"><div class="content-wrap">{intro("OUR PHILOSOPHY","그래서 우리는,<br>교육의 방식부터 다르게 설계합니다.","강의의 개수보다 학습의 연결을 중요하게 생각합니다.")}{philosophy_blocks()}{link("교육철학 자세히 보기","/about/","secondary-button")}</div></section>'
career_section,practice_section,roadmap_section=build_curriculum_sections(ROOT)
home+=career_section+practice_section+roadmap_section
home+=cta('개인의 목표는 다르기에,<br>교육의 시작점도 달라야 합니다.')
home+=f'<section class="section-block"><div class="content-wrap">{intro("LEARNING IN ACTION","우리가 교육하는 방식,<br>그리고 만들어가는 변화.") }<div class="story-home-grid"><a class="classroom-card reveal" href="/stories/#classroom"><img src="{PHOTO}" width="900" height="600" loading="lazy" alt="네이버 플레이스에 등록된 코리아AI아카데미 강의실"><div><span>CLASSROOM</span><h3>배움이 시작되는 공간</h3><p>코리아AI아카데미의 실습 공간을 살펴보세요.</p></div></a><a class="project-story-card reveal" href="/stories/#projects">{visual("web")}<div><span>PROJECT EXPERIENCE</span><h3>배운 기술이 결과물이 되는 과정</h3><p>웹서비스, 데이터 분석, 인프라 실습 예시.</p></div></a></div></div></section>'
home+=f'<section class="section-block soft-gray"><div class="content-wrap"><div class="section-title-row">{intro("IT INSIGHT","변화하는 기술을 이해하고,<br>앞으로의 커리어를 준비합니다.")}{link("전체 글 보기","/insights/","secondary-button")}</div>{article_cards(ARTICLES[:3])}</div></section>'
home+=visit_section(PHOTO)
page('/','기술을 쌓다. 가능성을 넓히다.','스택온. 최신 기술, 질문과 피드백, 연결된 학습과 프로젝트로 IT 학습의 다음 단계를 설계합니다.',home)

about=pagehero('WHY WE TEACH','질문에서 이해로,<br>이해에서 실력으로.','기술을 배우는 시간을 넘어, 배운 내용을 설명하고 직접 활용하는 경험을 중요하게 생각합니다.')
about+=f'<section class="section-block"><div class="content-wrap">{philosophy_blocks()}</div></section>'
about+=f'<section class="section-block soft-blue" id="system"><div class="content-wrap">{intro("LEARNING SYSTEM","학습하는 방식은<br>목표에 따라 달라질 수 있습니다.","각 학습 방식에는 장점이 있습니다. 아래는 타 서비스의 기능을 단정하는 비교가 아닌, 학습을 설계할 때 살펴볼 관점입니다.") }<div class="comparison-table"><table><thead><tr><th scope="col">살펴볼 기준</th><th scope="col">개별 강의로 학습할 때의 점검</th><th scope="col">우리가 지향하는 방향</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a,b,c in [('기술 환경','제작 시점과 현재 환경 확인','변화하는 환경과 기초 연결'),('질문과 오류','질문 경로와 도움받는 방식 확인','원인 이해와 질의응답'),('학습 순서','다음 단계 직접 선택','목표에 맞는 단계별 학습'),('학습 목표','수강 진도와 완강','직무 역량과 결과물'),('연결 경험','기술별 개념 익히기','기술을 연결한 프로젝트')])+'</tbody></table></div><p class="subtle-note">과정별 질의응답 운영 방식, 활용 도구와 학습 지원 범위는 상담 시 확인해주세요.</p></div></section>'
about+=f'<section class="section-block" id="career"><div class="content-wrap">{intro("CAREER DIRECTION","취업 방향을 이해하고,<br>지금 필요한 학습을 선택합니다.")}<div class="process-grid">'+''.join(f'<article><span>{n}</span><h3>{t}</h3><p>{d}</p></article>' for n,t,d in [('START','현재 수준','처음 배우는 내용과 이미 해본 경험을 구분합니다.'),('DIRECTION','희망 직무','관심 직무가 어떤 문제를 해결하는지 살펴봅니다.'),('CONNECT','학습 연결','현재 수준과 목표 사이에 필요한 기술을 연결합니다.'),('CREATE','결과물 정리','배운 내용을 적용하고 설명할 수 있는 경험을 만듭니다.')])+'</div></div></section>'+cta()
page('/about/','교육철학','변화하는 기술, 질문과 피드백, 연결된 학습, 직무 중심 교육과 프로젝트. 스택온이 지향하는 교육 방향입니다.',about,[('교육철학','/about/')])

page('/courses/','IT 교육과정','파이썬·바이브코딩, 웹·풀스택, 데이터 분석·AI, 클라우드·정보보안, IT 자격증 분야의 학습 방향을 살펴보세요.',pagehero('CHOOSE YOUR NEXT STEP','당신이 선택할 수 있는<br>IT 커리어','배우고 싶은 분야를 먼저 만나보세요. 세부 수강 계획은 현재 수준과 목표에 맞춰 상담으로 안내합니다.')+f'<section class="section-block"><div class="content-wrap">{course_cards()}<p class="subtle-note">세부 편성·개설 여부·교습비 등 확정 정보는 과정별 공식 안내를 확인해주세요. {link("교습비 등 안내","/academy/fees/")}</p></div></section>'+cta(),[('교육과정','/courses/')])
for c in COURSES:
    body=f'<section class="course-hero"><div class="content-wrap course-hero-grid"><div>{label(c["en"])}<h1>{c["name"]}</h1><h2>{c["title"]}</h2><p>{c["desc"]}</p>{link("교육과정 상담받기","/consultation/?course="+c["slug"],"primary-button")}</div>{visual(c["visual"])}</div></section>'
    body+=f'<section class="section-block"><div class="content-wrap">{intro("IS THIS FOR YOU?","이런 고민을 하고 계신가요?")}<div class="audience-grid">'+''.join(f'<article><span aria-hidden="true">✓</span><h3>{a}</h3></article>' for a in c['audience'])+'</div></div></section>'
    body+=f'<section class="section-block soft-blue"><div class="content-wrap">{intro("CONNECTED LEARNING","배움은 이렇게 연결됩니다.","아래는 학습 방향을 이해하기 위한 개요입니다. 일차별 내용과 개인별 수강 계획은 상담 시 안내합니다.")}<ol class="course-steps">'+''.join(f'<li><span>{i+1:02d}</span><h3>{s}</h3></li>' for i,s in enumerate(c['steps']))+'</ol><div class="tech-tags">'+''.join(f'<span>{t}</span>' for t in c['tags'])+f'</div><p class="subtle-note">{c["note"]}</p></div></section>'
    body+=f'<section class="section-block"><div class="content-wrap outcome-split"><div>{intro("LEARNING OUTCOME","배운 기술로 남기는 경험")}<h3>{c["output"]}</h3><p>{c["jobs"]}</p><p class="subtle-note">대표 실습 유형을 소개하는 예시입니다. 실습 내용은 과정과 학습 환경에 따라 달라집니다.</p></div><div class="question-panel"><h3>지금 나에게 필요한 교육은?</h3><p>학습 경험과 관심 분야를 알려주세요.<br>세부 과정과 수강 조건을 함께 확인합니다.</p>{link("문의 남기기","/consultation/?course="+c["slug"],"primary-button")}{link("교습비 등 안내","/academy/fees/","dialog-text-link")}</div></div></section>'
    related=[a for a in ARTICLES if a['course']==c['slug']]
    if related: body+=f'<section class="section-block soft-gray"><div class="content-wrap">{intro("READ & CONNECT","학습 전에 읽어보세요.")}{article_cards(related)}</div></section>'
    page(f'/courses/{c["slug"]}/',c['name']+' 교육 방향',c['desc'],body,[('교육과정','/courses/'),(c['name'],f'/courses/{c["slug"]}/')])

def insights_body(category=None):
    items=[a for a in ARTICLES if not category or a['category']==category]
    name=CATEGORIES.get(category,'IT INSIGHT')
    chips=link('전체','/insights/','filter-chip '+('selected' if not category else ''))+''.join(link(v,'/insights/'+k+'/','filter-chip '+('selected' if k==category else '')) for k,v in CATEGORIES.items())
    body=pagehero('TECHNOLOGY · EDUCATION · CAREER',name if category else '변화하는 기술과<br>IT 커리어에 대한 이야기','검색으로 시작한 궁금증을, 다음 학습의 방향으로 연결합니다.')
    body+=f'<section class="section-block"><div class="content-wrap"><nav class="category-nav" aria-label="인사이트 분야">{chips}</nav><label class="insight-search"><span>글 검색</span><input type="search" id="insight-search" placeholder="궁금한 키워드를 입력하세요" autocomplete="off"></label><p class="search-status" role="status" id="search-status">{len(items)}개의 글</p>'
    if items: body+=article_cards(items)+'<p class="empty-search" hidden>검색 결과가 없습니다. 다른 키워드로 찾아보세요.</p>'
    else: body+='<div class="empty-editorial"><span>COMING NEXT</span><h2>다음 이야기를 준비하고 있습니다.</h2><p>이 분야의 글은 원고가 준비되면 차례로 공개합니다.<br>먼저 발행한 다른 분야의 교육 인사이트를 만나보세요.</p>'+link('전체 인사이트 보기','/insights/','secondary-button')+'</div>'
    return body+'</div></section>'+cta()
page('/insights/','IT 인사이트','코딩 학습, AI·바이브코딩, 웹 개발, 데이터 분석과 IT 커리어에 대한 교육 칼럼을 읽어보세요.',insights_body(),[('IT 인사이트','/insights/')])
for k,n in CATEGORIES.items(): page('/insights/'+k+'/',n+' 인사이트',n+' 분야의 학습 방향과 기술 이해를 위한 교육 인사이트입니다.',insights_body(k),[('IT 인사이트','/insights/'),(n,'/insights/'+k+'/')])
for a in ARTICLES:
    url=art_url(a); c=COURSE_MAP[a['course']]; guide=a.get('format')=='data-guide'
    modified=ARTICLE_DATES[url]
    variant=' editorial-rich'+(' editorial-data-guide' if guide else '')
    body=f'<div class="article-reading-progress" role="progressbar" aria-label="글 읽기 진행" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i></div><article class="editorial{variant}"><header class="article-header content-wrap">{label(CATEGORIES[a["category"]])}<h1>{e(a["title"])}</h1><p>{e(a["description"])}</p><div class="article-meta">교육 인사이트 · 스택온<br>작성 {a["date"]} · 최종 수정 {modified[:10]}</div></header>'+article_cover(a)+'<div class="article-reading">'
    if guide:
        body+=(ROOT/'site-source'/a['template']).read_text(encoding='utf-8')
    else:
        body+=article_toc(a)+f'<aside class="quick-answer"><h2>먼저, 핵심만 살펴보면</h2><p>{e(a["answer"])}</p></aside>'
        for i,(t,p) in enumerate(a['sections']):
            body+=f'<section id="part-{i+1}"><h2>{e(t)}</h2><p>{e(p)}</p></section>'
            if i==1 and a['visual'] in ['web','data','cloud']:
                body+=live_example(a['visual'])
    body+='<section class="article-faq"><h2>함께 궁금해하는 질문</h2>'+''.join(f'<details><summary>{e(q)}</summary><p>{e(ans)}</p></details>' for q,ans in a['faq'])+'</section>'
    if a['sources']: body+='<aside class="article-sources"><h2>더 확인할 수 있는 공식 자료</h2><ul>'+''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(t)}</a></li>' for t,u in a['sources'])+'</ul><p>공식 문서는 기술 개념을 확인하는 참고 자료입니다. 학습 방향에 대한 설명은 교육 관점의 제안입니다.</p></aside>'
    if not guide:
        body+=f'<aside class="related-course">{label("RELATED LEARNING")}<h2>{c["name"]}</h2><p>{c["desc"]}</p>{link("교육 방향 알아보기","/courses/"+c["slug"]+"/","secondary-button")}</aside>'
    body+='</div></article>'
    if not guide: body+=cta('혼자 공부하며<br>학습 방향을 고민하고 계신가요?')
    body+=f'<section class="section-block"><div class="content-wrap">{intro("KEEP READING","함께 읽으면 좋은 글")}{article_cards([x for x in ARTICLES if x!=a][:3])}</div></section>'
    schema=[{'@type':'Article','headline':a['title'],'description':a['description'],'datePublished':a['date']+'T09:00:00+09:00','dateModified':modified if 'T' in modified else modified+'T09:00:00+09:00','inLanguage':'ko-KR','mainEntityOfPage':DOMAIN+url,'author':{'@type':'Organization','name':'STACKON. 스택온'},'publisher':{'@id':DOMAIN+'/#academy'},'articleSection':CATEGORIES[a['category']]}]
    if a.get('thumbnail'): schema[0]['image']=DOMAIN+a['thumbnail']
    page(url,a['title'],a['description'],body,[('IT 인사이트','/insights/'),(CATEGORIES[a['category']],'/insights/'+a['category']+'/'),(a['title'],url)],schema)

projects=[('fullstack-project','웹서비스 구현 예시','web','fullstack-development','글을 작성·수정·삭제하는 게시판','Java · Spring Boot · React · MySQL'),('data-project','데이터 분석 예시','data','data-analysis','필터와 차트로 살펴보는 데이터','Python · SQL · Pandas'),('cloud-project','인프라 실습 예시','cloud','cloud-security','배포와 운영 로그를 확인하는 흐름','Network · Linux · Docker')]
stories=pagehero('LEARNING IN ACTION','우리가 교육하는 방식,<br>그리고 만들어가는 변화.','실제 교육 공간과 교육 내용을 이해하는 실습 예시를 만나보세요.')
stories+=f'<section class="section-block" id="classroom"><div class="content-wrap classroom-split"><div>{intro("OUR CLASSROOM","배움이 시작되는 공간")}<p>코리아AI아카데미의 교육 공간입니다. 각자의 목표에 맞는 교육 공간에서 관심 있는 IT 분야의 학습을 시작해보세요.</p>{link("교육시설과 오시는 길","/location/","secondary-button")}</div><figure><img src="{PHOTO}" width="900" height="600" loading="lazy" alt="네이버 플레이스에 등록된 교육 공간 강의실 전경"><figcaption>교육 공간 강의실 · <a href="https://m.place.naver.com/place/913835942/home" target="_blank" rel="noopener noreferrer">네이버 플레이스 등록 사진</a>. 촬영 시점에 따라 현재 모습과 다를 수 있습니다.</figcaption></figure></div></section>'
stories+=f'<section class="section-block soft-blue" id="projects"><div class="content-wrap">{intro("PROJECT EXPERIENCE","배운 기술을 적용하면<br>어떤 결과물이 나올까요?","아래는 기술과 실습 유형을 보여주는 교육용 샘플입니다. 실제 수강생의 포트폴리오나 성과를 나타내지 않습니다.")}<div class="article-grid">'+''.join(f'<article class="article-card">{link(visual(v,True),"/stories/"+slug+"/","article-image")}<div class="article-card-body"><span>교육용 샘플</span><h3>{link(t,"/stories/"+slug+"/")}</h3><p>{d}</p></div></article>' for slug,t,v,c,d,tags in projects)+'</div></div></section>'
stories+='<section class="section-block" id="students"><div class="content-wrap"><div class="empty-editorial"><span>STUDENT STORIES</span><h2>수강생의 이야기는 실제 기록으로.</h2><p>공개 동의를 받은 원고와 사진이 준비되면 소개하겠습니다.<br>확인되지 않은 후기나 취업 실적을 게시하지 않습니다.</p></div></div></section>'+cta()
page('/stories/','교육 스토리','코리아AI아카데미의 강의실과 웹 개발·데이터 분석·인프라 교육용 프로젝트 예시를 확인하세요.',stories,[('교육 스토리','/stories/')])
for slug,t,v,c,d,tags in projects:
    body=pagehero('PROJECT EXPERIENCE · EDUCATIONAL DEMO',t,d)+f'<section class="section-block"><div class="content-wrap"><div class="demo-disclosure"><b>교육용 샘플 프로젝트</b><p>기술 활용 흐름을 설명하기 위한 시연입니다. 실제 수강생 작품·실제 서비스·실적 데이터가 아닙니다.</p></div><div class="project-demo"><iframe title="{t} 자동 시연" src="/demos/project.html?type={v}&amp;v=20261122live" loading="lazy"></iframe></div><div class="demo-info-grid"><article><h2>살펴볼 기능</h2><p>{d}</p></article><article><h2>연결되는 기술</h2><p>{tags}</p></article><article><h2>생각해볼 질문</h2><p>입력한 값이 어디에서 처리되고, 결과가 어떤 흐름으로 화면에 나타날까요?</p></article></div>{link("관련 교육 방향 보기","/courses/"+c+"/","secondary-button")}</div></section>'+cta()
    page('/stories/'+slug+'/',t,d+'를 살펴보는 교육용 프로젝트 시연입니다.',body,[('교육 스토리','/stories/'),(t,'/stories/'+slug+'/')])

academy=pagehero('STACKON. · LEARNING SPACE','함께 시작하는<br>당신의 다음 단계','스택온. 관심 분야와 출발점을 바탕으로 학습의 방향을 함께 살펴봅니다.')
academy+=f'<section class="section-block"><div class="content-wrap info-split"><div>{intro("ABOUT THE ACADEMY","배움을 실습과 경험으로 연결합니다.")}<p>생성형 AI와 프로그래밍부터 웹 개발, 데이터 분석, 클라우드·정보보안까지. 기술을 이해하고 직접 활용하는 경험을 중심으로 교육 방향을 안내합니다.</p>{link("교육철학 보기","/about/","secondary-button")}</div><dl class="academy-facts"><div><dt>학습 방향</dt><dd>목표와 학습 수준에 맞춘 상담</dd></div><div><dt>관심 분야</dt><dd>프로그래밍 · 웹 개발 · 데이터 · 클라우드</dd></div><div><dt>교육 공간</dt><dd>희망 지역에 맞는 교육 공간과<br>방문 일정을 확인해주세요.</dd></div><div><dt>교육 상담</dt><dd><a href="tel:023138040">02-313-8040</a></dd></div></dl></div></section>'
academy+=f'<section class="section-block soft-blue" id="facilities"><div class="content-wrap classroom-split"><figure><img src="{PHOTO}" width="900" height="600" loading="lazy" alt="코리아AI아카데미 교육시설 강의실"><figcaption>교육 공간 참고 사진 · 실제 시설과 모습은 지점에 따라 다를 수 있습니다.</figcaption></figure><div>{intro("LEARNING SPACE","직접 만나보는 교육 공간")}<p>실제 방문 전 전화 또는 카카오톡으로 일정을 문의해주세요. 현재 시설과 수업 운영은 방문 상담에서 확인하실 수 있습니다.</p>{link("지점별 방문 안내","/location/","primary-button")}</div></div></section>'+cta()
page('/academy/','학원안내','코리아AI아카데미의 교육 공간과 강의실, 방문 안내를 확인하세요.',academy,[('학원안내','/academy/')])

location=pagehero('VISIT & LEARN','배움으로 향하는 길,<br>가까운 교육 공간에서 만나요.','희망하는 지역과 관심 분야를 알려주세요. 지점별 교육 공간과 상담 가능한 일정을 함께 안내합니다.')
location+=f'<section class="section-block"><div class="content-wrap"><div class="process-grid"><article><span>REGION</span><h3>희망 지역</h3><p>방문하기 편한 지역과 이동 가능한 범위를 알려주세요.</p></article><article><span>INTEREST</span><h3>관심 교육 분야</h3><p>배우고 싶은 기술과 현재 학습 경험을 함께 살펴봅니다.</p></article><article><span>LOCATION</span><h3>교육 공간 확인</h3><p>지점별 위치와 운영 과정을 문의 후 확인해주세요.</p></article><article><span>VISIT</span><h3>방문 일정</h3><p>가능한 날짜와 장소는 담당자 확인 후 확정됩니다.</p></article></div></div></section>'+cta('가까운 곳에서 시작하는<br>나에게 맞는 배움','희망 지역을 포함해 문의해주시면 지점별 교육 공간과 상담 일정을 안내해드립니다.')
page('/location/','지점별 방문 안내','희망 지역과 관심 분야를 바탕으로 교육 공간과 방문 일정을 문의하세요.',location,[('학원안내','/academy/'),('지점별 방문 안내','/location/')])

consult=pagehero('LET’S FIND YOUR DIRECTION','당신의 IT 커리어,<br>어디서부터 시작해야 할까요?','현재 학습 수준과 희망하는 분야를 바탕으로 학습 방향을 함께 살펴봅니다.')
consult+=f'''<section class="section-block"><div class="content-wrap consultation-grid"><aside class="consult-explainer">{label('VISIT & CONSULT')}<h2>부담 없이,<br>지금의 고민부터.</h2><ol><li><b>관심 분야 정리</b><p>배우고 싶은 기술과 현재 경험을 알려주세요.</p></li><li><b>상담 내용 전달</b><p>아래 양식으로 문의를 남겨주세요.</p></li><li><b>방문 일정 확인</b><p>담당자와 가능한 일정을 확인한 뒤 확정합니다.</p></li></ol><div class="consult-direct"><span>바로 문의하고 싶다면</span><a href="tel:023138040">02-313-8040</a>{link('카카오톡 상담',KAKAO)}</div></aside><div class="consult-form-card"><h2>문의 남기기</h2><p>이름과 연락처를 입력하고 관심 분야·교육 목적을 선택해주세요.<br>문의 남기기를 누르면 담당자에게 내용이 전달됩니다.</p><form id="consult-form" onsubmit="return false"><div hidden aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off" maxlength="200"></label></div><noscript><p>상담 메시지를 작성하려면 JavaScript를 켜주세요. 전화로도 문의할 수 있습니다.</p></noscript><div class="form-row"><label for="consult-name">이름 <span>필수</span></label><input id="consult-name" name="name" autocomplete="name" maxlength="40" required placeholder="성함을 입력해주세요"></div><div class="form-row"><label for="consult-phone">연락처 <span>필수</span></label><input id="consult-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" pattern="[0-9+() -]{{9,20}}" maxlength="20" required placeholder="010-0000-0000"></div><div class="form-row"><label for="consult-course">관심 교육 분야</label><select id="consult-course" name="course">{''.join(f'<option value="{c["slug"]}">{c["name"]}</option>' for c in COURSES)}<option value="undecided">아직 정하지 못했습니다</option></select></div><div class="form-row"><label for="consult-goal">교육 목적</label><select id="consult-goal" name="goal"><option>IT 분야 취업</option><option>직무 전환</option><option>실무 역량 강화</option><option>자격증 취득</option><option>프로그래밍 입문</option><option>취미·일상 활용</option></select></div>{(ROOT/'site-source/consultation-connected-consent.html').read_text(encoding='utf-8')}<button class="primary-button" type="submit">문의 남기기</button><p class="booking-status" role="status" id="booking-status"></p></form></div></div></section>'''
consult+='<section class="section-block soft-gray"><div class="content-wrap faq-wrap">'+intro('BEFORE YOU VISIT','상담 전에 궁금한 점')+''.join(f'<details class="faq-item"><summary>{q}</summary><p>{ans}</p></details>' for q,ans in [('아직 배우고 싶은 분야를 정하지 못했어요.','관심 있는 업무나 만들어보고 싶은 것부터 이야기해주세요. 현재 경험을 바탕으로 탐색할 분야를 함께 살펴봅니다.'),('온라인에서 작성하면 예약이 완료되나요?','문의 남기기를 누른 뒤 접수 완료 안내를 확인해주세요. 방문 일정은 담당자의 확인 후 별도로 확정됩니다.'),('수강료와 개강일은 어디에서 확인하나요?','교육과정별 편성과 개설 여부를 함께 확인해야 합니다. 확정된 수강 조건은 지점별 공식 안내를 확인하거나 전화로 문의해주세요.')])+'</div></section>'
page('/consultation/','방문 상담 문의','관심 분야와 학습 목표를 정리해 스택온에 문의하세요. 전화·카카오톡 상담 후 방문 일정을 확인합니다.',consult,[('방문 상담','/consultation/')])

notices=pagehero('NOTICE','학원 소식을<br>확인하세요.','운영과 방문 상담에 관한 안내입니다.')+f'<section class="section-block"><div class="content-wrap"><a class="notice-row" href="/notices/visit-guide/"><span>안내</span><h2>방문 상담 및 문의 안내</h2><time datetime="2026-12-14">2026.12.14</time></a></div></section>'
page('/notices/','공지사항','스택온의 방문 상담과 홈페이지 안내를 확인하세요.',notices,[('학원안내','/academy/'),('공지사항','/notices/')])
page('/notices/visit-guide/','방문 상담 및 문의 안내','방문 전 상담 가능한 일정과 교육 분야를 전화 또는 카카오톡으로 확인해주세요.',pagehero('NOTICE','방문 상담 및 문의 안내','2026.12.14')+'<article class="article-reading"><h2>방문 전 일정을 먼저 확인해주세요.</h2><p>희망하는 교육 분야와 현재 경험을 알려주시면 상담 내용을 정리하는 데 도움이 됩니다. 방문 장소와 가능한 일정은 담당자의 답변을 통해 확인해주세요.</p><h2>전화·카카오톡으로 문의할 수 있습니다.</h2><p>교육 상담 전화는 02-313-8040입니다. 홈페이지 양식에서 문의를 남길 수 있습니다. 접수 완료 안내를 확인해주세요.</p>'+link('문의 남기기','/consultation/','primary-button')+'</article>',[('공지사항','/notices/'),('방문 상담 안내','/notices/visit-guide/')])
page('/academy/fees/','교습비 등 안내','스택온 교육과정별 교습비, 교습시간, 개설 여부와 수강 조건 확인 안내입니다.',pagehero('COURSE INFORMATION','교습비 및 수강 조건 안내','과정별 정확한 수강 조건을 확인해주세요.')+'<section class="section-block"><div class="content-wrap narrow"><div class="information-note"><h2>과정별 확정 자료를 준비 중입니다.</h2><p>현재 홈페이지에는 임의의 교습비·교습시간·정원을 기재하지 않았습니다. 게시할 공식 자료가 확인되면 이 페이지에 과정별로 안내합니다.</p><p>지금 수강 조건을 확인하려면 교육 공간에 문의해주세요.</p>'+link('02-313-8040 전화 문의','tel:023138040','primary-button')+'</div></div></section>',[('학원안내','/academy/'),('교습비 등 안내','/academy/fees/')])

page('/privacy/','개인정보 수집·이용 안내','스택온 교육 상담 정보의 보관과 이용, 선택 광고 유입 분석 동의에 대한 안내입니다.',pagehero('INFORMATION','개인정보 수집·이용 안내','상담 내용의 보관과 전달 방법을 확인해주세요.')+(ROOT/'site-source/consultation-connected-privacy.html').read_text(encoding='utf-8'),[('개인정보 안내','/privacy/')])

indexable_urls=write_sitemap(ROOT,PAGES,DOMAIN,ARTICLE_DATES)
disallowed=list(dict.fromkeys(SEO['excluded_prefixes']+SEO['source_directories']))
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\n'+''.join('Disallow: '+path+'\n' for path in disallowed)+'Sitemap: '+DOMAIN+'/sitemap.xml\n',encoding='utf-8')
def rss_date(value):
    return format_datetime(datetime.fromisoformat(value).replace(hour=9,tzinfo=timezone(timedelta(hours=9))).astimezone(timezone.utc),usegmt=True)
rss=''.join(f'<item><title>{xe(a["title"])}</title><link>{DOMAIN+art_url(a)}</link><guid isPermaLink="true">{DOMAIN+art_url(a)}</guid><description>{xe(a["description"])}</description><pubDate>{rss_date(a["date"])}</pubDate></item>' for a in ARTICLES)
(ROOT/'rss.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>스택온 IT 인사이트</title><link>'+DOMAIN+'/insights/</link><description>IT 기술과 학습 방향을 연결하는 교육 인사이트</description><language>ko-KR</language>'+rss+'</channel></rss>',encoding='utf-8')
(ROOT/'build-manifest.json').write_text(json.dumps({'date':DATE,'pages':list(PAGES),'indexable_pages':[url[len(DOMAIN):] for url in indexable_urls]},ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Built {len(PAGES)} pages, {len(ARTICLES)} articles, sitemap and RSS.')
