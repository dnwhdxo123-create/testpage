(() => {
  'use strict';
  const rail = document.querySelector('.quick-actions');
  if (!rail) return;
  let frame = 0;
  function update() { rail.hidden = window.scrollY < window.innerHeight * .75; frame = 0; }
  window.addEventListener('scroll', () => { if (!frame) frame = requestAnimationFrame(update); }, {passive:true});
  window.addEventListener('resize', update);
  rail.querySelector('[data-quick-top]').addEventListener('click', () => window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}));
  update();
})();
