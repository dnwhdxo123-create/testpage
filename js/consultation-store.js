(() => {
  'use strict';
  const KEY = 'stackon.consultation.draft.v1';
  const TTL = 30 * 24 * 60 * 60 * 1000;
  const fields = ['utm_source','utm_medium','utm_campaign','utm_content','utm_term','utm_id','campaign_id','adset_id','ad_id','n_campaign','n_ad_group','n_ad'];
  function attribution(enabled, selectedAt) {
    if (!enabled) return null;
    const parameters = new URLSearchParams(window.location.search);
    const campaign = {};
    fields.forEach(key => { if (parameters.has(key)) campaign[key] = parameters.get(key).slice(0, 200); });
    let referrer = '';
    try { const url = new URL(document.referrer); referrer = (url.origin + url.pathname).slice(0, 500); } catch {}
    return { campaign, landingPage: window.location.origin + window.location.pathname, referrer, selectedAt };
  }
  function read() {
    try {
      const storage = window.localStorage;
      const raw = storage.getItem(KEY);
      if (!raw) return null;
      const record = JSON.parse(raw);
      if (record.schema !== 1 || typeof record.id !== 'string' || !Number.isFinite(record.expiresAt) || record.expiresAt <= Date.now() || !record.data || record.consent?.required !== true) {
        storage.removeItem(KEY); return null;
      }
      if ('date' in record.data || 'note' in record.data) {
        delete record.data.date; delete record.data.note;
        storage.setItem(KEY, JSON.stringify(record));
      }
      return record;
    } catch {
      try { window.localStorage.removeItem(KEY); } catch {}
      return null;
    }
  }
  function create(data, consent) {
    if (consent.required !== true) throw new Error('CONSENT_REQUIRED');
    const now = Date.now();
    const record = {
      schema: 1,
      id: window.crypto.randomUUID(),
      createdAt: now,
      expiresAt: now + TTL,
      page: window.location.origin + window.location.pathname,
      data: { name:data.name, phone:data.phone, course:data.course, courseLabel:data.courseLabel, goal:data.goal },
      consent: { required:true, requiredAt:new Date(now).toISOString(), optionalAds:consent.optionalAds === true },
      advertising: attribution(consent.optionalAds === true, consent.optionalAdsAt || new Date(now).toISOString())
    };
    return record;
  }
  function save(data, consent) {
    const record = create(data, consent);
    const storage = window.localStorage;
    const serialized = JSON.stringify(record);
    storage.setItem(KEY, serialized);
    if (storage.getItem(KEY) !== serialized) throw new Error('SAVE_FAILED');
    return record;
  }
  function clear() { window.localStorage.removeItem(KEY); }
  window.StackonDrafts = Object.freeze({ read, create, save, clear, retentionMs:TTL });
})();
