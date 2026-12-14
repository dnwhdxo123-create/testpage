/* GA4 page views only. No form fields, draft data, URL queries or fragments. */
(() => {
  'use strict';
  const ID = 'G-CCSS8VHRVR';
  const KEY = 'stackon.analytics.choice.v1';
  const HOST = 'koreaai-sinchon.com';
  const AGE = 180 * 24 * 60 * 60 * 1000;
  const banner = document.getElementById('analytics-choice');
  if (!banner || ![HOST, 'www.' + HOST].includes(location.hostname)) return;
  let active = false;
  let returnFocus = null;
  const status = document.querySelector('.analytics-status');
  function readChoice() {
    try {
      const value = JSON.parse(localStorage.getItem(KEY));
      return value && ['granted', 'denied'].includes(value.choice) && Number.isFinite(value.at) && value.at <= Date.now() && Date.now() - value.at < AGE ? value.choice : null;
    } catch (_) { return null; }
  }
  function storeChoice(choice) {
    try { localStorage.setItem(KEY, JSON.stringify({choice, at:Date.now()})); } catch (_) { /* The choice still applies to this page. */ }
  }
  function safePage() {
    const canonical = document.querySelector('link[rel="canonical"]');
    try {
      const value = new URL(canonical ? canonical.href : location.origin + location.pathname);
      if ([HOST, 'www.' + HOST].includes(value.hostname)) return value.origin + value.pathname;
    } catch (_) {}
    return location.origin + location.pathname;
  }
  function safeReferrer() {
    try { return document.referrer ? new URL(document.referrer).origin + '/' : ''; } catch (_) { return ''; }
  }
  function activate() {
    window['ga-disable-' + ID] = false;
    if (active) {
      window.gtag('consent', 'update', {analytics_storage:'granted'});
      return;
    }
    active = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    const gtag = window.gtag;
    gtag('consent', 'default', {analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    gtag('set', {page_location:safePage(),page_referrer:safeReferrer(),allow_google_signals:false,allow_ad_personalization_signals:false,ads_data_redaction:true});
    gtag('consent', 'update', {analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    gtag('js', new Date());
    gtag('config', ID, {send_page_view:false,allow_google_signals:false,allow_ad_personalization_signals:false,cookie_expires:2592000,cookie_update:false});
    gtag('event', 'page_view', {send_to:ID,page_location:safePage(),page_referrer:safeReferrer(),page_title:document.title.slice(0,200)});
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(script);
  }
  function deactivate() {
    window['ga-disable-' + ID] = true;
    if (active) window.gtag('consent', 'update', {analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    for (const name of ['_ga', '_ga_CCSS8VHRVR']) {
      for (const domain of ['', ';domain=' + location.hostname, ';domain=.' + HOST]) {
        document.cookie = name + '=;max-age=0;path=/' + domain + ';SameSite=Lax;Secure';
      }
    }
  }
  function choose(choice, persist = true) {
    if (persist) storeChoice(choice);
    if (choice === 'granted') activate(); else deactivate();
    banner.hidden = true;
    if (status) status.textContent = choice === 'granted' ? '방문 통계를 허용했습니다.' : '방문 통계 수집을 허용하지 않았습니다.';
    if (returnFocus) { returnFocus.focus(); returnFocus = null; }
  }
  document.querySelectorAll('[data-analytics-settings]').forEach(button => button.addEventListener('click', () => {
    returnFocus = button;
    banner.hidden = false;
    document.getElementById('analytics-choice-title').focus();
  }));
  banner.querySelector('[data-analytics-allow]').addEventListener('click', () => choose('granted'));
  banner.querySelector('[data-analytics-deny]').addEventListener('click', () => choose('denied'));
  window.addEventListener('storage', event => {
    if (event.key !== KEY) return;
    const choice = readChoice();
    if (choice) choose(choice, false);
    else { deactivate(); banner.hidden = false; }
  });
  const saved = readChoice();
  if (saved) choose(saved, false); else { window['ga-disable-' + ID] = true; banner.hidden = false; }
})();
