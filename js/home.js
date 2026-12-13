(() => {
  'use strict';
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  if (!location.hash) window.scrollTo({ top: 0, left: 0, behavior: 'instant' });

  let dialogTrigger = null;
  const dialogs = [...document.querySelectorAll('dialog')];
  function openDialog(id, trigger) {
    const next = document.getElementById(id);
    if (!(next instanceof HTMLDialogElement)) return;
    dialogs.forEach(dialog => { if (dialog.open) dialog.close(); });
    dialogTrigger = trigger || dialogTrigger;
    next.showModal();
    document.body.classList.add('dialog-open');
  }
  document.querySelectorAll('[data-open]').forEach(button => {
    button.addEventListener('click', () => openDialog(button.dataset.open, button));
  });
  document.querySelectorAll('[data-close]').forEach(button => {
    button.addEventListener('click', () => button.closest('dialog').close());
  });
  document.querySelectorAll('[data-switch]').forEach(button => {
    button.addEventListener('click', () => openDialog(button.dataset.switch));
  });
  dialogs.forEach(dialog => {
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const r = dialog.getBoundingClientRect();
      if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
    });
    dialog.addEventListener('close', () => {
      if (dialogs.some(item => item.open)) return;
      document.body.classList.remove('dialog-open');
      dialogTrigger?.focus({ preventScroll: true });
    });
  });

  const scene = document.querySelector('.learning-scene');
  const create = document.getElementById('demo-create');
  const feedback = document.getElementById('demo-feedback');
  const prompt = document.querySelector('[data-demo-copy]');
  const counter = document.getElementById('project-count');
  const samples = ['새로운 아이디어를 정리해줘.', '나만의 학습 계획을 만들어줘.', '프로젝트 소개글을 작성해줘.'];
  let sample = 0;
  if (create) create.addEventListener('click', () => {
    create.disabled = true;
    create.textContent = '만드는 중…';
    feedback.textContent = '';
    scene.classList.add('is-making');
    window.setTimeout(() => {
      sample = (sample + 1) % samples.length;
      prompt.textContent = samples[sample];
      counter.textContent = String(sample + 3).padStart(2, '0');
      feedback.textContent = '예시 결과물이 완성됐어요.';
      scene.classList.remove('is-making');
      create.textContent = '다시 만들어보기 ✦';
      create.disabled = false;
    }, 1100);
  });
})();
