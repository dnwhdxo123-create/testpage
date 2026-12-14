/** Private Google Apps Script. Configure the destination before deployment. */
const INTAKE = {
  tab: '상담 접수',
  retentionDays: 30,
  columns: ['접수번호','전송시간','이름','연락처','관심 교육 분야','교육 목적','개인정보 동의','필수 동의 시각','광고 유입 동의','광고 동의 시각','작성 페이지','유입 사이트','캠페인 정보','보관 만료일','처리 상태']
};
function initializeIntake() {
  const properties=PropertiesService.getScriptProperties();
  const id=properties.getProperty('INTAKE_SPREADSHEET_ID');
  const book=id ? SpreadsheetApp.openById(id) : SpreadsheetApp.create('STACKON 상담 접수');
  if (!id) properties.setProperty('INTAKE_SPREADSHEET_ID',book.getId());
  let sheet = book.getSheetByName(INTAKE.tab);
  if (!sheet) { const first=book.getSheets()[0]; sheet=first && first.getLastRow()===0 ? first.setName(INTAKE.tab) : book.insertSheet(INTAKE.tab); }
  if (sheet.getLastRow() === 0) sheet.appendRow(INTAKE.columns);
  const headers = sheet.getRange(1,1,1,INTAKE.columns.length).getValues()[0];
  if (JSON.stringify(headers) !== JSON.stringify(INTAKE.columns)) throw Error('HEADER_MISMATCH');
  sheet.setFrozenRows(1);
  sheet.getRange(1,1,Math.max(1000,sheet.getMaxRows()),INTAKE.columns.length).setFontFamily('Arial').setFontSize(10);
  sheet.setRowHeight(1,34);
  sheet.getRange('B:B').setNumberFormat('yyyy-mm-dd hh:mm:ss');
  sheet.getRange('N:N').setNumberFormat('yyyy-mm-dd hh:mm:ss');
  sheet.getRange(1,1,1,INTAKE.columns.length).setBackground('#123d51').setFontColor('#ffffff').setFontWeight('bold');
  sheet.getRange('D:D').setNumberFormat('@');
  sheet.setColumnWidth(1,280); sheet.setColumnWidth(2,190); sheet.setColumnWidth(5,220); sheet.getRange('B1').setNote('사이트 문의가 서버에 도착한 시각입니다. 한국시간(Asia/Seoul), 날짜와 시·분·초로 표시합니다.');
  book.setSpreadsheetTimeZone('Asia/Seoul');
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'purgeExpiredIntake')) {
    ScriptApp.newTrigger('purgeExpiredIntake').timeBased().everyHours(1).create();
  }
  console.log('상담 접수 시트: '+book.getUrl());
}
function intakeBook_() {
  const id=PropertiesService.getScriptProperties().getProperty('INTAKE_SPREADSHEET_ID');
  if (!id) throw Error('NOT_CONFIGURED');
  return SpreadsheetApp.openById(id);
}
function doPost(e) {
  let id = '', nonce = '';
  try {
    if (!e || !e.parameter || typeof e.parameter.payload !== 'string' || e.parameter.payload.length > 16000) throw Error('INVALID');
    const input = JSON.parse(e.parameter.payload);
    id = validIntakeId_(input.id);
    nonce = typeof input.nonce === 'string' && /^[a-f0-9-]{36}$/i.test(input.nonce) ? input.nonce : '';
    const clean = validateIntake_(input);
    const lock = LockService.getScriptLock();
    if (!lock.tryLock(10000)) throw Error('BUSY');
    try {
      const sheet = intakeBook_().getSheetByName(INTAKE.tab);
      if (!sheet) throw Error('NOT_CONFIGURED');
      const existing = sheet.getLastRow() > 1 && sheet.getRange(2,1,sheet.getLastRow()-1,1).createTextFinder(id).matchEntireCell(true).findNext();
      if (!existing) {
        const cache = CacheService.getScriptCache();
        const hash = Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, clean.phone));
        if (cache.get('phone:' + hash)) throw Error('RATE_LIMIT');
        const received = new Date();
        const expires = new Date(received.getTime()+INTAKE.retentionDays*86400000);
        const row = [id,received,clean.name,clean.phone,clean.courseLabel,clean.goal,'동의',clean.requiredAt,clean.optionalAds?'동의':'미동의',clean.optionalAdsAt,clean.page,clean.referrer,JSON.stringify(clean.campaign),expires,'접수'];
        sheet.appendRow(row.map(v => typeof v === 'string' ? safeIntakeCell_(v) : v));
        SpreadsheetApp.flush();
        cache.put('phone:' + hash, '1', 30);
      }
      receiptIntake_(id, {ok:true,id});
    } finally { lock.releaseLock(); }
    return respondIntake_(e,{ok:true,id},nonce);
  } catch (error) {
    const code = ['INVALID','CONSENT_REQUIRED','RATE_LIMIT','BUSY','NOT_CONFIGURED'].includes(error.message) ? error.message : 'FAILED';
    if (id) receiptIntake_(id, {ok:false,id,code});
    return respondIntake_(e,{ok:false,id,code},nonce);
  }
}
function doGet(e) {
  const p = (e && e.parameter) || {};
  let result = {ok:false,code:'NOT_FOUND'};
  if (p.action === 'status') {
    try {
      const id = validIntakeId_(p.id);
      const value = CacheService.getScriptCache().get('receipt:' + id);
      result = value ? JSON.parse(value) : {ok:false,id,pending:true};
    } catch (_) { result = {ok:false,code:'INVALID'}; }
  }
  // This endpoint never returns names, phone numbers, messages or spreadsheet rows.
  if (/^stackonReceipt_[a-zA-Z0-9_]{8,80}$/.test(p.callback || '')) {
    return ContentService.createTextOutput(p.callback+'('+JSON.stringify(result)+');').setMimeType(ContentService.MimeType.JAVASCRIPT);
  }
  return jsonIntake_(result);
}
function respondIntake_(e,result,nonce) {
  if (e && e.parameter && e.parameter.transport === 'frame' && nonce) {
    const message=JSON.stringify(Object.assign({type:'stackon-inquiry-receipt',nonce},result)).replace(/</g,'\\u003c');
    return HtmlService.createHtmlOutput('<!doctype html><meta charset="utf-8"><script>window.top.postMessage('+message+',"https://koreaai-sinchon.com");</script>').setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
  }
  return jsonIntake_(result);
}
function validIntakeId_(id) {
  if (typeof id !== 'string' || !/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i.test(id)) throw Error('INVALID');
  return id;
}
function validateIntake_(input) {
  if (input.version !== 1 || !input.consent || input.consent.required !== true) throw Error('CONSENT_REQUIRED');
  if (input.website || !Number.isFinite(input.elapsedMs) || input.elapsedMs < 1200) throw Error('INVALID');
  const d = input.fields || {};
  const text = (value,max) => {
    if (typeof value !== 'string' || value.length > max) throw Error('INVALID');
    return value.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'').trim();
  };
  const courses = {'python-vibe-coding':'파이썬·바이브코딩','fullstack-development':'웹·풀스택 개발','data-analysis':'데이터 분석·AI','cloud-security':'클라우드·정보보안','certification':'IT 자격증','undecided':'아직 정하지 못했습니다'};
  const goals = ['IT 분야 취업','직무 전환','실무 역량 강화','자격증 취득','프로그래밍 입문','취미·일상 활용'];
  const name=text(d.name,40),phone=text(d.phone,20);
  if (!name || !/^[0-9+() -]{9,20}$/.test(phone) || !/^[0-9]{9,15}$/.test(phone.replace(/\D/g,'')) || !courses[d.course] || !goals.includes(d.goal)) throw Error('INVALID');
  if (!/^https:\/\/(www\.)?koreaai-sinchon\.com\/consultation\/$/.test(input.page || '')) throw Error('INVALID');
  const requiredAt=text(input.consent.requiredAt || '',30);
  if (!Number.isFinite(Date.parse(requiredAt))) throw Error('INVALID');
  const optionalAds=input.consent.optionalAds === true;
  const campaign={}; let referrer='',optionalAdsAt='';
  if (optionalAds && input.advertising) {
    const allowed=['utm_source','utm_medium','utm_campaign','utm_content','utm_term','utm_id','campaign_id','adset_id','ad_id','n_campaign','n_ad_group','n_ad'];
    allowed.forEach(k => { if (typeof input.advertising.campaign?.[k] === 'string') campaign[k]=text(input.advertising.campaign[k],200); });
    try { referrer=String(input.advertising.referrer||'').split(/[?#]/)[0].slice(0,500); } catch (_) {}
    optionalAdsAt=text(input.advertising.selectedAt || '',30);
  }
  return {name,phone,courseLabel:courses[d.course],goal:d.goal,requiredAt,optionalAds,optionalAdsAt,page:input.page,referrer,campaign};
}
function safeIntakeCell_(value) { return /^[=+@\-\t\r]/.test(value) ? "'"+value : value; }
function receiptIntake_(id,result) { CacheService.getScriptCache().put('receipt:'+id,JSON.stringify(result),21600); }
function jsonIntake_(value) { return ContentService.createTextOutput(JSON.stringify(value)).setMimeType(ContentService.MimeType.JSON); }
function purgeExpiredIntake() {
  const lock=LockService.getScriptLock(); if (!lock.tryLock(10000)) return;
  try {
    const sheet=intakeBook_().getSheetByName(INTAKE.tab);
    if (!sheet || sheet.getLastRow()<2) return;
    const dates=sheet.getRange(2,14,sheet.getLastRow()-1,1).getValues();
    for (let i=dates.length-1;i>=0;i--) if (dates[i][0] instanceof Date && dates[i][0].getTime()<=Date.now()) sheet.deleteRow(i+2);
  } finally { lock.releaseLock(); }
}
