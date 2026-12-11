// تفاعلات الموقع: قائمة الموبايل، نماذج الطلبات، المكتبة، التثبيت، والعمل دون اتصال.
import { initAuthPages, saveRequest } from './app.js';
import { ADS } from './ads.js';

const WA_NUMBER = '201015748999';

function initNav(root = document) {
  const btn = root.querySelector('.nav-btn');
  const nav = root.querySelector('#site-nav');
  if (!btn || !nav || btn.dataset.bound) return;
  btn.dataset.bound = '1';
  btn.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  nav.addEventListener('click', (e) => {
    if (e.target.closest('a') && window.innerWidth <= 1100) {
      nav.classList.remove('is-open');
      btn.setAttribute('aria-expanded', 'false');
    }
  });
}

const digits = (s) => String(s || '').replace(/[^\d]/g, '');

function normalizePhone(raw) {
  let d = digits(raw);
  if (d.startsWith('0020')) d = d.slice(4);
  else if (d.startsWith('20') && d.length > 10) d = d.slice(2);
  if (d.length === 9 && d.startsWith('1')) d = '0' + d;
  return d;
}

function initForms(root = document) {
  root.querySelectorAll('form[data-amal-form]').forEach((form) => {
    if (form.dataset.bound) return;
    form.dataset.bound = '1';
    const status = form.querySelector('.form-status');
    const errBox = form.querySelector('.form-err');
    const isRequest = form.dataset.amalForm === 'request';

    const fail = (field, message) => {
      if (errBox) {
        errBox.textContent = message;
        errBox.hidden = false;
      }
      if (status) {
        status.textContent = '';
        status.classList.remove('is-err');
      }
      form.querySelectorAll('[aria-invalid="true"]').forEach((el) => el.removeAttribute('aria-invalid'));
      if (field) {
        field.setAttribute('aria-invalid', 'true');
        field.focus();
        field.scrollIntoView({ block: 'center', behavior: 'smooth' });
      }
      return false;
    };

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const data = new FormData(form);
      const val = (k) => (data.get(k) || '').toString().trim();
      const name = val('name');
      const phone = normalizePhone(val('phone'));

      if (name.length < 3) return fail(form.querySelector('[name="name"]'), 'اكتب الاسم (٣ أحرف على الأقل).');
      if (!/^01[0125]\d{8}$/.test(phone)) return fail(form.querySelector('[name="phone"]'), 'اكتب رقم موبايل مصري صحيح مثل 01012345678.');
      if (errBox) errBox.hidden = true;

      const rows = [];
      let url;
      let savedNote = '';

      if (isRequest) {
        const title = form.dataset.reqTitle || 'طلب من التطبيق';
        const gov = val('governorate');
        const details = val('details');
        if (!gov) return fail(form.querySelector('[name="governorate"]'), 'اختر المحافظة.');
        const extraSel = form.querySelector('select[name]:not([name="governorate"]), input[name]:not([name="name"]):not([name="phone"])');
        const extraVal = extraSel ? val(extraSel.name) : '';
        if (extraSel && extraSel.hasAttribute('required') && !extraVal) {
          return fail(extraSel, 'اكتب ' + (form.querySelector('label[for="' + extraSel.id + '"]')?.textContent || 'هذا الحقل') + '.');
        }
        if (details.length < 10) return fail(form.querySelector('[name="details"]'), 'اكتب تفاصيل الطلب (١٠ أحرف على الأقل).');

        // تسجيل الطلب في متابعة المكتب (قاعدة البيانات) قبل فتح واتساب
        if (status) { status.classList.remove('is-err'); status.textContent = 'جارٍ تسجيل الطلب…'; }
        const saved = await saveRequest({ name, phone, governorate: gov, type: title, details });
        savedNote = saved.ok
          ? 'تم تسجيل الطلب' + (saved.id ? ' برقم ' + saved.id : '') + ' في متابعة المكتب. '
          : 'تعذّر تسجيل الطلب في المتابعة، لكن نسخة واتساب جاهزة. ';

        rows.push(title);
        rows.push('----------------');
        rows.push('الاسم: ' + name);
        rows.push('الموبايل: ' + phone);
        rows.push('المحافظة: ' + gov);
        if (extraSel && extraVal) {
          const lbl = form.querySelector('label[for="' + extraSel.id + '"]')?.textContent || 'تفاصيل إضافية';
          rows.push(lbl.trim() + ': ' + extraVal);
        }
        rows.push('----------------');
        rows.push('تفاصيل الطلب:');
        rows.push(details);
        rows.push('----------------');
        rows.push('(أُرسل من تطبيق الموقع)');
      } else {
        const kind = form.dataset.amalForm;
        const head =
          kind === 'booking' ? 'طلب حجز استشارة من الموقع'
          : kind === 'power' ? 'طلب توكيل من الموقع'
          : kind === 'drafting' ? 'طلب صياغة من الموقع'
          : kind === 'consult' ? 'طلب استشارة من الموقع'
          : 'رسالة من الموقع';
        rows.push(head, '----------------');
        rows.push('الاسم: ' + name);
        rows.push('الموبايل: ' + phone);
        if (val('service')) rows.push('نوع الموضوع: ' + val('service'));
        if (val('governorate')) rows.push('المحافظة: ' + val('governorate'));
        if (val('prefer')) rows.push('طريقة التواصل المفضلة: ' + val('prefer'));
        if (val('message')) rows.push('ملخص الموضوع: ' + val('message'));
        rows.push('----------------');
        rows.push('(أُرسلت من الموقع)');
      }

      url = 'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(rows.join('\n'));
      const win = window.open(url, '_blank', 'noopener');
      if (!win) window.location.href = url;
      if (status) {
        status.classList.remove('is-err');
        status.textContent = savedNote + 'تم تجهيز نسخة في واتساب: اضغط إرسال هناك لتوصل للمكتب فورًا.';
      }
    });
  });
}

function initLibrary(root = document) {
  const list = root.querySelector('#lib-list');
  if (!list || list.dataset.bound) return;
  list.dataset.bound = '1';
  const input = root.querySelector('#lib-search');
  const chips = [...root.querySelectorAll('#lib-chips .chip')];
  const count = root.querySelector('#lib-count');
  const empty = root.querySelector('#lib-empty');
  const items = [...list.querySelectorAll('.lib-item')];
  let section = '';
  const norm = (s) => (s || '').toString().replace(/[إأآا]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/[\u064B-\u0652]/g, '').toLowerCase();
  const apply = () => {
    const q = norm(input ? input.value.trim() : '');
    let shown = 0;
    items.forEach((it) => {
      const okSection = !section || it.dataset.section === section;
      const okText = !q || norm(it.dataset.text).includes(q);
      const on = okSection && okText;
      it.hidden = !on;
      if (on) shown++;
    });
    if (count) count.textContent = shown ? shown + ' نتيجة' : '';
    if (empty) empty.hidden = shown !== 0;
  };
  if (input) input.addEventListener('input', apply);
  chips.forEach((c) =>
    c.addEventListener('click', () => {
      section = c.dataset.section || '';
      chips.forEach((x) => x.classList.toggle('is-on', x === c));
      apply();
    })
  );
  apply();
}

function initTemplates(root = document) {
  const cats = Array.from(root.querySelectorAll('.tpl-cat'));
  if (!cats.length) return;
  const openOne = (target) => {
    cats.forEach((c) => {
      if (c !== target && c.open) c.open = false;
    });
  };
  cats.forEach((cat) => {
    if (cat.dataset.bound) return;
    cat.dataset.bound = '1';
    cat.addEventListener('toggle', () => {
      if (cat.open) openOne(cat);
    });
  });
}

function initInstall(root = document) {
  const bar = root.querySelector('#install-bar');
  const go = root.querySelector('#install-go');
  const close = root.querySelector('#install-close');
  const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  if (!bar || isStandalone) return;
  if (localStorage.getItem('install-dismissed') === '1') return;

  const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  let deferred = null;

  const show = () => {
    if (bar.hidden === false) return;
    bar.hidden = false;
    // يظهر مرة واحدة لكل جهاز، ويختفي لوحده بعد عشر ثوانٍ.
    try {
      localStorage.setItem('install-dismissed', '1');
    } catch (e) {}
    setTimeout(() => {
      bar.hidden = true;
    }, 10000);
  };

  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferred = e;
    show();
  });

  // iOS لا يطلق beforeinstallprompt: نعرض الشريط بعد تفاعل قصير.
  if (isIOS) setTimeout(show, 4000);
  // أي متصفح لا يطلق الحدث (فايرفوكس مثلًا): نعرض الشريط بتعليمات يدوية.
  else setTimeout(() => { if (!deferred) show(); }, 6000);

  if (close)
    close.addEventListener('click', () => {
      bar.hidden = true;
      localStorage.setItem('install-dismissed', '1');
    });

  if (go)
    go.addEventListener('click', async () => {
      if (deferred) {
        deferred.prompt();
        try {
          await deferred.userChoice;
        } catch (e) {}
        deferred = null;
        bar.hidden = true;
        return;
      }
      alert(
        isIOS
          ? 'للتثبيت على iPhone:\n١) اضغط زر المشاركة في أسفل سفاري.\n٢) اختر «إضافة إلى الشاشة الرئيسية».\n٣) اضغط «إضافة».'
          : 'للتثبيت على أندرويد:\n١) افتح قائمة المتصفح (⋮).\n٢) اختر «تثبيت التطبيق» أو «إضافة إلى الشاشة الرئيسية».'
      );
    });
}

function initAds(root = document) {
  root.querySelectorAll('.ad-slot').forEach((slot) => {
    const body = slot.querySelector('.ad-body');
    const code = ((ADS && ADS[slot.dataset.adSlot]) || '').trim();
    if (!body || !code) return; // يبقى مخفيًا: لا مستطيل فارغ ولا فراغ في التصميم
    const tpl = document.createElement('template');
    tpl.innerHTML = code;
    tpl.content.querySelectorAll('script').forEach((old) => {
      const sc = document.createElement('script');
      Array.from(old.attributes).forEach((at) => sc.setAttribute(at.name, at.value));
      sc.textContent = old.textContent;
      old.replaceWith(sc);
    });
    body.appendChild(tpl.content);
    slot.hidden = false;
  });
}

function initSW() {
  if (!('serviceWorker' in navigator)) return;
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  });
}

function initYear(root = document) {
  const y = root.querySelector('#yr');
  if (y) y.textContent = String(new Date().getFullYear());
}

export function initSite(root = document) {
  initNav(root);
  initAuthPages();
  initAds(root);
  initTemplates(root);
  initForms(root);
  initLibrary(root);
  initInstall(root);
  initYear(root);
}

if (typeof document !== 'undefined') {
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => initSite(document));
  } else {
    initSite(document);
  }
  initSW();
}
