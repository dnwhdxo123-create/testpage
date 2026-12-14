/* Server receipts are checked before displaying successful submission. */
(() => {
  'use strict';
  const endpoint = document.querySelector('meta[name="stackon-intake-endpoint"]')?.content || '';
  const enabled = /^https:\/\/script\.google\.com\/macros\/s\/[a-zA-Z0-9_-]+\/exec$/.test(endpoint);
  const openedAt = Date.now();
  function submit(record, website = '') {
    if (!enabled) return Promise.reject(new Error('NOT_CONFIGURED'));
    const payload = {version:1,id:record.id,fields:record.data,consent:record.consent,advertising:record.consent.optionalAds ? record.advertising : null,page:location.origin+location.pathname,website,elapsedMs:Date.now()-openedAt};
    return new Promise((resolve,reject) => {
      const frame = document.createElement('iframe');
      frame.name = 'stackonSubmit_' + record.id.replace(/-/g,''); frame.hidden = true; frame.title = '상담 접수 전송';
      const form = document.createElement('form');
      form.method = 'POST'; form.action = endpoint; form.target = frame.name; form.hidden = true;
      const input = document.createElement('input'); input.name = 'payload'; input.value = JSON.stringify(payload); form.appendChild(input);
      const callback = 'stackonReceipt_' + record.id.replace(/-/g,'');
      let timer, deadline, script, finished = false;
      function finish(error, receipt) {
        if (finished) return; finished = true;
        clearTimeout(timer); clearTimeout(deadline); script?.remove(); form.remove(); frame.remove(); delete window[callback];
        if (error) reject(error); else resolve(receipt);
      }
      function poll() {
        if (finished) return;
        script?.remove(); script = document.createElement('script');
        const url = new URL(endpoint); url.search = new URLSearchParams({action:'status',id:record.id,callback,_:String(Date.now())}).toString();
        script.src = url.href;
        script.onerror = () => { timer=setTimeout(poll,2000); };
        document.head.appendChild(script);
      }
      window[callback] = result => {
        if (finished || result?.id !== record.id) return;
        if (result.ok === true) finish(null, {id:record.id});
        else if (result.pending === true) timer=setTimeout(poll,2000);
        else finish(new Error(result.code || 'FAILED'));
      };
      document.body.append(frame,form);
      deadline=setTimeout(() => finish(new Error('UNCONFIRMED')),30000);
      form.submit(); timer=setTimeout(poll,1400);
    });
  }
  window.StackonIntake=Object.freeze({enabled,submit});
})();
