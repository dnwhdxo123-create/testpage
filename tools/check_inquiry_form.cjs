const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(require('node:path').join(__dirname,'../js/consultation-form.js'),'utf8');
function run(enabled=true) {
  let id=0,cleared=false;const redirects=[],calls=[],handlers={},formValues={name:'TEST INQUIRY',phone:'010-0000-0000',goal:'IT 분야 취업'};
  const field=()=>({checked:false,addEventListener(type,fn){this[type]=fn;},focus(){}});
  const button={},status={},course={value:'python-vibe-coding',options:[{value:'python-vibe-coding'}],selectedOptions:[{textContent:'파이썬·바이브코딩'}]};
  const required=field(),optional=field();required.checked=true;
  const form={querySelector(){return button;},reportValidity(){return true;},elements:{namedItem(){return {value:''};}},addEventListener(type,fn){handlers[type]=fn;}};
  const nodes={'consult-form':form,'booking-status':status,'consult-course':course,'required-consent':required,'ads-consent':optional,'consult-name':field(),'consult-phone':field()};
  const sdk={enabled,submit(record){return new Promise((resolve,reject)=>calls.push({record,resolve,reject}));}};
  const ctx={window:{StackonIntake:sdk},document:{getElementById(name){assert.ok(name in nodes,'unexpected element '+name);return nodes[name];},referrer:'https://source.example/path?phone=private#private'},location:{origin:'https://koreaai-sinchon.com',pathname:'/consultation/',replace(path){redirects.push(path);},search:'?utm_source=sample&email=private'},localStorage:{removeItem(key){assert.equal(key,'stackon.consultation.draft.v1');cleared=true;},setItem(){throw Error('PII persisted locally');}},crypto:{randomUUID(){return '250bfbd1-7611-4477-a798-'+String(++id).padStart(12,'0');}},Date,URL,URLSearchParams,FormData:class{get(k){return formValues[k]||'';}}};
  vm.runInNewContext(source,ctx);
  return {redirects,calls,button,status,required,optional,submit:()=>handlers.submit({preventDefault(){}}),cleared:()=>cleared};
}
(async()=>{
  let site=run();assert.equal(site.cleared(),true);
  site.required.checked=false;await site.submit();assert.equal(site.calls.length,0);
  site.required.checked=true;const first=site.submit();assert.deepEqual(site.redirects,[]);assert.equal(site.button.disabled,true);assert.equal(site.calls.length,1);
  await site.submit();assert.equal(site.calls.length,1);
  assert.equal(site.calls[0].record.advertising,null);assert.ok(!('date' in site.calls[0].record.data));assert.ok(!('note' in site.calls[0].record.data));
  const original=site.calls[0].record.id;site.calls[0].reject(Error('UNCONFIRMED'));await first;
  assert.deepEqual(site.redirects,[]);assert.ok(!site.status.className.includes('success'));assert.equal(site.button.textContent,'문의 남기기');
  const retry=site.submit();assert.equal(site.calls[1].record.id,original);site.calls[1].resolve({id:original});await retry;
  assert.deepEqual(site.redirects,['/']);assert.ok(site.status.className.includes('success'));assert.ok(site.status.textContent.includes(original));assert.ok(!site.status.textContent.includes('010-'));
  await site.submit();assert.equal(site.calls.length,2);
  site=run();site.optional.checked=true;site.optional.change();const withAds=site.submit();
  assert.equal(site.calls[0].record.advertising.campaign.utm_source,'sample');assert.ok(!('email' in site.calls[0].record.advertising.campaign));assert.ok(!site.calls[0].record.advertising.referrer.includes('?'));
  site.calls[0].resolve({id:site.calls[0].record.id});await withAds;
  site=run(false);assert.equal(site.button.disabled,true);await site.submit();assert.equal(site.calls.length,0);assert.deepEqual(site.redirects,[]);assert.ok(!site.status.className.includes('success'));
  console.log('PASS: sheet-only inquiry; no preview/local persistence; required consent; pending clicks; verified receipt only; redirect home after success only; stable retry ID; optional ads; unavailable receiver never claims success.');
})().catch(error=>{console.error(error);process.exitCode=1;});

