/* Require a stored receipt through anonymous fetch, frame acknowledgement or bounded status checks. */
(() => {
  'use strict';
  const endpoint=document.querySelector('meta[name="stackon-intake-endpoint"]')?.content||'';
  const enabled=/^https:\/\/script\.google\.com\/macros\/s\/[a-zA-Z0-9_-]+\/exec$/.test(endpoint);
  const openedAt=Date.now();
  function submit(record,website='') {
    if (!enabled) return Promise.reject(new Error('NOT_CONFIGURED'));
    return new Promise((resolve,reject)=>{
      const nonce=crypto.randomUUID();
      const callback='stackonReceipt_'+record.id.replace(/-/g,'')+'_'+nonce.replace(/-/g,'');
      const controller=new AbortController();
      let finished=false,frame,form,script,startTimer,deadline,fallbackTimer,pollTimer,frameSent=false;
      let payload;
      function finish(error,transport) {
        if (finished) return;finished=true;
        [startTimer,deadline,fallbackTimer,pollTimer].forEach(clearTimeout);
        controller.abort();script?.remove();form?.remove();frame?.remove();
        window.removeEventListener('message',onMessage);delete window[callback];
        if (error) reject(error);
        else {console.info('[STACKON] Inquiry receipt confirmed via '+transport);resolve({id:record.id});}
      }
      function accept(result,transport) {
        if (finished || result?.id!==record.id) return;
        if (result.ok===true) finish(null,transport);
        else if (result.pending!==true && transport!=='status') finish(new Error(result.code||'FAILED'));
      }
      function onMessage(event) {
        if (!/^https:\/\/(?:script\.google\.com|(?:[a-z0-9-]+\.)?script\.googleusercontent\.com|[a-z0-9-]+-script\.googleusercontent\.com)$/.test(event.origin)) return;
        const value=event.data;
        if (value?.type!=='stackon-inquiry-receipt' || value.nonce!==nonce) return;
        accept(value,'frame');
      }
      function sendFrame() {
        if (finished||frameSent) return;frameSent=true;
        frame=document.createElement('iframe');frame.name='stackonSubmit_'+nonce.replace(/-/g,'');frame.hidden=true;frame.title='문의 전송';
        form=document.createElement('form');form.method='POST';form.action=endpoint;form.target=frame.name;form.hidden=true;
        for (const [name,value] of [['payload',JSON.stringify(payload)],['transport','frame']]) {
          const input=document.createElement('input');input.name=name;input.value=value;form.appendChild(input);
        }
        document.body.append(frame,form);form.submit();
      }
      function poll() {
        if (finished) return;
        clearTimeout(pollTimer);script?.remove();script=document.createElement('script');
        const url=new URL(endpoint);url.search=new URLSearchParams({action:'status',id:record.id,callback,_:String(Date.now())}).toString();script.src=url.href;
        // Retry even when a blocked script produces neither a callback nor an error event.
        pollTimer=setTimeout(poll,3000);document.head.appendChild(script);
      }
      function start() {
        payload={version:1,id:record.id,nonce,fields:record.data,consent:record.consent,advertising:record.consent.optionalAds?record.advertising:null,page:location.origin+location.pathname,website,elapsedMs:Date.now()-openedAt};
        window.addEventListener('message',onMessage);
        window[callback]=value=>accept(value,'status');
        deadline=setTimeout(()=>finish(new Error('UNCONFIRMED')),18000);
        pollTimer=setTimeout(poll,2200);fallbackTimer=setTimeout(sendFrame,5000);
        if (typeof fetch!=='function') {sendFrame();return;}
        fetch(endpoint,{method:'POST',body:new URLSearchParams({payload:JSON.stringify(payload)}),credentials:'omit',mode:'cors',redirect:'follow',signal:controller.signal})
          .then(response=>{if(!response.ok)throw Error('NETWORK');return response.json();})
          .then(value=>{
            if (value?.ok===false && typeof value.code==='string') finish(new Error(value.code));
            else accept(value,'direct response');
          }).catch(()=>{if(!finished)sendFrame();});
      }
      // Autofill can submit immediately; meet the server minimum age before sending.
      const delay=Math.max(0,1250-(Date.now()-openedAt));
      if (delay) startTimer=setTimeout(start,delay);else start();
    });
  }
  window.StackonIntake=Object.freeze({enabled,submit});
})();
