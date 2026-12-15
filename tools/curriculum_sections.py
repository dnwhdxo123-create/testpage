"""Static curriculum content imported from the user's archived academy page."""
from html import escape as e
import json


def build_curriculum_sections(root):
    data = json.loads((root / 'content/curriculum.json').read_text(encoding='utf-8'))
    tracks = data['tracks']
    cards = []
    for program in data['programs']:
        if program['group'] != 'it':
            continue
        kind = program['visual']
        preview = (
            f'<div class="career-demo-preview" data-curriculum-demo>'
            f'<iframe loading="lazy" tabindex="-1" title="{e(program["name"])} 교육용 자동 시연" '
            f'src="/demos/project.html?type={kind}&amp;v=20261216-2"></iframe>'
            '<span class="career-demo-label">● 교육용 샘플 · 자동 시연</span>'
            '<button type="button" class="career-demo-toggle" data-demo-toggle '
            f'aria-label="{e(program["name"])} 미리보기 일시정지" aria-pressed="false">Ⅱ 시연</button></div>'
        )
        cards.append(
            f'<article class="career-program">{preview}<div class="career-program-body">'
            f'<span class="career-program-label">{e(program["label"])}</span><h3>{e(program["name"])}</h3>'
            f'<p>{e(program["desc"])}</p><ul>'+''.join('<li>'+e(topic)+'</li>' for topic in program['topics'])+'</ul>'
            f'<div class="career-program-result"><b>{e(program["duration"])}</b><span>목표 결과물 · {e(program["output"])}</span></div>'
            f'<a class="career-curriculum-link" href="#curriculum-roadmap" data-curriculum-link="{program["track"]}">커리큘럼 보기 <span aria-hidden="true">↗</span></a>'
            '</div></article>'
        )
    career = (
        '<section class="section-block career-program-section" id="career-programs"><div class="content-wrap">'
        '<div class="block-heading"><span class="section-kicker">IT CAREER</span>'
        '<h2>IT 취업을 위한<br>실무 교육과정</h2>'
        '<p>개발 기초부터 데이터 분석, 클라우드 보안 인프라까지.<br>분야별 기술을 직접 다루고 프로젝트에 적용하는 과정을 살펴보세요.</p></div>'
        '<div class="career-program-grid">'+''.join(cards)+'</div>'
        '<div class="career-program-footer"><p>미리보기는 가상 데이터로 동작하는 교육용 샘플입니다.</p>'
        '<a class="text-link" href="/courses/">프로그래밍 입문·AI 활용·자격증 등 전체 교육과정 보기 ↗</a></div>'
        '</div></section>'
    )
    backdrop = '<svg class="practice-backdrop" viewBox="0 0 1000 650" fill="none" aria-hidden="true"><g transform="translate(80 40) rotate(-9 450 280)"><rect x="110" y="30" width="740" height="490" rx="32" stroke="currentColor" stroke-width="3"/><rect x="129" y="50" width="701" height="450" rx="17" fill="currentColor" opacity=".22"/><g stroke="currentColor" stroke-width="13" stroke-linecap="round"><path d="M170 109H434M170 151H637M170 194H548M170 238H715"/></g><g fill="currentColor"><rect x="445" y="335" width="68" height="95" rx="7"/><rect x="536" y="300" width="68" height="130" rx="7"/><rect x="627" y="258" width="68" height="172" rx="7"/></g><path d="M110 520L32 592H915L850 520" stroke="currentColor" stroke-width="3"/></g></svg>'
    process = (
        '<section class="practice-section" id="learning-process" aria-labelledby="practice-title">'+backdrop+
        '<div class="content-wrap"><div class="practice-heading"><span class="section-kicker">LEARN BY DOING</span>'
        '<h2 id="practice-title">설명만 듣는 수업보다,<br><em>직접 해보는 경험을.</em></h2>'
        '<p>처음 접하는 기술도 이해하고, 따라 해보고, 결과를 확인하는 과정으로 연결합니다.<br>배우는 기술은 달라도 경험을 쌓는 방식은 같습니다.</p></div>'
        '<div class="practice-steps">'+''.join(
            f'<article class="practice-card reveal" style="--practice-order:{i}"><span>STEP 0{i+1}</span><h3>{e(title)}</h3><p>{e(desc)}</p></article>'
            for i,(title,desc) in enumerate(data['process']))+'</div></div></section>'
    )
    tabs = ''.join(
        f'<button type="button" role="tab" class="curriculum-tab" id="curriculum-tab-{key}" '
        f'aria-controls="curriculum-panel-{key}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" '
        f'data-curriculum-tab="{key}">{e(track["name"])}</button>'
        for i,(key,track) in enumerate(tracks.items()))
    panels = []
    for key,track in tracks.items():
        steps = ''.join(
            f'<button type="button" class="curriculum-step" data-curriculum-step="{i}" aria-pressed="{str(i==0).lower()}" '
            f'style="--glass-order:{i}"><span class="curriculum-step-number">0{i+1}</span>'
            f'<span class="curriculum-step-title">{e(title)}</span><span class="curriculum-step-copy">{e(desc)}</span></button>'
            for i,(title,desc) in enumerate(track['steps']))
        options = ''
        if key == 'ai':
            options = '<details class="curriculum-ai-options"><summary>AI 라이프 클래스 · 3가지 독립 과정 살펴보기</summary><div>'+''.join(
                f'<article><span>{e(p["duration"])}</span><h4>{e(p["name"])}</h4><ul>'+''.join('<li>'+e(t)+'</li>' for t in p['topics'])+
                f'</ul><p>목표 결과물 · {e(p["output"])}</p></article>' for p in data['programs'] if p['group']=='ai')+'</div></details>'
        panels.append(
            f'<div class="curriculum-panel" role="tabpanel" id="curriculum-panel-{key}" aria-labelledby="curriculum-tab-{key}">'
            f'<div class="curriculum-heading"><h3>{e(track["name"])}</h3><p>{e(track["duration"])}</p></div>'
            '<div class="curriculum-grid">'+steps+'</div>'
            f'<p class="curriculum-output"><span>목표 결과물</span><strong>{e(track["output"])}</strong></p>{options}</div>'
        )
    roadmap = (
        '<section class="curriculum-section" id="curriculum-roadmap" aria-labelledby="curriculum-title"><div class="content-wrap">'
        '<div class="curriculum-intro"><span class="section-kicker">LEARNING ROADMAP</span>'
        '<h2 id="curriculum-title">처음부터 완성까지,<br>학습 흐름을 확인해보세요.</h2>'
        '<p>관심 있는 교육과정을 선택하면 해당 과정의 주요 학습 단계와 목표 결과물을 확인할 수 있습니다.</p></div>'
        '<div class="curriculum-tabs" role="tablist" aria-label="교육과정 학습 로드맵">'+tabs+'</div>'
        '<div class="curriculum-auto-control"><span>카드에 마우스를 올리거나 눌러 학습 단계를 살펴보세요.</span>'
        '<button type="button" data-curriculum-auto aria-label="단계 자동 안내 일시정지" aria-pressed="false"><span aria-hidden="true">Ⅱ</span> 단계 자동 안내</button></div>'
        '<div class="curriculum-panels">'+''.join(panels)+'</div>'
        '<div class="curriculum-contact"><a href="/consultation/">교육과정 문의 남기기 <span aria-hidden="true">↗</span></a></div>'
        '</div></section>'
    )
    return career, process, roadmap
