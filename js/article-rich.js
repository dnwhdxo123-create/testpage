(() => {
  'use strict';
  const article = document.querySelector('.editorial-rich'); if (!article) return;
  const motion = matchMedia('(prefers-reduced-motion:reduce)');
  const progress = document.querySelector('.article-reading-progress');
  let readingFrame = 0;
  function reading() {
    const rect = article.getBoundingClientRect();
    const length = Math.max(1,rect.height-window.innerHeight*.5);
    const value = Math.max(0,Math.min(1,-rect.top/length));
    if (progress) { progress.style.setProperty('--reading-progress',String(value)); progress.setAttribute('aria-valuenow',String(Math.round(value*100))); }
    readingFrame = 0;
  }
  window.addEventListener('scroll',() => { if (!readingFrame) readingFrame=requestAnimationFrame(reading); },{passive:true});
  window.addEventListener('resize',reading); reading();
  if ('IntersectionObserver' in window) {
    if (!motion.matches) {
      const reveal = new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('is-visible');reveal.unobserve(entry.target);}}),{threshold:.08});
      document.documentElement.classList.add('article-motion-ready');
      article.querySelectorAll('.article-reveal').forEach(el=>reveal.observe(el));
    }
    const links = [...article.querySelectorAll('.article-toc a,.data-guide-toc a')];
    const observer = new IntersectionObserver(entries=>entries.forEach(entry=>{
      if(entry.isIntersecting)links.forEach(link=>link.classList.toggle('is-current',link.hash==='#'+entry.target.id));
    }),{rootMargin:'-15% 0px -65% 0px',threshold:0});
    links.forEach(link=>{const target=document.getElementById(link.hash.slice(1));if(target)observer.observe(target);});
  }
  article.querySelectorAll('video').forEach(video=>{
    const button = video.closest('figure')?.querySelector('[data-video-play]');
    function label(){if(button){button.textContent=video.paused?'▶ 영상 재생':'Ⅱ 영상 일시정지';button.setAttribute('aria-pressed',String(!video.paused));}}
    button?.addEventListener('click',()=>{if(video.paused)video.play().catch(()=>label());else video.pause();});
    ['play','pause','ended'].forEach(type=>video.addEventListener(type,label));
    if('IntersectionObserver' in window)new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)video.pause();},{threshold:0}).observe(video);
    document.addEventListener('visibilitychange',()=>{if(document.hidden)video.pause();});label();
  });
  const zoomLinks = [...article.querySelectorAll('[data-media-zoom]')];
  if (zoomLinks.length && 'HTMLDialogElement' in window) {
    const dialog=document.createElement('dialog');dialog.className='article-image-dialog';
    const close=document.createElement('button');close.type='button';close.textContent='닫기 ✕';close.setAttribute('aria-label','이미지 크게 보기 닫기');
    const img=document.createElement('img'),caption=document.createElement('p');
    dialog.append(close,img,caption);document.body.append(dialog);
    close.addEventListener('click',()=>dialog.close());
    dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close();});
    dialog.addEventListener('close',()=>document.documentElement.classList.remove('article-lightbox-open'));
    zoomLinks.forEach(link=>link.addEventListener('click',event=>{
      if(event.ctrlKey||event.metaKey||event.shiftKey)return;
      event.preventDefault();const source=link.querySelector('img');img.src=link.href;img.alt=source?.alt||'교육용 예시 화면';caption.textContent=img.alt;
      document.documentElement.classList.add('article-lightbox-open');dialog.showModal();close.focus();
    }));
  }
})();
