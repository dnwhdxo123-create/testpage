/* Send inquiries only to the configured private-sheet receiver. No local drafts. */
(() => {
  'use strict';
  const form=document.getElementById('consult-form'); if (!form) return;
  const intake=window.StackonIntake;
  const status=document.getElementById('booking-status');
  const button=form.querySelector('button[type="submit"]');
  const course=document.getElementById('consult-course');
  const required=document.getElementById('required-consent');
  const optional=document.getElementById('ads-consent');
  const campaignKeys=['utm_source','utm_medium','utm_campaign','utm_content','utm_term','utm_id','campaign_id','adset_id','ad_id','n_campaign','n_ad_group','n_ad'];
  let sending=false,attempt=null,confirmed=null,optionalAt=null;
  try { localStorage.removeItem('stackon.consultation.draft.v1'); } catch (_) {}
  const selected=new URLSearchParams(location.search).get('course');
  if ([...course.options].some(o=>o.value===selected)) course.value=selected;
  optional.addEventListener('change',()=>{optionalAt=optional.checked?new Date().toISOString():null;});
  function show(text,kind='') { status.textContent=text;status.className='booking-status'+(kind?' is-'+kind:''); }
  function record(fields) {
    const now=new Date().toISOString();let advertising=null;
    if (optional.checked) {
      const params=new URLSearchParams(location.search),campaign={};
      campaignKeys.forEach(k=>{if(params.has(k))campaign[k]=params.get(k).slice(0,200);});
      let referrer='';try {const url=new URL(document.referrer);referrer=url.origin+url.pathname;}catch(_){}
      advertising={campaign,landingPage:location.origin+location.pathname,referrer,selectedAt:optionalAt||now};
    }
    return {id:crypto.randomUUID(),data:fields,consent:{required:true,requiredAt:now,optionalAds:optional.checked},advertising};
  }
  if (!intake?.enabled) {
    button.disabled=true;
    show('온라인 문의 접수를 준비하고 있습니다. 지금은 전화로 문의해주세요.');
  }
  form.addEventListener('submit',async event=>{
    event.preventDefault();
    if (sending || !form.reportValidity() || !required.checked) return;
    if (!intake?.enabled) {show('현재 온라인 문의를 접수할 수 없습니다. 전화로 문의해주세요.','error');return;}
    const data=new FormData(form);
    const fields={name:String(data.get('name')||'').trim(),phone:String(data.get('phone')||'').trim(),course:course.value,courseLabel:course.selectedOptions[0].textContent,goal:String(data.get('goal')||'')};
    if (!fields.name) {show('성함을 입력해주세요.','error');document.getElementById('consult-name').focus();return;}
    if (!/^[0-9]{9,15}$/.test(fields.phone.replace(/\D/g,''))) {show('연락처를 다시 확인해주세요.','error');document.getElementById('consult-phone').focus();return;}
    const signature=JSON.stringify([fields,optional.checked]);
    if (confirmed===signature) {show('이미 접수된 문의입니다. 담당자 확인 후 연락드리겠습니다.','success');return;}
    sending=true;button.disabled=true;button.textContent='문의 보내는 중…';show('문의를 전달하고 있습니다. 잠시만 기다려주세요.');
    try {
      if (!attempt || attempt.signature!==signature) attempt={signature,record:record(fields)};
      const receipt=await intake.submit(attempt.record,String(form.elements.namedItem('website')?.value||''));
      confirmed=signature;
      show('문의가 접수되었습니다. 담당자 확인 후 연락드리겠습니다. 접수번호: '+receipt.id,'success');
      location.replace('/');
    } catch(error) {
      show(error.message==='RATE_LIMIT'?'잠시 전에 접수된 연락처입니다. 잠시 후 다시 시도하거나 전화로 확인해주세요.':'문의 접수 완료를 확인하지 못했습니다. 다시 눌러 확인하거나 전화로 문의해주세요.','error');
    } finally {sending=false;button.disabled=false;button.textContent='문의 남기기';}
  });
})();

