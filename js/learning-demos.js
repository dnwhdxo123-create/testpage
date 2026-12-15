(() => {
  'use strict';
  const motion = matchMedia('(prefers-reduced-motion:reduce)');
  const items = [...document.querySelectorAll('[data-curriculum-demo],[data-article-demo]')].map(root => ({
    root, frame:root.querySelector('iframe'), button:root.querySelector('[data-demo-toggle]'),
    inView:!('IntersectionObserver' in window), paused:false
  })).filter(item => item.frame);
  function update(item) {
    const playing = item.inView && !item.paused && !document.hidden && !motion.matches;
    item.root.dataset.demoPlaying = String(playing);
    item.frame.contentWindow?.postMessage({type:'academy-demo-visibility',visible:playing},location.origin);
    if (item.button) {
      item.button.disabled = motion.matches;
      item.button.setAttribute('aria-pressed',String(item.paused));
      item.button.setAttribute('aria-label', `${item.frame.title} ${item.paused ? '재생' : '일시정지'}`);
      item.button.textContent = item.paused ? '▶ 시연' : 'Ⅱ 시연';
    }
  }
  items.forEach(item => {
    if ('ResizeObserver' in window) new ResizeObserver(entries => {
      item.root.style.setProperty('--demo-scale',String(entries[0].contentRect.width/760));
    }).observe(item.root);
    else item.root.style.setProperty('--demo-scale',String(item.root.clientWidth/760));
    if ('IntersectionObserver' in window) new IntersectionObserver(entries => {
      item.inView = entries[0].isIntersecting; update(item);
    }, {threshold:.05}).observe(item.root);
    item.frame.addEventListener('load',() => update(item));
    item.button?.addEventListener('click',() => { item.paused = !item.paused; update(item); });
    update(item);
  });
  document.addEventListener('visibilitychange',() => items.forEach(update));
  motion.addEventListener('change',() => items.forEach(update));
})();
