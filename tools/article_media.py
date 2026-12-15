"""Editorial figures, contents, and topic-matched live teaching examples."""
from html import escape as e


def article_cover(article):
    pictures = {'python':'python-workbench.png','ai':'python-workbench.png','web':'web-workbench.svg',
                'data':'sql-workbench.png','cloud':'cloud-workbench.svg','career':'project-notebook.png'}
    name = 'data-workbench-cover.png' if article.get('format')=='data-guide' else pictures.get(article['visual'],'project-notebook.png')
    src = '/assets/articles/'+name
    return f'<figure class="article-cover article-reveal"><a href="{src}" target="_blank" rel="noopener" data-media-zoom><img src="{src}" width="1280" height="720" alt="{e(article["title"])}의 학습 흐름을 설명하는 교육용 화면"></a><figcaption><span>STACKON · LEARNING NOTES</span><span>이해를 돕기 위해 직접 제작한 교육용 예시 화면</span></figcaption></figure>'


def article_toc(article):
    return '<nav class="article-toc" aria-label="이 글의 목차"><b>이 글에서 살펴볼 내용</b>'+''.join(
        f'<a href="#part-{i+1}"><span>0{i+1}</span>{e(title)}</a>' for i,(title,_) in enumerate(article['sections']))+'</nav>'


def live_example(kind, title='움직이는 실습 화면으로 살펴보세요.'):
    descriptions={'web':'글을 작성하고 수정·삭제하는 웹서비스의 흐름을 보여줍니다.',
                  'data':'필터가 바뀔 때 차트와 집계 결과가 달라지는 흐름을 보여줍니다.',
                  'cloud':'컨테이너 빌드부터 서비스 상태 확인까지의 배포 흐름을 보여줍니다.'}
    return f'<aside class="article-live-example article-reveal"><div class="article-media-heading"><span>IN PRACTICE</span><h3>{title}</h3><p>{descriptions[kind]}</p></div><div class="article-live-preview" data-article-demo><iframe loading="lazy" tabindex="-1" title="교육용 {kind} 실습 화면 자동 시연" src="/demos/project.html?type={kind}&amp;v=20261216-5"></iframe><span class="article-live-label">● 가상 데이터 · 교육용 자동 시연</span><button type="button" class="article-demo-toggle" data-demo-toggle aria-label="실습 화면 시연 일시정지" aria-pressed="false">Ⅱ 시연</button></div><p class="article-media-caption">실제 서비스나 수강생 성과를 나타내지 않는 교육용 샘플입니다.</p></aside>'
