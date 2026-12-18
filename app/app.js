/* تطبيق حقّك — النواة: أدوات، تخزين، تنقّل، الرئيسية */
(function () {
  'use strict';

  var OFFICE = {
    name: 'مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية',
    amal: { name: 'الأستاذة أمل يحيى', title: 'محامية بالاستئناف العالي ومجلس الدولة', phone: '01015748999', wa: '201015748999', mail: 'lawyer_amal_yehia@yahoo.com' },
    mohammed: { name: 'الأستاذ محمد علي', title: 'محامٍ بالاستئناف العالي ومجلس الدولة', phone: '01012391555', wa: '201012391555', mail: 'lawyer_mohammed_ali@yahoo.com' },
    address: 'الزهراء، العمرانية الغربية، الجيزة',
    hours: 'مفتوحة ٢٤ ساعة',
    map: 'https://www.google.com/maps/search/?api=1&query=%D8%A7%D9%84%D8%B2%D9%87%D8%B1%D8%A7%D8%A1%D8%8C%20%D8%A7%D9%84%D8%B9%D9%85%D8%B1%D8%A7%D9%86%D9%8A%D8%A9%20%D8%A7%D9%84%D8%BA%D8%B1%D8%A8%D9%8A%D8%A9%D8%8C%20%D8%A7%D9%84%D8%AC%D9%8A%D8%B2%D8%A9',
    youtube: 'https://www.youtube.com/@lawyer_amal_Yehia'
  };
  window.HAQ_OFFICE = OFFICE;

  var AR_D = '٠١٢٣٤٥٦٧٨٩';
  function arNum(v) { return String(v).replace(/[0-9]/g, function (d) { return AR_D[+d]; }); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function norm(s) {
    return String(s || '')
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[^\u0600-\u06FF0-9a-zA-Z\s]/g, ' ')
      .replace(/\s+/g, ' ').trim().toLowerCase();
  }
  function wa(phone, text) { return 'https://wa.me/' + phone + (text ? '?text=' + encodeURIComponent(text) : ''); }
  function tel(phone) { return 'tel:+20' + phone.replace(/^0/, ''); }
  window.HAQ_UTIL = { arNum: arNum, esc: esc, norm: norm, wa: wa, tel: tel };

  /* ---------- تخزين محلي ---------- */
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem('haqqak.' + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem('haqqak.' + k, JSON.stringify(v)); return true; } catch (e) { return false; } },
    del: function (k) { try { localStorage.removeItem('haqqak.' + k); } catch (e) {} }
  };
  window.HAQ_STORE = store;
  function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
  window.HAQ_UID = uid;

  /* ---------- لوحة منبثقة ---------- */
  var sheet = document.getElementById('sheet');
  function openSheet(title, html) {
    document.getElementById('sheet-title').textContent = title;
    document.getElementById('sheet-body').innerHTML = html;
    sheet.hidden = false;
  }
  function closeSheet() { sheet.hidden = true; }
  window.HAQ_SHEET = { open: openSheet, close: closeSheet };
  sheet.addEventListener('click', function (e) { if (e.target === sheet) closeSheet(); });
  document.getElementById('sheet-close').addEventListener('click', closeSheet);

  /* ---------- التثبيت ---------- */
  var deferred = (typeof window.__bip !== 'undefined') ? window.__bip : null;
  var installed = false;
  var installBtn = document.getElementById('install-btn');
  var LABEL_DEFAULT = 'ثبّت التطبيق على شاشتك';
  var LABEL_WAIT = 'بنجهّز التثبيت…';
  var LABEL_MENU = 'التثبيت من قائمة المتصفح';
  function log() {
    try { console.log.apply(console, ['[install]'].concat([].slice.call(arguments))); } catch (e) {}
  }
  function isStandalone() {
    return (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) || window.navigator.standalone === true;
  }
  function isIOS() { return /iphone|ipad|ipod/i.test(navigator.userAgent); }
  function isAndroid() { return /android/i.test(navigator.userAgent); }
  function toast(msg) {
    var d = document.createElement('div');
    d.textContent = msg;
    d.style.cssText = 'position:fixed;bottom:84px;left:50%;transform:translateX(-50%);background:#0a0a0b;color:#e8d39a;padding:9px 16px;border-radius:10px;font-size:13px;z-index:99;border:1px solid rgba(201,164,76,.4);max-width:90%;text-align:center';
    document.body.appendChild(d);
    setTimeout(function () { d.remove(); }, 2600);
  }
  window.HAQ_TOAST = toast;

  function heroBtn() { return document.getElementById('hero-install'); }
  function setLabel(txt) {
    var b = heroBtn();
    if (b) b.textContent = txt;
  }
  function refreshInstallUI() {
    var hideAll = installed || isStandalone();
    var canPrompt = !!deferred;
    var show = !hideAll && (canPrompt || isIOS());
    if (installBtn) installBtn.hidden = !show;
    var hero = heroBtn();
    if (hero) {
      hero.hidden = !show;
      if (show) setLabel(canPrompt ? LABEL_DEFAULT : (isIOS() ? 'إزاي تثبّت على الآيفون' : LABEL_DEFAULT));
    }
  }
  window.HAQ_INSTALL_STATE = function () {
    return { hasPrompt: !!deferred, earlyPrompt: !!window.__bip, standalone: isStandalone(), installed: installed, ios: isIOS(), android: isAndroid(), controlled: !!(navigator.serviceWorker && navigator.serviceWorker.controller) };
  };
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    window.__bip = e;
    log('beforeinstallprompt: وصل');
    refreshInstallUI();
  });
  window.addEventListener('bip-ready', function () {
    if (window.__bip) { deferred = window.__bip; refreshInstallUI(); }
  });
  window.addEventListener('appinstalled', function () {
    installed = true; deferred = null; window.__bip = null;
    log('appinstalled: اتثبت');
    refreshInstallUI();
    toast('تم تثبيت «حقّك» على جهازك');
  });

  function promptNow() {
    var p = deferred;
    deferred = null; window.__bip = null;
    log('prompt(): بنفتح نافذة التثبيت');
    p.prompt();
    p.userChoice.then(function (choice) {
      log('userChoice:', choice && choice.outcome);
      if (choice && choice.outcome === 'accepted') {
        installed = true;
        refreshInstallUI();
        toast('تم تثبيت «حقّك» على جهازك');
      } else {
        refreshInstallUI();
      }
    }).catch(function (err) { log('userChoice error', err && err.message); refreshInstallUI(); });
  }

  function installFlow() {
    if (installed || isStandalone()) { installed = true; refreshInstallUI(); return; }
    if (deferred) { promptNow(); return; }
    if (isIOS()) { iosHelp(); return; }
    // مفيش إشارة لسه: نستنى لحد ٣ ثواني، ولو مجاتش بنقول للمستخدم يثبت من قائمة المتصفح
    setLabel(LABEL_WAIT);
    var waited = 0;
    var timer = setInterval(function () {
      waited += 300;
      if (deferred) { clearInterval(timer); promptNow(); return; }
      if (waited >= 3000) {
        clearInterval(timer);
        setLabel(LABEL_MENU);
        log('beforeinstallprompt: مجاش خلال ٣ ثواني');
      }
    }, 300);
  }
  function iosHelp() {
    openSheet('تثبيت «حقّك» على الآيفون', '<p class="small mut" style="margin:0 0 12px">التثبيت على الآيفون بيتم من متصفح سفاري:</p><ol class="ios-steps"><li>افتح التطبيق في <b>سفاري</b> (مش من جوه فيسبوك أو واتساب).</li><li>اضغط زرار المشاركة في الشريط اللي تحت.</li><li>اختار <b>«إضافة إلى الشاشة الرئيسية»</b> ثم <b>«إضافة»</b>.</li></ol><p class="small mut" style="margin:0">هتلاقي أيقونة «حقّك» على شاشة الموبايل، وتفتح زي التطبيق.</p>');
  }
  if (installBtn) installBtn.addEventListener('click', installFlow);
  window.HAQ_INSTALL = installFlow;
  installed = isStandalone();
  refreshInstallUI();
  window.HAQ_REFRESH_INSTALL = refreshInstallUI;

  /* ---------- تشخيص + إعادة تحميل مرة واحدة بعد ما الـSW يسيطر ---------- */
  function logEnv(tag) {
    log(tag, 'display-mode:', isStandalone() ? 'standalone' : 'browser',
        '| sw.controller:', !!(navigator.serviceWorker && navigator.serviceWorker.controller) ? 'موجود' : 'مش موجود',
        '| beforeinstallprompt:', deferred ? 'وصل' : 'لسه مجاش',
        '| android:', isAndroid(), '| ios:', isIOS());
    if (navigator.getInstalledRelatedApps) {
      navigator.getInstalledRelatedApps().then(function (apps) {
        log('getInstalledRelatedApps:', (apps || []).length);
      }).catch(function (e) { log('getInstalledRelatedApps: مش متاح', e && e.message); });
    } else {
      log('getInstalledRelatedApps: مش مدعوم في المتصفح ده');
    }
  }
  window.HAQ_LOG_ENV = logEnv;

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
      var hadController = !!navigator.serviceWorker.controller;
      navigator.serviceWorker.register('sw.js', { scope: './' }).then(function (reg) {
        log('SW registered. active:', !!reg.active, 'controller:', !!navigator.serviceWorker.controller);
        if (navigator.serviceWorker.controller) return;
        var done = false;
        navigator.serviceWorker.addEventListener('controllerchange', function () {
          if (done) return; done = true;
          log('SW controllerchange: الـSW بقى مسيطر');
          maybeReloadOnce();
        });
        setTimeout(function () { if (!done) { done = true; if (navigator.serviceWorker.controller) maybeReloadOnce(); } }, 3500);
      }).catch(function (e) { log('SW register failed', e && e.message); });
      logEnv(hadController ? 'load (controlled)' : 'load (first)');
    });
  } else {
    log('serviceWorker: مش مدعوم');
  }

  function maybeReloadOnce() {
    if (deferred || installed || isStandalone() || isIOS()) return;
    var key = 'haqqak.installReload';
    try { if (sessionStorage.getItem(key)) return; } catch (e) { return; }
    // نتأكد إن المستخدم لسه مالمسش حاجة ووقت الصفحة قصير
    if (window.__userTouched) return;
    if (performance && performance.now && performance.now() > 12000) return;
    try { sessionStorage.setItem(key, '1'); } catch (e) {}
    log('reload مرة واحدة عشان نجيب إشارة التثبيت');
    setTimeout(function () { location.reload(); }, 600);
  }
  ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
    window.addEventListener(ev, function () { window.__userTouched = true; }, { once: true, passive: true });
  });

  /* ---------- أيقونات ---------- */
  var ICON = {
    consult: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 9 9 0 0 1-3.9-.9L3 21l1.9-4.6A8.4 8.4 0 0 1 12 3a8.4 8.4 0 0 1 9 8.5Z"/></svg>',
    book: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5a2 2 0 0 1 2-2h4v18H6a2 2 0 0 1-2-2Z"/><path d="M14 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4Z"/></svg>',
    law: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18"/><path d="M5 7h14"/><path d="m5 7-3 7h6Z"/><path d="m19 7-3 7h6Z"/><path d="M8 21h8"/></svg>',
    cal: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18"/></svg>',
    note: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8Z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/></svg>',
    play: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m10 8 6 4-6 4Z"/></svg>',
    info: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>',
    price: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12 12 20l-9-9V4h7Z"/><path d="M8 8h.01"/></svg>',
    phone: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 3h4l2 5-2.5 1.5a12 12 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2Z"/></svg>'
  };
  window.HAQ_ICON = ICON;

  /* ---------- الرئيسية ---------- */
  function viewHome() {
    var books = window.HAQ_BOOKS || [];
    var withPrice = books.filter(function (b) { return !b.pending && !b.free; }).length;
    var h = '';
    h += '<section class="hero"><h1>حقّك</h1>' +
      '<p>المكتبة القانونية، والاستشارات، وأدوات المحامي اليومية — في تطبيق واحد على هاتفك.</p>' +
      '<div class="hero-tags"><span class="tag">' + arNum(books.length) + ' كتاب</span><span class="tag">قانون المحاماة</span><span class="tag">أجندة ومحضرين</span><span class="tag">يشتغل أوفلاين</span></div>' +
      '<button class="btn btn-gold btn-sm" id="hero-install" type="button" style="margin-top:14px" onclick="HAQ_INSTALL()">ثبّت التطبيق على شاشتك</button>' +
      '</section>';

    h += '<div class="quick">' +
      qItem('#/consult', ICON.consult, 'استشارة قانونية', 'بالحجز على أرقام المكتب') +
      qItem('#/services', ICON.law, 'الخدمات القانونية', 'خمسة عشر فرع عمل للمكتب') +
      qItem('#/library', ICON.book, 'المكتبة القانونية', arNum(books.length) + ' كتاب بالأسعار') +
      qItem('#/law', ICON.law, 'قانون المحاماة', 'النص الكامل بالبحث') +
      qItem('#/agenda', ICON.cal, 'الأجندة القضائية', 'جلساتك على جهازك') +
      qItem('#/mahdar', ICON.note, 'دفتر المحضرين', 'إعلانات ومحاضر') +
      qItem('#/videos', ICON.play, 'اعرف حقك في دقيقة', 'فيديوهات المكتب') +
      '</div>';

    h += '<div class="h-sec"><h2>المكتب</h2><a href="#/about">من نحن</a></div>' +
      '<div class="card"><p class="card-t">' + esc(OFFICE.name) + '</p>' +
      '<p class="small mut">' + esc(OFFICE.address) + ' · ' + esc(OFFICE.hours) + '</p>' +
      '<div class="btn-row" style="margin-top:10px">' +
      '<a class="btn btn-wa btn-sm" href="' + wa(OFFICE.amal.wa, 'السلام عليكم، عايزة أستشير في موضوع.') + '" target="_blank" rel="noopener">واتساب أ. أمل</a>' +
      '<a class="btn btn-line btn-sm" href="' + wa(OFFICE.mohammed.wa, 'السلام عليكم، عايز أستشير في موضوع.') + '" target="_blank" rel="noopener">واتساب أ. محمد</a>' +
      '<a class="btn btn-line btn-sm" href="#/contact">كل بيانات التواصل</a>' +
      '</div></div>';

    h += '<div class="h-sec"><h2>الأسعار والشراء</h2><a href="#/prices">الطريقة كلها</a></div>' +
      '<div class="card"><p class="small">سعر كل كتاب مكتوب في المكتبة، والطلب على واتساب المكتب — مفيش دفع على التطبيق. ' + arNum(withPrice) + ' كتاب بسعر معلن.</p>' +
      '<div class="btn-row" style="margin-top:10px"><a class="btn btn-gold btn-sm" href="#/library">افتح المكتبة</a><a class="btn btn-line btn-sm" href="#/prices">طريقة الشراء</a></div></div>';

    h += '<p class="form-note center" style="margin-top:16px">تطبيق «حقّك» — مكتب الأستاذة أمل يحيى للمحاماة. المحتوى القانوني للاسترشاد، والاستشارة في واقعة بعينها بتبقى من المكتب.</p>';
    return h;
  }
  function qItem(href, icon, title, sub) {
    return '<a class="q-item" href="' + href + '"><span class="qi">' + icon + '</span><b>' + title + '</b><span>' + sub + '</span></a>';
  }

  /* ---------- التوجيه ---------- */
  var ROUTES = {
    '/home': viewHome,
    '/library': function () { return window.HAQ_VIEW_LIBRARY(); },
    '/prices': function () { return window.HAQ_VIEW_PRICES(); },
    '/consult': function () { return window.HAQ_VIEW_CONSULT(); },
    '/services': function () { return window.HAQ_VIEW_SERVICES(); },
    '/tools': function () { return window.HAQ_VIEW_TOOLS(); },
    '/agenda': function () { return window.HAQ_VIEW_AGENDA(); },
    '/mahdar': function () { return window.HAQ_VIEW_MAHDAR(); },
    '/law': function () { return window.HAQ_VIEW_LAW(); },
    '/videos': function () { return window.HAQ_VIEW_VIDEOS(); },
    '/about': function () { return window.HAQ_VIEW_ABOUT(); },
    '/contact': function () { return window.HAQ_VIEW_CONTACT(); }
  };
  var TAB_OF = { '/home': 'home', '/library': 'library', '/prices': 'library', '/law': 'law', '/tools': 'tools', '/agenda': 'tools', '/mahdar': 'tools', '/consult': 'consult', '/services': 'home', '/videos': 'home', '/about': 'home', '/contact': 'home' };
  var view = document.getElementById('view');

  function route() {
    var hash = location.hash.replace(/^#/, '') || '/home';
    var path = hash.split('?')[0];
    var fn = ROUTES[path] || viewHome;
    view.innerHTML = fn();
    var tab = TAB_OF[path] || 'home';
    Array.prototype.forEach.call(document.querySelectorAll('.tabbar a'), function (a) {
      a.classList.toggle('on', a.getAttribute('data-tab') === tab);
    });
    window.scrollTo(0, 0);
    if (window.HAQ_AFTER && window.HAQ_AFTER[path]) window.HAQ_AFTER[path]();
    if (window.HAQ_REFRESH_INSTALL) window.HAQ_REFRESH_INSTALL();
    document.title = (path === '/home' ? 'حقّك — مكتب الأستاذة أمل يحيى للمحاماة' : ({ '/library': 'المكتبة القانونية', '/prices': 'الأسعار والشراء', '/consult': 'حجز استشارة', '/services': 'الخدمات القانونية', '/tools': 'الأدوات', '/agenda': 'الأجندة القضائية', '/mahdar': 'دفتر المحضرين', '/law': 'قانون المحاماة', '/videos': 'اعرف حقك في دقيقة', '/about': 'من نحن', '/contact': 'تواصل معنا' }[path] || 'حقّك') + ' — حقّك');
  }
  window.HAQ_ROUTE = route;
  window.addEventListener('hashchange', route);
  window.addEventListener('DOMContentLoaded', route);
  if (document.readyState !== 'loading') route();

  /* ---------- العمل أوفلاين ---------- */
  function netState() {
    if (navigator.onLine) return;
    var b = document.createElement('div');
    b.className = 'offline-bar';
    b.textContent = 'مفيش إنترنت — المحتوى اللي اتفتح قبل كده شغال عادي، والبيانات بتتحفظ على جهازك.';
    document.getElementById('app').insertBefore(b, view);
  }
  window.addEventListener('offline', netState);
  if (!navigator.onLine) window.addEventListener('load', netState);
})();
