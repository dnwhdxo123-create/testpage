"""Build public HTML, article/category pages, sitemap and RSS from versioned sources."""
from pathlib import Path
from html import escape as e
from urllib.parse import quote
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta
import json, re, shutil
from xml.sax.saxutils import escape as xe

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://koreaai-sinchon.com'
DATE = '2026-12-14'
VERSION = '20261214-5'
KAKAO = 'https://open.kakao.com/o/sD28nP0h'
PHOTO = 'https://ldb-phinf.pstatic.net/20190907_116/1567836397905e9Fhg_JPEG/1mLR3jFTRXXKLYyqhCiCJyOl.jpg'
ARTICLES = json.loads((ROOT/'content/articles.json').read_text(encoding='utf-8'))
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

def link(text, href, cls='text-link'):
    return f'<a class="{cls}" href="{e(href,quote=True)}">{text}</a>'
def label(s): return f'<span class="section-kicker">{s}</span>'
def intro(kicker,title,desc='',center=False):
    return f'<div class="block-heading {"center" if center else ""}">{label(kicker)}<h2>{title}</h2>'+ (f'<p>{desc}</p>' if desc else '')+'</div>'
def cta(title='당신의 목표에 맞는 학습 방향을<br>함께 설계합니다.',desc='현재 학습 수준부터 관심 분야까지, 신촌점에서 편하게 이야기 나눠보세요.'):
    return f'<section class="consult-band"><div class="content-wrap"><div>{label("YOUR NEXT STEP")}<h2>{title}</h2><p>{desc}</p></div><div>{link("방문 상담 문의하기","/consultation/","primary-button")}{link("카카오톡 상담",KAKAO,"secondary-button")}</div></div></section>'
def art_url(a): return f'/insights/{a["category"]}/{a["slug"]}/'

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
def article_cards(items):
    return '<div class="article-grid">'+''.join(f'<article class="article-card reveal" data-category="{a["category"]}" data-title="{e(a["title"])}">{link(visual(a["visual"],True),art_url(a),"article-image")}<div class="article-card-body"><span>{CATEGORIES[a["category"]]}</span><h3>{link(e(a["title"]),art_url(a),"article-title")}</h3><p>{e(a["description"])}</p><small>교육 인사이트 · {a["date"]}</small></div></article>' for a in items)+'</div>'

MENUS = [
 ('교육철학','/about/', [('우리가 다른 이유','/about/'),('교육 시스템','/about/#system'),('직무 중심 교육','/about/#career')]),
 ('교육과정','/courses/',[(c['name'],f'/courses/{c["slug"]}/') for c in COURSES]),
 ('IT 인사이트','/insights/',[(v,f'/insights/{k}/') for k,v in CATEGORIES.items()]),
 ('교육 스토리','/stories/', [('수업 현장','/stories/#classroom'),('프로젝트 예시','/stories/#projects'),('수강생 이야기','/stories/#students')]),
 ('학원안내','/academy/', [('교육기관 소개','/academy/'),('교육시설 안내','/academy/#facilities'),('공지사항','/notices/'),('오시는 길','/location/')])
]
def header():
    menus=''.join(f'<details class="nav-dropdown"><summary>{name}</summary><div class="dropdown-panel">{link(name+" 전체 보기",url,"dropdown-all")}{"".join(link(n,h,"dropdown-item") for n,h in items)}</div></details>' for name,url,items in MENUS)
    return f'''<a class="skip-link" href="#main">본문 바로가기</a><header class="site-header platform-header"><div class="header-inner"><div class="brand-group">{link('넥스트<span>빌드</span>','/','brand')}{link('이동','/academy.html','move-link')}</div><nav id="platform-nav" class="platform-nav" aria-label="주요 메뉴">{menus}<button class="nav-login" data-open="login-dialog" type="button">로그인</button></nav><div class="header-actions">{link('방문 상담','/consultation/','reserve-button')}<button class="desktop-login" data-open="login-dialog" type="button">로그인</button><button class="menu-toggle" aria-controls="platform-nav" aria-expanded="false" aria-label="전체 메뉴 열기" type="button"><span></span><span></span></button></div></div></header>'''

def footer():
    return f'''<footer class="site-footer"><div class="footer-inner"><div class="footer-heading"><div><b>넥스트빌드 <small>NEXT BUILD</small></b><p>질문에서 이해로, 이해에서 실력으로.</p></div><a href="tel:023138040">교육 상담 <strong>02-313-8040</strong></a></div><div class="footer-site-links">{link('교육철학','/about/')}{link('교육과정','/courses/')}{link('IT 인사이트','/insights/')}{link('교육 스토리','/stories/')}{link('오시는 길','/location/')}{link('기존 홈페이지','/academy.html')}</div><div class="footer-bottom"><span>© 2026 NEXT BUILD.</span><div>{link('이용자 정보 안내','/privacy/')}{link('RSS','/rss.xml')}</div></div></div></footer><nav class="mobile-booking" aria-label="빠른 교육 상담">{link('전화 문의','tel:023138040','mobile-booking-call')}{link('방문 상담 문의','/consultation/','mobile-booking-reserve')}</nav><dialog id="login-dialog" class="site-dialog login-dialog" aria-labelledby="login-title"><button class="dialog-close" type="button" data-close aria-label="로그인 닫기">×</button><span class="dialog-kicker">NEXT BUILD</span><h2 id="login-title">로그인</h2><p>로그인 없이 모든 교육 안내를<br>둘러보고 상담하실 수 있습니다.<br>별도의 회원 로그인은 운영하지 않습니다.</p>{link('방문 상담 문의하기','/consultation/','primary-button dialog-primary')}<button class="dialog-text-link" type="button" data-close>홈페이지 둘러보기</button></dialog>'''

def page(path,title,desc,body,crumbs=None,extra_schema=None):
    url=DOMAIN+path
    org={'@type':'Organization','@id':DOMAIN+'/#academy','name':'넥스트빌드','url':DOMAIN+'/','telephone':'+82-2-313-8040'}
    graph=[org,{'@type':'WebSite','@id':DOMAIN+'/#website','url':DOMAIN+'/','name':'넥스트빌드','inLanguage':'ko-KR'}]
    breadcrumb=''
    if crumbs:
        entries=[('홈','/')]+crumbs
        graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':DOMAIN+h} for i,(n,h) in enumerate(entries)]})
        breadcrumb='<nav class="breadcrumbs content-wrap" aria-label="현재 위치">'+'<span aria-hidden="true">/</span>'.join(link(e(n),h) for n,h in entries)+'</nav>'
    if extra_schema: graph+=extra_schema
    schema=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('</','<\\/')
    html=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#ffffff"><title>{e(title)} | 코리아AI아카데미 신촌점</title><meta name="description" content="{e(desc,quote=True)}"><link rel="canonical" href="{url}"><meta property="og:type" content="{'article' if extra_schema else 'website'}"><meta property="og:title" content="{e(title,quote=True)}"><meta property="og:description" content="{e(desc,quote=True)}"><meta property="og:url" content="{url}"><meta property="og:locale" content="ko_KR"><link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-dynamic-subset.min.css"><link rel="stylesheet" href="/css/home.css?v={VERSION}"><link rel="stylesheet" href="/css/platform.css?v={VERSION}"><link rel="alternate" type="application/rss+xml" title="코리아AI아카데미 IT 인사이트" href="/rss.xml"><script type="application/ld+json">{schema}</script><script defer src="/js/home.js?v={VERSION}"></script><script defer src="/js/platform.js?v={VERSION}"></script></head><body>{header()}<main id="main">{breadcrumb}{body}</main>{footer()}</body></html>'''
    html=html.replace('코리아AI아카데미 신촌점','넥스트빌드').replace('코리아AI아카데미','넥스트빌드').replace('KOREA AI ACADEMY','NEXT BUILD')
    target=ROOT/('index.html' if path=='/' else path.strip('/')+'/index.html')
    target.parent.mkdir(parents=True,exist_ok=True); target.write_text(html,encoding='utf-8'); PAGES[path]=(title,desc)

def pagehero(kicker,title,desc):
    return f'<section class="page-hero"><div class="content-wrap">{label(kicker)}<h1>{title}</h1><p>{desc}</p></div></section>'

def philosophy_blocks():
    items=[('UPDATE','기술은 변화합니다.<br>교육도 변화해야 합니다.','달라지는 IT 기술과 개발 환경을 살펴보며, 기초와 활용을 함께 연결하는 교육을 지향합니다.','변화하는 기술 반영'),('ASK','질문에서 이해로,<br>이해에서 다음 단계로.','오류의 원인을 정리하고 질문하며, 답을 그대로 따르기보다 해결 과정을 이해하는 학습을 지향합니다.','질문과 피드백'),('CONNECT','흩어진 기술을<br>하나의 실력으로 연결합니다.','언어, 데이터베이스, 웹과 클라우드를 목표에 맞춰 연결하며 학습의 흐름을 만들어갑니다.','연결된 학습'),('CAREER','강의의 마지막이 아닌,<br>커리어의 시작을 준비합니다.','희망 직무의 역할과 필요한 역량을 살펴보며 다음 학습 방향을 구체화합니다.','직무 중심 학습'),('BUILD','배움이 끝난 자리에는<br>내가 만든 결과물이.','기술을 이해하는 것에서 멈추지 않고 작은 기능부터 직접 구현하고 검증하는 경험을 쌓아갑니다.','프로젝트와 결과물')]
    return '<div class="principles">'+''.join(f'<article class="principle reveal"><span>{en}</span><div><h3>{title}</h3><p>{desc}</p></div><b>{tag}</b></article>' for en,title,desc,tag in items)+'</div>'

hero=(ROOT/'site-source/hero.html').read_text(encoding='utf-8')
hero=re.sub(r'<h1 id="hero-title">[\s\S]*?</h1>','<h1 id="hero-title">강의를 듣는 것과<br>실력을 만드는 것은<br><em>다릅니다.</em></h1>',hero)
hero=re.sub(r'<p class="hero-description">[\s\S]*?</p>','<p class="hero-description">변화하는 IT 기술, 끊기지 않는 학습.<br>질문과 피드백으로 당신의 다음 단계를 설계합니다.</p>',hero)
hero=hero.replace('KOREA AI ACADEMY <span>신촌점</span>','BEYOND LEARNING, BUILD YOUR CAREER')
hero=hero.replace('<button class="primary-button" type="button" data-open="contact-dialog">내게 맞는 교육 문의하기</button>',link('나에게 맞는 IT 교육 상담받기','/consultation/','primary-button'))
problems=[('변화하는 기술','지금 배우는 기술을 어디에 활용할 수 있을지 고민되나요?'),('해결되지 않는 질문','오류 앞에서 학습이 자꾸 멈추나요?'),('흩어진 학습 과정','다음에 무엇을 배워야 할지 막막한가요?'),('불명확한 진로','배운 기술을 어떤 직무와 연결할지 궁금한가요?')]
home=hero+f'<section class="section-block problem-section"><div class="content-wrap">{intro("LEARNING, RECONNECTED","열심히 공부했는데,<br>왜 다음 단계가 막막할까요?",center=True)}<div class="problem-grid">'+''.join(f'<article class="reveal"><span class="problem-mark" aria-hidden="true">{s}</span><h3>{t}</h3><p>{d}</p></article>' for s,(t,d) in zip(['↻','?','⌘','◎'],problems))+'</div></div></section>'
home+=f'<section class="section-block soft-blue"><div class="content-wrap">{intro("OUR PHILOSOPHY","그래서 우리는,<br>교육의 방식부터 다르게 설계합니다.","강의의 개수보다 학습의 연결을 중요하게 생각합니다.")}{philosophy_blocks()}{link("교육철학 자세히 보기","/about/","secondary-button")}</div></section>'
home+=f'<section class="section-block"><div class="content-wrap">{intro("FIND YOUR DIRECTION","당신이 선택할 수 있는 IT 커리어","나의 출발점과 목표에 맞춰 관심 있는 분야부터 살펴보세요.")}{course_cards()}</div></section>'
home+=cta('개인의 목표는 다르기에,<br>교육의 시작점도 달라야 합니다.')
home+=f'<section class="section-block"><div class="content-wrap">{intro("LEARNING IN ACTION","우리가 교육하는 방식,<br>그리고 만들어가는 변화.") }<div class="story-home-grid"><a class="classroom-card reveal" href="/stories/#classroom"><img src="{PHOTO}" width="900" height="600" loading="lazy" alt="네이버 플레이스에 등록된 코리아AI아카데미 신촌점 강의실"><div><span>CLASSROOM</span><h3>배움이 시작되는 공간</h3><p>신촌점 교육 공간을 확인해보세요.</p></div></a><a class="project-story-card reveal" href="/stories/#projects">{visual("web")}<div><span>PROJECT EXPERIENCE</span><h3>배운 기술이 결과물이 되는 과정</h3><p>웹서비스, 데이터 분석, 인프라 실습 예시.</p></div></a></div></div></section>'
home+=f'<section class="section-block soft-gray"><div class="content-wrap"><div class="section-title-row">{intro("IT INSIGHT","변화하는 기술을 이해하고,<br>앞으로의 커리어를 준비합니다.")}{link("전체 글 보기","/insights/","secondary-button")}</div>{article_cards(ARTICLES[:3])}</div></section>'
home+=f'<section class="section-block"><div class="content-wrap">{intro("YOUR FIRST VISIT","당신의 첫 시작을 함께합니다.","교육기관 방문 및 상담 안내",True)}<div class="visit-pair"><article><span>신촌역 7번 출구</span><h3>코리아AI아카데미 신촌점</h3><p>서울 마포구 서강로 136<br>아이비타워 2·3층</p>{link("오시는 길 확인하기","/location/","secondary-button")}</article><article><span>학습 방향부터 방문 일정까지</span><h3>나에게 필요한 교육을 함께</h3><p>관심 분야와 목표를 정리해<br>신촌점에 문의해보세요.</p>{link("방문 상담 문의하기","/consultation/","primary-button")}</article></div></div></section>'
page('/','강의를 듣는 것과 실력을 만드는 것은 다릅니다','코리아AI아카데미 신촌점. 최신 기술, 질문과 피드백, 연결된 학습과 프로젝트로 IT 학습의 다음 단계를 설계합니다.',home)

about=pagehero('WHY WE TEACH','질문에서 이해로,<br>이해에서 실력으로.','기술을 배우는 시간을 넘어, 배운 내용을 설명하고 직접 활용하는 경험을 중요하게 생각합니다.')
about+=f'<section class="section-block"><div class="content-wrap">{philosophy_blocks()}</div></section>'
about+=f'<section class="section-block soft-blue" id="system"><div class="content-wrap">{intro("LEARNING SYSTEM","학습하는 방식은<br>목표에 따라 달라질 수 있습니다.","각 학습 방식에는 장점이 있습니다. 아래는 타 서비스의 기능을 단정하는 비교가 아닌, 학습을 설계할 때 살펴볼 관점입니다.") }<div class="comparison-table"><table><thead><tr><th scope="col">살펴볼 기준</th><th scope="col">개별 강의로 학습할 때의 점검</th><th scope="col">우리가 지향하는 방향</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a,b,c in [('기술 환경','제작 시점과 현재 환경 확인','변화하는 환경과 기초 연결'),('질문과 오류','질문 경로와 도움받는 방식 확인','원인 이해와 질의응답'),('학습 순서','다음 단계 직접 선택','목표에 맞는 단계별 학습'),('학습 목표','수강 진도와 완강','직무 역량과 결과물'),('연결 경험','기술별 개념 익히기','기술을 연결한 프로젝트')])+'</tbody></table></div><p class="subtle-note">과정별 질의응답 운영 방식, 활용 도구와 학습 지원 범위는 상담 시 확인해주세요.</p></div></section>'
about+=f'<section class="section-block" id="career"><div class="content-wrap">{intro("CAREER DIRECTION","취업 방향을 이해하고,<br>지금 필요한 학습을 선택합니다.")}<div class="process-grid">'+''.join(f'<article><span>{n}</span><h3>{t}</h3><p>{d}</p></article>' for n,t,d in [('START','현재 수준','처음 배우는 내용과 이미 해본 경험을 구분합니다.'),('DIRECTION','희망 직무','관심 직무가 어떤 문제를 해결하는지 살펴봅니다.'),('CONNECT','학습 연결','현재 수준과 목표 사이에 필요한 기술을 연결합니다.'),('CREATE','결과물 정리','배운 내용을 적용하고 설명할 수 있는 경험을 만듭니다.')])+'</div></div></section>'+cta()
page('/about/','교육철학','변화하는 기술, 질문과 피드백, 연결된 학습, 직무 중심 교육과 프로젝트. 코리아AI아카데미 신촌점이 지향하는 교육 방향입니다.',about,[('교육철학','/about/')])

page('/courses/','IT 교육과정','파이썬·바이브코딩, 웹·풀스택, 데이터 분석·AI, 클라우드·정보보안, IT 자격증 분야의 학습 방향을 살펴보세요.',pagehero('CHOOSE YOUR NEXT STEP','당신이 선택할 수 있는<br>IT 커리어','배우고 싶은 분야를 먼저 만나보세요. 세부 수강 계획은 현재 수준과 목표에 맞춰 상담으로 안내합니다.')+f'<section class="section-block"><div class="content-wrap">{course_cards()}<p class="subtle-note">세부 편성·개설 여부·교습비 등 확정 정보는 과정별 공식 안내를 확인해주세요. {link("교습비 등 안내","/academy/fees/")}</p></div></section>'+cta(),[('교육과정','/courses/')])
for c in COURSES:
    body=f'<section class="course-hero"><div class="content-wrap course-hero-grid"><div>{label(c["en"])}<h1>{c["name"]}</h1><h2>{c["title"]}</h2><p>{c["desc"]}</p>{link("교육과정 상담받기","/consultation/?course="+c["slug"],"primary-button")}</div>{visual(c["visual"])}</div></section>'
    body+=f'<section class="section-block"><div class="content-wrap">{intro("IS THIS FOR YOU?","이런 고민을 하고 계신가요?")}<div class="audience-grid">'+''.join(f'<article><span aria-hidden="true">✓</span><h3>{a}</h3></article>' for a in c['audience'])+'</div></div></section>'
    body+=f'<section class="section-block soft-blue"><div class="content-wrap">{intro("CONNECTED LEARNING","배움은 이렇게 연결됩니다.","아래는 학습 방향을 이해하기 위한 개요입니다. 일차별 내용과 개인별 수강 계획은 상담 시 안내합니다.")}<ol class="course-steps">'+''.join(f'<li><span>{i+1:02d}</span><h3>{s}</h3></li>' for i,s in enumerate(c['steps']))+'</ol><div class="tech-tags">'+''.join(f'<span>{t}</span>' for t in c['tags'])+f'</div><p class="subtle-note">{c["note"]}</p></div></section>'
    body+=f'<section class="section-block"><div class="content-wrap outcome-split"><div>{intro("LEARNING OUTCOME","배운 기술로 남기는 경험")}<h3>{c["output"]}</h3><p>{c["jobs"]}</p><p class="subtle-note">대표 실습 유형을 소개하는 예시입니다. 실습 내용은 과정과 학습 환경에 따라 달라집니다.</p></div><div class="question-panel"><h3>지금 나에게 필요한 교육은?</h3><p>학습 경험과 관심 분야를 알려주세요.<br>세부 과정과 수강 조건을 함께 확인합니다.</p>{link("방문 상담 문의하기","/consultation/?course="+c["slug"],"primary-button")}{link("교습비 등 안내","/academy/fees/","dialog-text-link")}</div></div></section>'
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
    url=art_url(a); c=COURSE_MAP[a['course']]
    body=f'<article class="editorial"><header class="article-header content-wrap">{label(CATEGORIES[a["category"]])}<h1>{e(a["title"])}</h1><p>{e(a["description"])}</p><div class="article-meta">교육 인사이트 · 코리아AI아카데미 신촌점<br>작성 {a["date"]} · 최종 수정 {a["date"]}</div></header><div class="article-reading"><aside class="quick-answer"><h2>먼저, 핵심만 살펴보면</h2><p>{e(a["answer"])}</p></aside>'
    body+=''.join(f'<section id="part-{i+1}"><h2>{e(t)}</h2><p>{e(p)}</p></section>' for i,(t,p) in enumerate(a['sections']))
    body+='<section class="article-faq"><h2>함께 궁금해하는 질문</h2>'+''.join(f'<details><summary>{e(q)}</summary><p>{e(ans)}</p></details>' for q,ans in a['faq'])+'</section>'
    if a['sources']: body+='<aside class="article-sources"><h2>더 확인할 수 있는 공식 자료</h2><ul>'+''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(t)}</a></li>' for t,u in a['sources'])+'</ul><p>공식 문서는 기술 개념을 확인하는 참고 자료입니다. 학습 방향에 대한 설명은 교육 관점의 제안입니다.</p></aside>'
    body+=f'<aside class="related-course">{label("RELATED LEARNING")}<h2>{c["name"]}</h2><p>{c["desc"]}</p>{link("교육 방향 알아보기","/courses/"+c["slug"]+"/","secondary-button")}</aside></div></article>'+cta('혼자 공부하며<br>학습 방향을 고민하고 계신가요?')
    body+=f'<section class="section-block"><div class="content-wrap">{intro("KEEP READING","함께 읽으면 좋은 글")}{article_cards([x for x in ARTICLES if x!=a][:3])}</div></section>'
    schema=[{'@type':'Article','headline':a['title'],'description':a['description'],'datePublished':a['date']+'T09:00:00+09:00','dateModified':a['date']+'T09:00:00+09:00','inLanguage':'ko-KR','mainEntityOfPage':DOMAIN+url,'author':{'@type':'Organization','name':'넥스트빌드'},'publisher':{'@id':DOMAIN+'/#academy'},'articleSection':CATEGORIES[a['category']]}]
    page(url,a['title'],a['description'],body,[('IT 인사이트','/insights/'),(CATEGORIES[a['category']],'/insights/'+a['category']+'/'),(a['title'],url)],schema)

projects=[('fullstack-project','웹서비스 구현 예시','web','fullstack-development','글을 작성·수정·삭제하는 게시판','Java · Spring Boot · React · MySQL'),('data-project','데이터 분석 예시','data','data-analysis','필터와 차트로 살펴보는 데이터','Python · SQL · Pandas'),('cloud-project','인프라 실습 예시','cloud','cloud-security','배포와 운영 로그를 확인하는 흐름','Network · Linux · Docker')]
stories=pagehero('LEARNING IN ACTION','우리가 교육하는 방식,<br>그리고 만들어가는 변화.','실제 교육 공간과 교육 내용을 이해하는 실습 예시를 만나보세요.')
stories+=f'<section class="section-block" id="classroom"><div class="content-wrap classroom-split"><div>{intro("OUR CLASSROOM","배움이 시작되는 공간")}<p>코리아AI아카데미 신촌점의 교육 공간입니다. 신촌역에서 가까운 위치에서 관심 있는 IT 분야의 학습을 시작해보세요.</p>{link("교육시설과 오시는 길","/location/","secondary-button")}</div><figure><img src="{PHOTO}" width="900" height="600" loading="lazy" alt="네이버 플레이스에 등록된 신촌점 강의실 전경"><figcaption>신촌점 강의실 · <a href="https://m.place.naver.com/place/913835942/home" target="_blank" rel="noopener noreferrer">네이버 플레이스 등록 사진</a>. 촬영 시점에 따라 현재 모습과 다를 수 있습니다.</figcaption></figure></div></section>'
stories+=f'<section class="section-block soft-blue" id="projects"><div class="content-wrap">{intro("PROJECT EXPERIENCE","배운 기술을 적용하면<br>어떤 결과물이 나올까요?","아래는 기술과 실습 유형을 보여주는 교육용 샘플입니다. 실제 수강생의 포트폴리오나 성과를 나타내지 않습니다.")}<div class="article-grid">'+''.join(f'<article class="article-card">{link(visual(v,True),"/stories/"+slug+"/","article-image")}<div class="article-card-body"><span>교육용 샘플</span><h3>{link(t,"/stories/"+slug+"/")}</h3><p>{d}</p></div></article>' for slug,t,v,c,d,tags in projects)+'</div></div></section>'
stories+='<section class="section-block" id="students"><div class="content-wrap"><div class="empty-editorial"><span>STUDENT STORIES</span><h2>수강생의 이야기는 실제 기록으로.</h2><p>공개 동의를 받은 원고와 사진이 준비되면 소개하겠습니다.<br>확인되지 않은 후기나 취업 실적을 게시하지 않습니다.</p></div></div></section>'+cta()
page('/stories/','교육 스토리','코리아AI아카데미 신촌점의 강의실과 웹 개발·데이터 분석·인프라 교육용 프로젝트 예시를 확인하세요.',stories,[('교육 스토리','/stories/')])
for slug,t,v,c,d,tags in projects:
    body=pagehero('PROJECT EXPERIENCE · EDUCATIONAL DEMO',t,d)+f'<section class="section-block"><div class="content-wrap"><div class="demo-disclosure"><b>교육용 샘플 프로젝트</b><p>기술 활용 흐름을 설명하기 위한 시연입니다. 실제 수강생 작품·실제 서비스·실적 데이터가 아닙니다.</p></div><div class="project-demo"><iframe title="{t} 자동 시연" src="/demos/project.html?type={v}&amp;v=20261122live" loading="lazy"></iframe></div><div class="demo-info-grid"><article><h2>살펴볼 기능</h2><p>{d}</p></article><article><h2>연결되는 기술</h2><p>{tags}</p></article><article><h2>생각해볼 질문</h2><p>입력한 값이 어디에서 처리되고, 결과가 어떤 흐름으로 화면에 나타날까요?</p></article></div>{link("관련 교육 방향 보기","/courses/"+c+"/","secondary-button")}</div></section>'+cta()
    page('/stories/'+slug+'/',t,d+'를 살펴보는 교육용 프로젝트 시연입니다.',body,[('교육 스토리','/stories/'),(t,'/stories/'+slug+'/')])

academy=pagehero('KOREA AI ACADEMY · SINCHON','신촌에서 시작하는<br>당신의 다음 단계','코리아AI아카데미 신촌점. 관심 분야와 출발점을 바탕으로 학습의 방향을 함께 살펴봅니다.')
academy+=f'<section class="section-block"><div class="content-wrap info-split"><div>{intro("ABOUT THE ACADEMY","배움을 실습과 경험으로 연결합니다.")}<p>생성형 AI와 프로그래밍부터 웹 개발, 데이터 분석, 클라우드·정보보안까지. 기술을 이해하고 직접 활용하는 경험을 중심으로 교육 방향을 안내합니다.</p>{link("교육철학 보기","/about/","secondary-button")}</div><dl class="academy-facts"><div><dt>학습 방향</dt><dd>목표와 학습 수준에 맞춘 상담</dd></div><div><dt>관심 분야</dt><dd>프로그래밍 · 웹 개발 · 데이터 · 클라우드</dd></div><div><dt>교육 공간</dt><dd>서울 마포구 서강로 136<br>아이비타워 2·3층</dd></div><div><dt>교육 상담</dt><dd><a href="tel:023138040">02-313-8040</a></dd></div></dl></div></section>'
academy+=f'<section class="section-block soft-blue" id="facilities"><div class="content-wrap classroom-split"><figure><img src="{PHOTO}" width="900" height="600" loading="lazy" alt="코리아AI아카데미 신촌점 교육시설 강의실"><figcaption>네이버 플레이스 등록 사진 · 촬영 시점에 따라 현재 모습과 다를 수 있습니다.</figcaption></figure><div>{intro("LEARNING SPACE","직접 만나보는 교육 공간")}<p>실제 방문 전 전화 또는 카카오톡으로 일정을 문의해주세요. 현재 시설과 수업 운영은 방문 상담에서 확인하실 수 있습니다.</p>{link("신촌점 오시는 길","/location/","primary-button")}</div></div></section>'+cta()
page('/academy/','학원안내','코리아AI아카데미 신촌점 교육기관과 강의실, 학원등록정보와 오시는 길을 확인하세요.',academy,[('학원안내','/academy/')])

map_svg='''<svg viewBox="0 0 600 380" role="img" aria-labelledby="map-title map-desc"><title id="map-title">신촌역에서 신촌점으로 가는 방향 약도</title><desc id="map-desc">신촌역 7번 출구와 서강로 136 아이비타워의 방향을 표시한 안내용 그림이며 정확한 위치는 네이버 지도를 확인해주세요.</desc><rect width="600" height="380" fill="#eef3f9"/><path d="M0 105H600M290 0V380" stroke="white" stroke-width="48"/><path d="M0 105H600M290 0V380" stroke="#dce5f1" stroke-width="2" stroke-dasharray="7 8"/><path d="M310 136V267H360" stroke="#477cda" stroke-width="5" fill="none" stroke-dasharray="8 6"/><circle cx="310" cy="136" r="9" fill="#2a9d71"/><rect x="325" y="53" width="180" height="41" rx="10" fill="white"/><text x="342" y="80" font-size="18" fill="#254365">신촌역 7번 출구</text><circle cx="360" cy="267" r="11" fill="#3268ad"/><rect x="379" y="218" width="189" height="82" rx="10" fill="#102650"/><text x="392" y="250" font-size="17" fill="white">코리아AI아카데미</text><text x="392" y="277" font-size="15" fill="#b8d6ff">아이비타워 2·3층</text><text x="195" y="218" font-size="16" fill="#8b9bb1">서강로</text><text x="32" y="355" font-size="12" fill="#7d8eaa">정확한 보행 거리·방향은 네이버 길찾기에서 확인해주세요.</text></svg>'''
location=pagehero('VISIT SINCHON','배움으로 향하는 길,<br>신촌에서 만나요.','서울특별시 마포구 서강로 136 아이비타워 2·3층')
location+=f'<section class="section-block"><div class="content-wrap location-grid"><div class="location-map">{map_svg}</div><div>{label("LOCATION")}<h2>코리아AI아카데미 신촌점</h2><dl class="academy-facts"><div><dt>주소</dt><dd>서울특별시 마포구 서강로 136<br>아이비타워 2·3층</dd></div><div><dt>지하철</dt><dd>2호선 신촌역 7번 출구</dd></div><div><dt>교육 상담</dt><dd><a href="tel:023138040">02-313-8040</a></dd></div><div><dt>방문 안내</dt><dd>방문 전 전화 또는 카카오톡으로<br>상담 가능 일정과 장소를 확인해주세요.</dd></div></dl><div class="button-row">{link("네이버 지도에서 위치 보기","https://map.naver.com/p/entry/place/913835942","primary-button")}{link("신촌역에서 길찾기","https://map.naver.com/p/search/"+quote('신촌역 코리아AI아카데미 신촌점'),"secondary-button")}</div></div></div></section>'
location+=f'<section class="section-block soft-blue"><div class="content-wrap classroom-split"><figure><img src="{PHOTO}" width="900" height="600" loading="lazy" alt="네이버 플레이스 신촌점 강의실"><figcaption>네이버 플레이스 등록 사진입니다. 촬영 시점에 따라 현재 모습과 다를 수 있습니다.</figcaption></figure><div>{intro("COME & TALK","학습의 시작점을 함께 찾아보세요.")}<p>방문 일정은 담당자와 확인 후 확정됩니다. 상담 목적과 관심 분야를 먼저 알려주시면 안내에 도움이 됩니다.</p>{link("방문 상담 문의하기","/consultation/","primary-button")}</div></div></section>'
page('/location/','오시는 길 · 신촌역','서울 마포구 서강로 136 아이비타워 2·3층. 코리아AI아카데미 신촌점의 주소와 신촌역 출구, 네이버 지도를 확인하세요.',location,[('학원안내','/academy/'),('오시는 길','/location/')])

consult=pagehero('LET’S FIND YOUR DIRECTION','당신의 IT 커리어,<br>어디서부터 시작해야 할까요?','현재 학습 수준과 희망하는 분야를 바탕으로 학습 방향을 함께 살펴봅니다.')
consult+=f'''<section class="section-block"><div class="content-wrap consultation-grid"><aside class="consult-explainer">{label('VISIT & CONSULT')}<h2>부담 없이,<br>지금의 고민부터.</h2><ol><li><b>관심 분야 정리</b><p>배우고 싶은 기술과 현재 경험을 알려주세요.</p></li><li><b>상담 내용 전달</b><p>아래에서 정리한 내용을 카카오톡으로 보내주세요.</p></li><li><b>방문 일정 확인</b><p>담당자와 가능한 일정을 확인한 뒤 확정합니다.</p></li></ol><div class="consult-direct"><span>바로 문의하고 싶다면</span><a href="tel:023138040">02-313-8040</a>{link('카카오톡 상담',KAKAO)}</div></aside><div class="consult-form-card"><h2>방문 상담 내용 준비하기</h2><p>이 양식은 상담 메시지를 만드는 도구입니다.<br>작성 내용은 서버에 저장되지 않으며, 카카오톡으로 직접 보내야 전달됩니다.</p><form id="consult-form" onsubmit="return false"><noscript><p>상담 메시지를 작성하려면 JavaScript를 켜주세요. 전화로도 문의할 수 있습니다.</p></noscript><div class="form-row"><label for="consult-name">이름 <span>필수</span></label><input id="consult-name" name="name" autocomplete="name" maxlength="40" required placeholder="성함을 입력해주세요"></div><div class="form-row"><label for="consult-phone">연락처 <span>필수</span></label><input id="consult-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" pattern="[0-9+() -]{{9,20}}" maxlength="20" required placeholder="010-0000-0000"></div><div class="form-row"><label for="consult-course">관심 교육 분야</label><select id="consult-course" name="course">{''.join(f'<option value="{c["slug"]}">{c["name"]}</option>' for c in COURSES)}<option value="undecided">아직 정하지 못했습니다</option></select></div><div class="form-row"><label for="consult-goal">교육 목적</label><select id="consult-goal" name="goal"><option>IT 분야 취업</option><option>직무 전환</option><option>실무 역량 강화</option><option>자격증 취득</option><option>프로그래밍 입문</option><option>취미·일상 활용</option></select></div><div class="form-row"><label for="consult-date">방문 희망일 <span>선택</span></label><input id="consult-date" name="date" type="date"></div><div class="form-row"><label for="consult-note">현재 경험과 궁금한 점 <span>선택</span></label><textarea id="consult-note" name="note" rows="3" maxlength="600" placeholder="처음 배우는 분야, 지금 막힌 부분 등을 적어주세요."></textarea></div><label class="form-consent"><input type="checkbox" required name="consent"><span>입력한 상담 내용을 카카오톡으로 직접 전달한다는 점과 <a href="/privacy/" target="_blank" rel="noopener noreferrer">개인정보처리방침</a>을 확인했습니다.</span></label><button class="primary-button" type="submit">상담 메시지 만들기</button><p class="booking-status" role="status" id="booking-status"></p></form><section class="message-result" id="message-result" hidden aria-labelledby="message-title"><h3 id="message-title">내용을 복사해서 카카오톡으로 보내주세요.</h3><textarea id="consult-message" readonly rows="9" aria-label="전달할 상담 메시지"></textarea><div class="button-row"><button class="secondary-button" type="button" id="copy-consult">상담 내용 복사</button><a class="kakao-send" href="{KAKAO}" target="_blank" rel="noopener noreferrer" data-conversion="kakao">카카오톡으로 전달</a></div><p>카카오톡에 직접 전송한 뒤 담당자 답변을 확인해주세요. 작성만으로 예약이 접수되거나 확정되지는 않습니다.</p></section></div></div></section>'''
consult+='<section class="section-block soft-gray"><div class="content-wrap faq-wrap">'+intro('BEFORE YOU VISIT','상담 전에 궁금한 점')+''.join(f'<details class="faq-item"><summary>{q}</summary><p>{ans}</p></details>' for q,ans in [('아직 배우고 싶은 분야를 정하지 못했어요.','관심 있는 업무나 만들어보고 싶은 것부터 이야기해주세요. 현재 경험을 바탕으로 탐색할 분야를 함께 살펴봅니다.'),('온라인에서 작성하면 예약이 완료되나요?','아니요. 작성한 내용을 카카오톡으로 직접 보내거나 전화로 문의해야 합니다. 방문 일정은 담당자의 확인 후 확정됩니다.'),('수강료와 개강일은 어디에서 확인하나요?','교육과정별 편성과 개설 여부를 함께 확인해야 합니다. 확정된 수강 조건은 신촌점 공식 안내를 확인하거나 전화로 문의해주세요.')])+'</div></section>'
page('/consultation/','방문 상담 문의','관심 분야와 학습 목표를 정리해 코리아AI아카데미 신촌점에 문의하세요. 전화·카카오톡 상담 후 방문 일정을 확인합니다.',consult,[('방문 상담','/consultation/')])

notices=pagehero('NOTICE','학원 소식을<br>확인하세요.','운영과 방문 상담에 관한 안내입니다.')+f'<section class="section-block"><div class="content-wrap"><a class="notice-row" href="/notices/visit-guide/"><span>안내</span><h2>신촌점 방문 상담 및 문의 안내</h2><time datetime="2026-12-14">2026.12.14</time></a></div></section>'
page('/notices/','공지사항','코리아AI아카데미 신촌점의 방문 상담과 홈페이지 안내를 확인하세요.',notices,[('학원안내','/academy/'),('공지사항','/notices/')])
page('/notices/visit-guide/','신촌점 방문 상담 및 문의 안내','방문 전 상담 가능한 일정과 교육 분야를 전화 또는 카카오톡으로 확인해주세요.',pagehero('NOTICE','신촌점 방문 상담 및 문의 안내','2026.12.14')+'<article class="article-reading"><h2>방문 전 일정을 먼저 확인해주세요.</h2><p>희망하는 교육 분야와 현재 경험을 알려주시면 상담 내용을 정리하는 데 도움이 됩니다. 방문 장소와 가능한 일정은 담당자의 답변을 통해 확인해주세요.</p><h2>전화·카카오톡으로 문의할 수 있습니다.</h2><p>교육 상담 전화는 02-313-8040입니다. 홈페이지 상담 양식은 전달할 메시지를 준비하는 용도이며, 카카오톡에 직접 보내야 내용이 전달됩니다.</p>'+link('방문 상담 문의하기','/consultation/','primary-button')+'</article>',[('공지사항','/notices/'),('방문 상담 안내','/notices/visit-guide/')])
page('/academy/fees/','교습비 등 안내','코리아AI아카데미 신촌점 교육과정별 교습비, 교습시간, 개설 여부와 수강 조건 확인 안내입니다.',pagehero('COURSE INFORMATION','교습비 및 수강 조건 안내','과정별 정확한 수강 조건을 확인해주세요.')+'<section class="section-block"><div class="content-wrap narrow"><div class="information-note"><h2>과정별 확정 자료를 준비 중입니다.</h2><p>현재 홈페이지에는 임의의 교습비·교습시간·정원을 기재하지 않았습니다. 게시할 공식 자료가 확인되면 이 페이지에 과정별로 안내합니다.</p><p>지금 수강 조건을 확인하려면 신촌점에 문의해주세요.</p>'+link('02-313-8040 전화 문의','tel:023138040','primary-button')+'</div></div></section>',[('학원안내','/academy/'),('교습비 등 안내','/academy/fees/')])

page('/privacy/','이용자 정보 안내','넥스트빌드 홈페이지의 상담 메시지 작성과 외부 서비스 이용에 관한 안내입니다.',pagehero('INFORMATION','이용자 정보 안내','회원 가입 없이 교육 안내를 확인할 수 있습니다.')+'<article class="article-reading"><h2>상담 양식은 메시지 작성 도구입니다.</h2><p>이름, 연락처와 문의 내용을 입력하면 사용자의 화면 안에서 전달할 메시지를 만듭니다. 이 사이트는 해당 내용을 서버나 브라우저 저장소에 저장하지 않습니다. 작성만으로 상담 내용이 전송되거나 예약이 접수되지 않습니다.</p><h2>외부 서비스 이용</h2><p>복사한 내용을 카카오톡으로 직접 보내면 해당 서비스와 상담 수신자에게 내용이 전달됩니다. 보내기 전에 내용을 확인하고 해당 서비스의 개인정보 처리 조건을 확인해주세요. 전화 링크는 기기의 전화 기능을 엽니다.</p><h2>회원 정보와 방문 분석</h2><p>회원 가입과 로그인, 결제 기능을 운영하지 않습니다. 현재 이 사이트에 GA4 방문 분석 태그는 연결하지 않았습니다. 호스팅 제공자 GitHub는 서비스 운영과 보안을 위해 접속 정보를 처리할 수 있습니다.</p><p><a class="text-link" href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages">GitHub Pages 데이터 처리 안내</a></p><p>시행일: 2026년 12월 14일</p></article>',[('이용자 정보 안내','/privacy/')])

urls=''.join(f'<url><loc>{xe(DOMAIN+p)}</loc><lastmod>{DATE}</lastmod></url>' for p in PAGES)
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+urls+'</urlset>',encoding='utf-8')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+DOMAIN+'/sitemap.xml\n',encoding='utf-8')
def rss_date(value):
    return format_datetime(datetime.fromisoformat(value).replace(hour=9,tzinfo=timezone(timedelta(hours=9))).astimezone(timezone.utc),usegmt=True)
rss=''.join(f'<item><title>{xe(a["title"])}</title><link>{DOMAIN+art_url(a)}</link><guid isPermaLink="true">{DOMAIN+art_url(a)}</guid><description>{xe(a["description"])}</description><pubDate>{rss_date(a["date"])}</pubDate></item>' for a in ARTICLES)
(ROOT/'rss.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>코리아AI아카데미 IT 인사이트</title><link>'+DOMAIN+'/insights/</link><description>IT 기술과 학습 방향을 연결하는 교육 인사이트</description><language>ko-KR</language>'+rss+'</channel></rss>',encoding='utf-8')
(ROOT/'build-manifest.json').write_text(json.dumps({'date':DATE,'pages':list(PAGES)},ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Built {len(PAGES)} pages, {len(ARTICLES)} articles, sitemap and RSS.')
