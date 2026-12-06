// تفاعلات الموقع: قائمة الموبايل، والنماذج التي تجهّز رسالة واتساب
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

function initForms(root = document) {
  root.querySelectorAll('form[data-amal-form]').forEach((form) => {
    if (form.dataset.bound) return;
    form.dataset.bound = '1';
    const status = form.querySelector('.form-status');
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      const data = new FormData(form);
      const val = (k) => (data.get(k) || '').toString().trim();
      const name = val('name');
      const phone = val('phone').replace(/[^\d+]/g, '');
      if (!name || phone.length < 8) {
        if (status) {
          status.textContent = 'اكتب الاسم ورقم موبايل صحيح قبل الإرسال.';
          status.classList.add('is-err');
        }
        (form.querySelector('#f-name') || form).focus?.();
        return;
      }
      const kind = form.dataset.amalForm;
      const head =
        kind === 'booking' ? 'طلب حجز استشارة من الموقع'
        : kind === 'power' ? 'طلب توكيل من الموقع'
        : kind === 'drafting' ? 'طلب صياغة من الموقع'
        : kind === 'consult' ? 'طلب استشارة من الموقع'
        : 'رسالة من الموقع';
      const rows = [head, '----------------'];
      rows.push('الاسم: ' + name);
      rows.push('الموبايل: ' + phone);
      if (val('service')) rows.push('نوع الموضوع: ' + val('service'));
      if (val('governorate')) rows.push('المحافظة: ' + val('governorate'));
      if (val('prefer')) rows.push('طريقة التواصل المفضلة: ' + val('prefer'));
      if (val('message')) rows.push('ملخص الموضوع: ' + val('message'));
      rows.push('----------------');
      rows.push('(أُرسلت من الموقع)');
      const url = 'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(rows.join('\n'));
      window.open(url, '_blank', 'noopener');
      if (status) {
        status.classList.remove('is-err');
        status.textContent = 'تم تجهيز الرسالة في واتساب. اضغط إرسال هناك ليصل الطلب.';
      }
    });
  });
}

function initYear(root = document) {
  const y = root.querySelector('#yr');
  if (y) y.textContent = String(new Date().getFullYear());
}

export function initSite(root = document) {
  initNav(root);
  initForms(root);
  initYear(root);
}

if (typeof document !== 'undefined') {
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => initSite(document));
  } else {
    initSite(document);
  }
}
