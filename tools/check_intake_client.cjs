const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(require('node:path').join(__dirname,'../js/consultation-submit.js'),'utf8');
const record={id:'250bfbd1-7611-4477-a798-b37d864391a0',data:{name:'PRIVATE_TEST_NAME',phone:'010-0000-0000'},consent:{required:true,optionalAds:false},advertising:{campaign:{private:'discard'}}};
function run(endpoint='https://script.google.com/macros/s/TEST_ONLY_NOT_DEPLOYED/exec') {
  let now=100000,seq=0;const timers=new Map(),requests=[],head=[],body=[],listeners=new Map();
  const node=tag=>({tag,children:[],appendChild(c){this.children.push(c);},remove(){this.removed=true;},submit(){this.submitted=true;}});
  const window={addEventListener(type,fn){listeners.set(type,fn);},removeEventListener(type){listeners.delete(type);}};
  const document={querySelector(){return {content:endpoint};},createElement:node,head:{appendChild(n){head.push(n);}},body:{append(...nodes){body.push(...nodes);}}};
  class Clock extends Date{static now(){return now;}}
  class Abort{constructor(){this.signal={aborted:false};}abort(){this.signal.aborted=true;}}
  const ctx={window,document,location:{origin:'https://koreaai-sinchon.com',pathname:'/consultation/'},URL,URLSearchParams,Date:Clock,AbortController:Abort,crypto:{randomUUID:()=> '650bfbd1-7611-4477-a798-b37d864391a0'},console:{info(){}},fetch(url,options){return new Promise((resolve,reject)=>requests.push({url,options,resolve,reject}));},setTimeout(fn,ms){timers.set(++seq,{fn,at:now+ms});return seq;},clearTimeout(id){timers.delete(id);}};
  vm.runInNewContext(source,ctx);
  return {window,requests,head,body,timers,listeners,api:window.StackonIntake,
    advance(ms){const end=now+ms;for(;;){const t=[...timers].filter(([,v])=>v.at<=end).sort((a,b)=>a[1].at-b[1].at)[0];if(!t)break;now=t[1].at;timers.delete(t[0]);t[1].fn();}now=end;},
    message(origin,data){listeners.get('message')?.({origin,data});},
    callback(){return window[Object.keys(window).find(k=>k.startsWith('stackonReceipt_'))];}
  };
}
const flush=async()=>{for(let i=0;i<8;i++)await Promise.resolve();};
const success=(site,value={ok:true,id:record.id})=>site.requests[0].resolve({ok:true,json:()=>Promise.resolve(value)});
(async()=>{
  let site=run(),settled=false;let result=site.api.submit(record).then(v=>{settled=true;return v;});
  assert.equal(site.requests.length,0);site.advance(1250);assert.equal(site.requests.length,1);
  const options=site.requests[0].options,payload=JSON.parse(options.body.get('payload'));
  assert.equal(options.credentials,'omit');assert.equal(options.mode,'cors');assert.equal(payload.advertising,null);assert.ok(payload.elapsedMs>=1200);
  assert.ok(!site.requests[0].url.includes('010-'));assert.equal(settled,false);
  success(site);assert.equal((await result).id,record.id);assert.equal(site.timers.size,0);assert.equal(options.signal.aborted,true);
  site=run();result=site.api.submit(record);site.advance(1250);site.requests[0].reject(Error('CORS'));await flush();
  assert.ok(site.body[1].submitted);const posted=JSON.parse(site.body[1].children[0].value);assert.equal(site.body[1].children[1].value,'frame');
  const message={type:'stackon-inquiry-receipt',id:record.id,nonce:posted.nonce,ok:true};
  site.message('https://evil.example',message);assert.equal(site.listeners.size,1);
  site.message('https://n-test-script.googleusercontent.com',{...message,nonce:'wrong'});assert.equal(site.listeners.size,1);
  site.message('https://n-test-script.googleusercontent.com',{...message,id:'wrong'});assert.equal(site.listeners.size,1);
  site.message('https://n-test-script.googleusercontent.com',message);assert.equal((await result).id,record.id);assert.ok(site.body.every(n=>n.removed));assert.equal(site.listeners.size,0);
  site=run();result=site.api.submit(record);site.advance(1250);site.advance(2200);assert.equal(site.head.length,1);site.advance(3000);assert.equal(site.head.length,2);
  assert.ok(!site.head[0].src.includes('010-'));assert.ok(!site.head[0].src.includes('PRIVATE_TEST_NAME'));
  site.callback()({ok:true,id:'wrong'});assert.ok(site.timers.size>0);site.callback()({ok:true,id:record.id});await result;assert.equal(site.timers.size,0);
  site=run();result=site.api.submit(record);site.advance(1250);site.advance(18000);await assert.rejects(result,/UNCONFIRMED/);assert.equal(site.timers.size,0);assert.equal(site.listeners.size,0);
  site=run();result=site.api.submit(record);site.advance(1250);success(site,{ok:false,code:'RATE_LIMIT'});await assert.rejects(result,/RATE_LIMIT/);
  site=run('https://invalid.example/');await assert.rejects(site.api.submit(record),/NOT_CONFIGURED/);assert.equal(site.requests.length,0);
  console.log('PASS: anonymous direct response; autofill age; CORS/frame fallback; origin/nonce/ID checks; stalled-script retry; no-ack deadline; no PII in URLs; truthful failures and cleanup.');
})().catch(error=>{console.error(error);process.exitCode=1;});
