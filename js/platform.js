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
})();
