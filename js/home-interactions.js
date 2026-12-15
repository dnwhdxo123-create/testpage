(() => {
  'use strict';
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('.principle').forEach(row => {
    const release = () => row.classList.remove('is-pressed');
    row.addEventListener('pointerdown', () => row.classList.add('is-pressed'));
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(type => row.addEventListener(type, release));
  });

  const root = document.querySelector('.learning-carousel');
  if (!root) return;
  const viewport = root.querySelector('.learning-carousel-viewport');
  const track = root.querySelector('.learning-carousel-track');
  const cards = [...track.children];
  const controls = root.querySelector('.learning-carousel-controls');
  const previous = root.querySelector('[data-carousel-prev]');
  const next = root.querySelector('[data-carousel-next]');
  const toggle = root.querySelector('[data-carousel-toggle]');
  const dots = root.querySelector('.learning-carousel-dots');
  const current = root.querySelector('[data-carousel-current]');
  const total = root.querySelector('[data-carousel-total]');
  const announce = root.querySelector('.carousel-announcement');
  const mobile = matchMedia('(max-width:700px)');
  let perPage = mobile.matches ? 1 : 2;
  let page = 0, pages = 1, timer = null, direction = 1;
  let userPaused = false, hovered = false, focused = false, touching = false, focusResume = false;
  let inView = !('IntersectionObserver' in window), gesture = null;

  function schedule() {
    clearTimeout(timer);
    timer = null;
    const playing = pages > 1 && inView && !document.hidden && !motion.matches &&
      !userPaused && !hovered && (!focused || focusResume) && !touching;
    root.dataset.carouselState = playing ? 'playing' : 'paused';
    if (playing) timer = setTimeout(() => {
      if (page === pages - 1) direction = -1;
      else if (page === 0) direction = 1;
      show(page + direction);
    }, 4500);
  }
  function show(index, manual = false) {
    page = ((index % pages) + pages) % pages;
    const gap = parseFloat(getComputedStyle(track).columnGap) || 0;
    const cardWidth = cards[0].getBoundingClientRect().width;
    track.style.transform = `translate3d(${-page * perPage * (cardWidth + gap)}px,0,0)`;
    cards.forEach((card, i) => card.setAttribute('aria-hidden', String(Math.floor(i / perPage) !== page)));
    [...dots.children].forEach((button, i) => button.setAttribute('aria-current', String(i === page)));
    current.textContent = String(page + 1);
    root.dataset.carouselPage = String(page + 1);
    if (manual) announce.textContent = cards.slice(page * perPage, (page + 1) * perPage)
      .map(card => card.querySelector('h3').textContent).join(', ');
    schedule();
  }
  function layout() {
    const firstVisible = page * perPage;
    perPage = mobile.matches ? 1 : 2;
    pages = Math.ceil(cards.length / perPage);
    page = Math.min(Math.floor(firstVisible / perPage), pages - 1);
    root.style.setProperty('--carousel-per-page', String(perPage));
    total.textContent = String(pages);
    dots.replaceChildren();
    for (let i = 0; i < pages; i++) {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.carouselPage = String(i + 1);
      button.setAttribute('aria-label', `${i + 1}번째 고민 페이지 보기`);
      button.setAttribute('aria-controls', 'learning-concerns');
      button.addEventListener('click', () => show(i, true));
      dots.append(button);
    }
    previous.disabled = next.disabled = pages < 2;
    show(page);
  }
  function motionSetting() {
    toggle.disabled = motion.matches;
    toggle.setAttribute('aria-label', motion.matches ? '동작 줄이기 설정으로 자동 넘김 사용 안 함' :
      userPaused ? '자동 넘김 재생' : '자동 넘김 일시정지');
    toggle.setAttribute('aria-pressed', String(userPaused));
    toggle.firstElementChild.textContent = userPaused ? '▶' : 'Ⅱ';
    schedule();
  }
  previous.addEventListener('click', () => show(page - 1, true));
  next.addEventListener('click', () => show(page + 1, true));
  toggle.addEventListener('click', () => { userPaused = !userPaused; focusResume = !userPaused; motionSetting(); });
  root.addEventListener('pointerenter', event => { if (event.pointerType === 'mouse') { hovered = true; schedule(); } });
  root.addEventListener('pointerleave', () => { hovered = false; schedule(); });
  root.addEventListener('focusin', event => {
    focused = true;
    if (event.target !== toggle) focusResume = false;
    schedule();
  });
  root.addEventListener('focusout', () => requestAnimationFrame(() => {
    focused = root.contains(document.activeElement);
    if (!focused) focusResume = false;
    schedule();
  }));
  viewport.addEventListener('pointerdown', event => {
    if (event.pointerType === 'mouse') return;
    gesture = {x: event.clientX, y: event.clientY}; touching = true; schedule();
  });
  viewport.addEventListener('pointerup', event => {
    if (!gesture) return;
    const dx = event.clientX - gesture.x, dy = event.clientY - gesture.y;
    gesture = null; touching = false;
    if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.4) show(page + (dx < 0 ? 1 : -1), true);
    else schedule();
  });
  viewport.addEventListener('pointercancel', () => { gesture = null; touching = false; schedule(); });
  document.addEventListener('visibilitychange', schedule);
  motion.addEventListener('change', motionSetting);
  if ('ResizeObserver' in window) new ResizeObserver(layout).observe(viewport);
  else window.addEventListener('resize', layout);
  if ('IntersectionObserver' in window) new IntersectionObserver(entries => {
    inView = entries[0].isIntersecting; schedule();
  }, {threshold: .15}).observe(root);
  root.classList.add('is-ready');
  controls.hidden = false;
  layout();
  motionSetting();
})();
