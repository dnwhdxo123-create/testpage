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
    const result = document.getElementById('message-result');
    const message = document.getElementById('consult-message');
    const status = document.getElementById('booking-status');
    const drafts = window.StackonDrafts;
    const controls = document.getElementById('draft-controls');
    const requiredConsent = document.getElementById('required-consent');
    const adsConsent = document.getElementById('ads-consent');
    let adsSelectedAt = null;
    let currentRecordId = null;
    const intake = window.StackonIntake;
    let sending = false, lastAttempt = null, confirmedSignature = null;
    const showStatus = (text, kind='') => {
      status.textContent = text;
      status.className = 'booking-status' + (kind ? ' is-'+kind : '');
    };
    const refreshSavedNotice = () => {
      const record = drafts?.read();
      controls.hidden = !record;
      if (!record && currentRecordId) {
        currentRecordId = null;
        result.hidden = true;
        message.value = '';
        showStatus('보관 기간이 지난 상담 내용을 삭제했어요.');
      }
      return record;
    };
    adsConsent.addEventListener('change', () => {
      adsSelectedAt = adsConsent.checked ? new Date().toISOString() : null;
    });
    refreshSavedNotice();
    window.addEventListener('pageshow', refreshSavedNotice);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshSavedNotice(); });
    window.setInterval(refreshSavedNotice, 60000);
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (sending || !form.reportValidity()) return;
      const data = new FormData(form);
      const digits = String(data.get('phone')).replace(/\D/g,'');
      if (digits.length < 9 || digits.length > 15) {
        showStatus('연락처를 다시 확인해주세요.', 'error');
        document.getElementById('consult-phone').focus(); return;
      }
      const fields = {name:String(data.get('name')).trim(),phone:String(data.get('phone')).trim(),course:course.value,courseLabel:course.selectedOptions[0].textContent,goal:String(data.get('goal'))};
      if (!fields.name) { document.getElementById('consult-name').focus(); showStatus('성함을 입력해주세요.','error'); return; }
      message.value = ['[STACKON. 스택온 방문 상담 문의]',`이름: ${fields.name}`,`연락처: ${fields.phone}`,`관심 분야: ${fields.courseLabel}`,`교육 목적: ${fields.goal}`,'가능한 방문 일정을 확인 부탁드립니다.'].join('\n');
      result.hidden = false;
      if (intake?.enabled) {
        const signature = JSON.stringify([fields,requiredConsent.checked,adsConsent.checked]);
        if (confirmedSignature === signature) { showStatus('이미 접수된 상담 내용입니다. 담당자 확인 후 연락드리겠습니다.','success'); return; }
        const submitButton = form.querySelector('button[type="submit"]');
        sending = true; submitButton.disabled = true; submitButton.textContent = '접수 중…';
        result.hidden = true;
        showStatus('상담 내용을 전달하고 있습니다. 잠시만 기다려주세요.');
        try {
          if (!lastAttempt || lastAttempt.signature !== signature) {
            if (!drafts?.create) throw new Error('UNAVAILABLE');
            lastAttempt = {signature,record:drafts.create(fields,{required:requiredConsent.checked,optionalAds:adsConsent.checked,optionalAdsAt:adsSelectedAt})};
          }
          const receipt = await intake.submit(lastAttempt.record, String(form.elements.namedItem('website')?.value || ''));
          confirmedSignature = signature;
          try { drafts.clear(); } catch {}
          currentRecordId = null; controls.hidden = true;
          document.getElementById('message-title').textContent = '상담 접수가 완료되었습니다.';
          message.value += `\n접수번호: ${receipt.id}`;
          showStatus('상담 내용이 접수되었습니다. 담당자 확인 후 연락드리겠습니다. 방문 일정은 별도로 확인해주세요.','success');
        } catch (error) {
          try { drafts?.save(fields,{required:requiredConsent.checked,optionalAds:adsConsent.checked,optionalAdsAt:adsSelectedAt}); controls.hidden=false; } catch {}
          document.getElementById('message-title').textContent = '접수 확인이 필요합니다.';
          showStatus(error.message === 'RATE_LIMIT' ? '잠시 전에 접수된 연락처입니다. 잠시 후 다시 시도하거나 전화로 확인해주세요.' : '접수 완료를 확인하지 못했습니다. 다시 누르면 같은 접수번호로 확인합니다. 아래 내용을 복사해 카카오톡으로 문의할 수도 있습니다.','error');
        } finally {
          sending = false; submitButton.disabled = false; submitButton.textContent = '상담 신청하기'; result.hidden = false;
          result.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth',block:'center'});
        }
        return;
      }
      try {
        if (!drafts) throw new Error('SAVE_UNAVAILABLE');
        const record = drafts.save(fields,{required:requiredConsent.checked,optionalAds:adsConsent.checked,optionalAdsAt:adsSelectedAt});
        currentRecordId = record.id;
        document.getElementById('message-title').textContent = '저장한 내용을 확인해주세요.';
        message.value += `\n저장 번호: ${record.id}\n개인정보 수집·이용: 동의\n광고 유입 분석: ${record.consent.optionalAds ? '동의' : '미동의'}`;
        controls.hidden = false;
        showStatus('상담 내용이 저장되었습니다. 담당자에게 전달하려면 아래 카카오톡 버튼을 이용해주세요.','success');
      } catch {
        document.getElementById('message-title').textContent = '상담 내용을 확인해주세요.';
        showStatus('상담 내용을 저장하지 못했어요. 아래 내용을 복사해 카카오톡으로 보내거나 전화로 문의해주세요.','error');
      }
      result.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth',block:'center'});
    });
    document.getElementById('restore-consult').addEventListener('click', () => {
      const record = refreshSavedNotice();
      if (!record) { showStatus('불러올 상담 내용이 없습니다.'); return; }
      const data = record.data;
      for (const key of ['name','phone','goal']) {
        const field = form.elements.namedItem(key);
        if (field) field.value = data[key] || '';
      }
      if ([...course.options].some(option => option.value === data.course)) course.value = data.course;
      requiredConsent.checked = false;
      adsConsent.checked = false;
      adsSelectedAt = null;
      showStatus('저장한 내용을 불러왔어요. 변경 사항과 동의 항목을 확인한 뒤 다시 저장해주세요.');
      document.getElementById('consult-name').focus();
    });
    document.getElementById('delete-consult').addEventListener('click', () => {
      try {
        drafts.clear();
        form.reset();
        if ([...course.options].some(option => option.value === selected)) course.value = selected;
        adsSelectedAt = null;
        currentRecordId = null;
        controls.hidden = true;
        result.hidden = true;
        message.value = '';
        showStatus(intake?.enabled ? '임시 작성 내용을 삭제했어요. 이미 접수된 내용의 삭제는 담당자에게 문의해주세요.' : '저장된 상담 내용을 삭제했어요.');
      } catch { showStatus('저장 내용을 삭제하지 못했어요. 잠시 후 다시 시도해주세요.','error'); }
    });
    document.getElementById('copy-consult').addEventListener('click', async event => {
      const button = event.currentTarget;
      try {
        await navigator.clipboard.writeText(message.value);
        button.textContent = '복사했어요';
        showStatus('복사한 내용을 카카오톡 대화창에 붙여넣어 보내주세요. 방문 일정은 담당자 확인 후 확정됩니다.');
      } catch {
        message.focus(); message.select();
        showStatus('자동 복사를 사용할 수 없어요. 선택된 메시지를 직접 복사해주세요.');
      }
    });
  }
})();
