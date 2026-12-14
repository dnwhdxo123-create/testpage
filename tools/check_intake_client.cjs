const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(require('node:path').join(__dirname,'../js/consultation-submit.js'),'utf8');
function run(endpoint='https://script.google.com/macros/s/TEST_ONLY_NOT_DEPLOYED/exec') {
  const timers=new Map(),created=[],head=[],body=[];let seq=0;
  const node=tag=>({tag,children:[],appendChild(c){this.children.push(c);},remove(){this.removed=true;},submit(){this.submitted=true;}});
  const window={};
  const document={querySelector(){return {content:endpoint};},createElement(tag){const n=node(tag);created.push(n);return n;},head:{appendChild(n){head.push(n);}},body:{append(...nodes){body.push(...nodes);}}};
  const ctx={window,document,location:{origin:'https://koreaai-sinchon.com',pathname:'/consultation/'},URL,URLSearchParams,Date,setTimeout(fn,ms){timers.set(++seq,{fn,ms});return seq;},clearTimeout(id){timers.delete(id);}};
  vm.runInNewContext(source,ctx);
  return {window,created,head,body,timers,api:window.StackonIntake,fire(ms){const pair=[...timers].find(([,t])=>t.ms===ms);assert.ok(pair,'missing timer '+ms);timers.delete(pair[0]);pair[1].fn();},callback(){return window[Object.keys(window).find(k=>k.startsWith('stackonReceipt_'))];}};
}
const record={id:'250bfbd1-7611-4477-a798-b37d864391a0',data:{name:'PRIVATE_TEST_NAME',phone:'010-0000-0000'},consent:{required:true,optionalAds:false},advertising:{campaign:{private:'discard'}}};
(async()=>{
  let site=run();let settled=false;
  const result=site.api.submit(record).then(r=>{settled=true;return r;});
  assert.equal(settled,false);assert.ok(site.body[1].submitted);
  const submitted=JSON.parse(site.body[1].children[0].value);
  assert.equal(submitted.advertising,null);assert.equal(submitted.page,'https://koreaai-sinchon.com/consultation/');
  site.fire(1400);assert.ok(site.head[0].src.includes('action=status'));
  assert.ok(!site.head[0].src.includes('010-'));assert.ok(!site.head[0].src.includes('PRIVATE_TEST_NAME'));
  site.callback()({ok:true,id:'wrong-id'});await Promise.resolve();assert.equal(settled,false);
  site.callback()({ok:false,id:record.id,pending:true});site.fire(2000);
  site.callback()({ok:true,id:record.id});assert.equal((await result).id,record.id);
  assert.ok(site.body.every(n=>n.removed));assert.equal(site.timers.size,0);
  site=run();const timeout=site.api.submit(record);site.fire(30000);await assert.rejects(timeout,/UNCONFIRMED/);
  site=run();const failed=site.api.submit(record);site.callback()({ok:false,id:record.id,code:'FAILED'});await assert.rejects(failed,/FAILED/);
  site=run('https://invalid.example/');assert.equal(site.api.enabled,false);await assert.rejects(site.api.submit(record),/NOT_CONFIGURED/);assert.equal(site.created.length,0);
  console.log('PASS: POST body only; no personal data in receipt URL; opt-in attribution; pending and wrong receipts never succeed; confirmed receipt only; timeout/failure; disabled endpoint.');
})().catch(error=>{console.error(error);process.exitCode=1;});
