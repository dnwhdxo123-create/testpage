(() => {
  'use strict';
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.getElementById('platform-nav');
  const dropdowns = [...document.querySelectorAll('.nav-dropdown')];
  const closeMenu = () => {
    nav.classList.remove('is-open');
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.setAttribute('aria-label', '전체 메뉴 열기');
  };
  menuButton.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? '전체 메뉴 닫기' : '전체 메뉴 열기');
  });
  dropdowns.forEach(item => item.addEventListener('toggle', () => {
    if (item.open) dropdowns.filter(other => other !== item).forEach(other => { other.open = false; });
  }));
  document.addEventListener('click', event => {
    if (!event.target.closest('.platform-header')) {
      closeMenu(); dropdowns.forEach(item => { item.open = false; });
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') { closeMenu(); dropdowns.forEach(item => { item.open = false; }); }
  });
  nav.querySelectorAll('a').forEach(a => a.addEventListener('click', closeMenu));
  matchMedia('(min-width:1001px)').addEventListener('change', event => { if (event.matches) closeMenu(); });

  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion:reduce)').matches) {
    const observer = new IntersectionObserver(entries => entries.forEach(entry => {
      if (entry.isIntersecting) { entry.target.classList.add('is-visible'); observer.unobserve(entry.target); }
    }), { threshold: 0.08 });
    document.querySelectorAll('.reveal').forEach(el => observer.observe(el));
    document.documentElement.classList.add('motion-ready');
  }

  const search = document.getElementById('insight-search');
  if (search) search.addEventListener('input', () => {
    const term = search.value.trim().toLocaleLowerCase('ko');
    const cards = [...document.querySelectorAll('.article-card[data-title]')];
    let visible = 0;
    cards.forEach(card => {
      card.hidden = !card.textContent.toLocaleLowerCase('ko').includes(term);
      if (!card.hidden) visible++;
    });
    document.getElementById('search-status').textContent = `${visible}개의 글`;
    const empty = document.querySelector('.empty-search');
    if (empty) empty.hidden = visible > 0;
  });

  const finder = document.getElementById('finder-course');
  if (finder) finder.addEventListener('change', () => {
    const allowed = ['python-vibe-coding','fullstack-development','data-analysis','cloud-security','certification'];
    const url = allowed.includes(finder.value) ? `/courses/${finder.value}/` : '/consultation/?course=undecided';
    document.getElementById('finder-link').setAttribute('href', url);
  });
  const form = document.getElementById('consult-form');
  if (form) {
    const course = document.getElementById('consult-course');
    const selected = new URLSearchParams(location.search).get('course');
    if ([...course.options].some(option => option.value === selected)) course.value = selected;
    const date = document.getElementById('consult-date');
    const now = new Date();
    date.min = `${now.getFullYear()}-${String(now.getMonth()+1).padStart(2,'0')}-${String(now.getDate()).padStart(2,'0')}`;
    const result = document.getElementById('message-result');
    const message = document.getElementById('consult-message');
    const status = document.getElementById('booking-status');
    form.addEventListener('submit', event => {
      event.preventDefault();
      if (!form.reportValidity()) return;
      const data = new FormData(form);
      const digits = String(data.get('phone')).replace(/\D/g,'');
      if (digits.length < 9 || digits.length > 15) {
        status.textContent = '연락처를 다시 확인해주세요.';
        document.getElementById('consult-phone').focus(); return;
      }
      message.value = ['[STACKON. 스택온 방문 상담 문의]',`이름: ${String(data.get('name')).trim()}`,`연락처: ${String(data.get('phone')).trim()}`,`관심 분야: ${course.selectedOptions[0].textContent}`,`교육 목적: ${data.get('goal')}`,`방문 희망일: ${data.get('date') || '일정 협의'}`,`현재 경험과 문의: ${String(data.get('note')).trim() || '상담 시 안내받고 싶습니다.'}`,'가능한 방문 일정을 확인 부탁드립니다.'].join('\n');
      result.hidden = false;
      status.textContent = '메시지를 준비했어요. 아래 내용을 복사해 카카오톡으로 직접 전달해주세요.';
      result.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth',block:'center'});
    });
    document.getElementById('copy-consult').addEventListener('click', async event => {
      const button = event.currentTarget;
      try {
        await navigator.clipboard.writeText(message.value);
        button.textContent = '복사했어요';
        status.textContent = '복사한 내용을 카카오톡 대화창에 붙여넣어 보내주세요. 방문 일정은 담당자 확인 후 확정됩니다.';
      } catch {
        message.focus(); message.select();
        status.textContent = '자동 복사를 사용할 수 없어요. 선택된 메시지를 직접 복사해주세요.';
      }
    });
  }
})();
