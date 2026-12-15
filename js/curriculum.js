(() => {
  'use strict';
  const root = document.getElementById('curriculum-roadmap');
  if (!root) return;
  const motion = matchMedia('(prefers-reduced-motion:reduce)');
  const tabs = [...root.querySelectorAll('[data-curriculum-tab]')];
  const panels = [...root.querySelectorAll('.curriculum-panel')];
  const toggle = root.querySelector('[data-curriculum-auto]');
  let selected = tabs[0].dataset.curriculumTab, index = 0;
  let timer = null, frame = 0, latest = null, manualUntil = 0;
  let inView = !('IntersectionObserver' in window), paused = false, hovered = false, focused = false, focusResume = false;
  const pending = new Set();
  const later = (fn, ms) => { const id = setTimeout(() => { pending.delete(id); fn(); }, ms); pending.add(id); };
  const panel = () => document.getElementById(`curriculum-panel-${selected}`);
  const cards = () => [...panel().querySelectorAll('.curriculum-step')];
  function schedule() {
    clearTimeout(timer);
    const playing = inView && !paused && !hovered && (!focused || focusResume) && !document.hidden && !motion.matches;
    root.dataset.curriculumState = playing ? 'playing' : 'paused';
    if (playing) timer = setTimeout(() => selectStep(index + 1), Math.max(3400, manualUntil - Date.now()));
  }
  function shine(card, delay = 0) {
    if (motion.matches) return;
    later(() => {
      if (!card.isConnected || card.closest('[hidden]')) return;
      card.classList.remove('is-wave');
      void card.offsetWidth;
      card.classList.add('is-wave');
      later(() => card.classList.remove('is-wave'), 680);
    }, delay);
  }
  function selectStep(next, manual = false) {
    const list = cards();
    index = ((next % list.length) + list.length) % list.length;
    list.forEach((card, i) => { card.classList.toggle('is-current', i === index); card.setAttribute('aria-pressed', String(i === index)); });
    root.dataset.activeStep = String(index + 1);
    if (manual) manualUntil = Date.now() + 7000;
    shine(list[index]);
    schedule();
  }
  function selectTrack(key) {
    if (!tabs.some(tab => tab.dataset.curriculumTab === key)) return;
    selected = key;
    tabs.forEach(tab => { const active = tab.dataset.curriculumTab === key; tab.setAttribute('aria-selected', String(active)); tab.tabIndex = active ? 0 : -1; });
    panels.forEach(item => { item.hidden = item.id !== `curriculum-panel-${key}`; });
    root.dataset.curriculumTrack = key;
    manualUntil = Date.now() + 2500;
    selectStep(0);
    cards().forEach((card, i) => shine(card, i * 130));
  }
  function locate(card, x, y) {
    const r = card.getBoundingClientRect();
    const px = Math.max(0, Math.min(r.width, x-r.left)), py = Math.max(0, Math.min(r.height, y-r.top));
    card.style.setProperty('--glass-x', `${px}px`); card.style.setProperty('--glass-y', `${py}px`);
    if (!motion.matches) {
      card.style.setProperty('--glass-rx', `${(-(py/r.height-.5)*7).toFixed(2)}deg`);
      card.style.setProperty('--glass-ry', `${((px/r.width-.5)*7).toFixed(2)}deg`);
    }
  }
  function ripple(card, x, y) {
    if (motion.matches) return;
    const r = card.getBoundingClientRect(), wave = document.createElement('span');
    const size = Math.hypot(r.width,r.height)*2;
    wave.className = 'curriculum-ripple'; wave.setAttribute('aria-hidden','true');
    wave.style.left = `${x-r.left}px`; wave.style.top = `${y-r.top}px`;
    wave.style.width = wave.style.height = `${size}px`;
    card.append(wave); wave.addEventListener('animationend', () => wave.remove(), {once:true});
    later(() => wave.remove(), 900);
  }
  function release() { root.querySelectorAll('.is-pressed').forEach(card => card.classList.remove('is-pressed')); }
  tabs.forEach((tab, i) => {
    tab.addEventListener('click', () => selectTrack(tab.dataset.curriculumTab));
    tab.addEventListener('keydown', event => {
      const next = event.key === 'ArrowRight' ? (i+1)%tabs.length : event.key === 'ArrowLeft' ? (i+tabs.length-1)%tabs.length : event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length-1 : -1;
      if (next >= 0) { event.preventDefault(); tabs[next].focus(); selectTrack(tabs[next].dataset.curriculumTab); }
    });
  });
  document.querySelectorAll('[data-curriculum-link]').forEach(link => link.addEventListener('click', () => selectTrack(link.dataset.curriculumLink)));
  root.addEventListener('pointerenter', event => { if (event.pointerType === 'mouse') { hovered = true; schedule(); } });
  root.addEventListener('pointerleave', () => { hovered = false; release(); schedule(); });
  root.addEventListener('pointerover', event => {
    const card = event.target.closest('.curriculum-step');
    if (card && event.pointerType !== 'touch') selectStep(cards().indexOf(card), true);
  });
  root.addEventListener('pointermove', event => {
    const card = event.target.closest('.curriculum-step');
    if (!card || event.pointerType === 'touch') return;
    latest = {card, x:event.clientX, y:event.clientY};
    if (!frame) frame = requestAnimationFrame(() => { frame = 0; if (latest) locate(latest.card, latest.x, latest.y); });
  }, {passive:true});
  root.addEventListener('pointerout', event => {
    const card = event.target.closest('.curriculum-step');
    if (card && !card.contains(event.relatedTarget)) {
      card.style.setProperty('--glass-rx','0deg'); card.style.setProperty('--glass-ry','0deg'); card.classList.remove('is-pressed');
    }
  });
  root.addEventListener('pointerdown', event => {
    const card = event.target.closest('.curriculum-step'); if (!card) return;
    selectStep(cards().indexOf(card), true); locate(card,event.clientX,event.clientY);
    card.classList.add('is-pressed'); ripple(card,event.clientX,event.clientY);
    cards().forEach((other,i) => { if (other !== card) shine(other,Math.abs(index-i)*90); });
  }, {passive:true});
  root.addEventListener('click', event => {
    const card = event.target.closest('.curriculum-step'); if (!card) return;
    selectStep(cards().indexOf(card), true);
    if (event.detail === 0) { const r = card.getBoundingClientRect(); ripple(card,r.left+r.width/2,r.top+r.height/2); }
  });
  root.addEventListener('focusin', event => {
    focused = true; if (!toggle.contains(event.target)) focusResume = false;
    const card = event.target.closest('.curriculum-step'); if (card) selectStep(cards().indexOf(card), true);
    schedule();
  });
  root.addEventListener('focusout', () => requestAnimationFrame(() => { focused = root.contains(document.activeElement); if (!focused) focusResume = false; release(); schedule(); }));
  function motionSetting() {
    toggle.disabled = motion.matches;
    toggle.setAttribute('aria-pressed', String(paused));
    toggle.setAttribute('aria-label', motion.matches ? '동작 줄이기 설정으로 단계 자동 안내 사용 안 함' : paused ? '단계 자동 안내 재생' : '단계 자동 안내 일시정지');
    toggle.firstElementChild.textContent = paused ? '▶' : 'Ⅱ'; schedule();
  }
  toggle.addEventListener('click', () => { paused = !paused; focusResume = !paused; motionSetting(); });
  ['pointerup','pointercancel','blur'].forEach(type => window.addEventListener(type, release));
  document.addEventListener('visibilitychange', schedule); motion.addEventListener('change', motionSetting);
  if ('IntersectionObserver' in window) new IntersectionObserver(entries => {
    inView = entries[0].isIntersecting; root.classList.toggle('is-in-view',inView);
    if (inView) cards().forEach((card,i) => shine(card,i*130)); schedule();
  }, {threshold:.12}).observe(root);
  root.classList.add('is-enhanced'); selectTrack(selected); motionSetting();
})();
