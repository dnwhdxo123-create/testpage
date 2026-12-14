const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = fs.readFileSync(require('node:path').join(__dirname, '../js/analytics.js'), 'utf8');
const key = 'stackon.analytics.choice.v1';
function run(saved, options = {}) {
  const handlers = {}, scripts = [], cookies = [], memory = new Map(saved ? [[key, saved]] : []);
  const node = name => ({hidden:true, textContent:'', addEventListener(type, fn){handlers[name + ':' + type] = fn;}, focus(){this.focused = true;}});
  const allow = node('allow'), deny = node('deny'), settings = node('settings'), title = node('title'), status = node('status');
  const banner = node('banner');
  banner.querySelector = selector => ({'[data-analytics-allow]':allow, '[data-analytics-deny]':deny}[selector]);
  const document = {
    title:'상담 | STACKON.', referrer:'https://search.example.com/search?email=private@example.com#private',
    getElementById(id){return {'analytics-choice':banner, 'analytics-choice-title':title}[id];},
    querySelector(selector){
      if (selector === '.analytics-status') return status;
      if (selector === 'link[rel="canonical"]') return {href:'https://koreaai-sinchon.com/consultation/'};
      throw new Error('Unexpected DOM access: ' + selector);
    },
    querySelectorAll(selector){assert.equal(selector, '[data-analytics-settings]'); return [settings];},
    createElement(tag){assert.equal(tag, 'script'); return {};},
    head:{appendChild(script){scripts.push(script);}},
    set cookie(value){cookies.push(value);}
  };
  const window = {addEventListener(type, fn){handlers['window:' + type] = fn;}};
  const storage = {getItem(k){if(options.blocked) throw Error('blocked'); return memory.get(k) || null;},setItem(k,v){if(options.blocked) throw Error('blocked'); memory.set(k,v);}};
  vm.runInNewContext(source, {window,document,localStorage:storage,location:{hostname:options.host || 'koreaai-sinchon.com',origin:'https://koreaai-sinchon.com',pathname:'/consultation/',search:'?name=private&phone=01000000000',hash:'#private'},URL,Date});
  return {window,banner,scripts,cookies,memory,handlers,settings,click(name){handlers[name + ':click']();}, commands(){return (window.dataLayer || []).map(args => Array.from(args));}};
}
let site = run();
assert.equal(site.scripts.length,0); assert.equal(site.banner.hidden,false);
site.click('deny'); assert.equal(site.scripts.length,0); assert.equal(site.banner.hidden,true);
assert.equal(JSON.parse(site.memory.get(key)).choice,'denied');
site.click('settings'); assert.equal(site.banner.hidden,false);
site.click('allow'); assert.equal(site.scripts.length,1);
assert.equal(site.scripts[0].src,'https://www.googletagmanager.com/gtag/js?id=G-CCSS8VHRVR');
const events=site.commands().filter(c=>c[0]==='event');
assert.equal(events.length,1); assert.equal(events[0][1],'page_view');
assert.equal(events[0][2].page_location,'https://koreaai-sinchon.com/consultation/');
assert.equal(events[0][2].page_referrer,'https://search.example.com/');
assert.equal(site.commands().find(c=>c[0]==='config')[2].send_page_view,false);
assert.ok(!JSON.stringify(site.commands()).includes('private'));
site.click('allow'); assert.equal(site.scripts.length,1); assert.equal(site.commands().filter(c=>c[0]==='event').length,1);
site.click('settings'); site.click('deny');
assert.equal(site.window['ga-disable-G-CCSS8VHRVR'],true); assert.equal(site.settings.focused,true);
assert.ok(site.cookies.some(c=>c.startsWith('_ga=;max-age=0')));
site=run(JSON.stringify({choice:'granted',at:Date.now()})); assert.equal(site.scripts.length,1);
site=run(JSON.stringify({choice:'denied',at:Date.now()})); assert.equal(site.scripts.length,0); assert.equal(site.banner.hidden,true);
site=run(JSON.stringify({choice:'granted',at:Date.now()-181*86400000})); assert.equal(site.scripts.length,0); assert.equal(site.banner.hidden,false);
site=run('{broken'); assert.equal(site.scripts.length,0);
site=run(null,{blocked:true}); site.click('allow'); assert.equal(site.scripts.length,1);
site=run(JSON.stringify({choice:'granted',at:Date.now()}),{host:'localhost'}); assert.equal(site.scripts.length,0);
site=run(JSON.stringify({choice:'granted',at:Date.now()})); site.memory.set(key,JSON.stringify({choice:'denied',at:Date.now()})); site.handlers['window:storage']({key}); assert.equal(site.window['ga-disable-G-CCSS8VHRVR'],true);
console.log('PASS: opt-in only; rejection/revocation; one page_view; no form/query/referrer payload; ad consent denied; saved/expired/blocked choices; cross-tab updates.');
