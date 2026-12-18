// هوية المكتب — تُحفظ على جهاز المستخدم فقط (localStorage) ولا تُرسل لأي سيرفر.
(function () {
  var KEY = 'amal_office_identity';

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return null;
      var o = JSON.parse(raw);
      if (!o || typeof o !== 'object') return null;
      return o;
    } catch (e) { return null; }
  }

  function save(obj) {
    try { localStorage.setItem(KEY, JSON.stringify(obj)); return true; }
    catch (e) { return false; }
  }

  function clear() {
    try { localStorage.removeItem(KEY); } catch (e) {}
  }

  // تصغير الصور قبل الحفظ حتى لا تتجاوز مساحة التخزين
  function readImage(file, maxSide, cb) {
    if (!file || !/^image\//.test(file.type)) { cb(null); return; }
    var fr = new FileReader();
    fr.onload = function () {
      var img = new Image();
      img.onload = function () {
        var w = img.naturalWidth, h = img.naturalHeight;
        var scale = Math.min(1, maxSide / Math.max(w, h));
        var cw = Math.max(1, Math.round(w * scale)), ch = Math.max(1, Math.round(h * scale));
        var c = document.createElement('canvas');
        c.width = cw; c.height = ch;
        var ctx = c.getContext('2d');
        ctx.drawImage(img, 0, 0, cw, ch);
        var isJpg = /jpe?g/.test(file.type);
        try {
          cb(c.toDataURL(isJpg ? 'image/jpeg' : 'image/png', 0.92));
        } catch (e) { cb(null); }
      };
      img.onerror = function () { cb(null); };
      img.src = fr.result;
    };
    fr.onerror = function () { cb(null); };
    fr.readAsDataURL(file);
  }

  function initForm() {
    var form = document.getElementById('identity-form');
    if (!form) return;
    var status = document.getElementById('identity-status');
    var thumbs = document.getElementById('identity-thumbs');
    var current = load() || {};

    ['office', 'title', 'phone'].forEach(function (k) {
      var el = form.elements[k];
      if (el && current[k]) el.value = current[k];
    });

    function say(msg, isErr) {
      if (!status) return;
      status.textContent = msg || '';
      status.classList.toggle('is-err', !!isErr);
    }

    function paintThumbs() {
      if (!thumbs) return;
      thumbs.innerHTML = '';
      [['logo', 'الشعار'], ['sign', 'التوقيع']].forEach(function (pair) {
        var src = (load() || {})[pair[0]];
        if (!src) return;
        var d = document.createElement('div');
        d.className = 'idcard-thumb';
        var im = document.createElement('img');
        im.src = src; im.alt = pair[1];
        var sp = document.createElement('span');
        sp.textContent = pair[1];
        d.appendChild(im); d.appendChild(sp);
        thumbs.appendChild(d);
      });
    }

    paintThumbs();
    if (current.office) say('هوية المكتب محفوظة على جهازك ✓');

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var data = load() || {};
      data.office = (form.elements.office.value || '').trim();
      data.title = (form.elements.title.value || '').trim();
      data.phone = (form.elements.phone.value || '').trim();
      var logoFile = form.elements.logo.files[0];
      var signFile = form.elements.sign.files[0];
      var pending = 0;
      function done() {
        pending--;
        if (pending > 0) return;
        if (!data.office) { say('اكتب اسم المكتب الأول.', true); return; }
        if (save(data)) { paintThumbs(); say('تم حفظ الهوية على جهازك ✓ هتلاقي زر «بهوية المكتب» في كل صيغة.'); form.elements.logo.value = ''; form.elements.sign.value = ''; }
        else say('مساحة التخزين على المتصفح اتملّت. جرّب صور أصغر للشعار والتوقيع.', true);
      }
      if (logoFile) { pending++; readImage(logoFile, 900, function (d) { if (d) data.logo = d; done(); }); }
      if (signFile) { pending++; readImage(signFile, 900, function (d) { if (d) data.sign = d; done(); }); }
      if (!pending) done();
    });

    var clr = document.getElementById('identity-clear');
    if (clr) clr.addEventListener('click', function () {
      clear();
      form.reset();
      paintThumbs();
      say('تم مسح الهوية من جهازك.');
    });
  }

  // إضافة زر «بهوية المكتب» لكل صيغة لها ملف PDF
  function addIdentityButtons() {
    var rows = document.querySelectorAll('.tpl-row');
    for (var i = 0; i < rows.length; i++) {
      var row = rows[i];
      if (row.dataset.idBound) continue;
      row.dataset.idBound = '1';
      var pdf = row.querySelector('a[href$=".pdf"]');
      if (!pdf) continue;
      var dl = row.querySelector('.tpl-dl');
      var nameEl = row.querySelector('.tpl-name');
      var name = nameEl ? nameEl.textContent.trim() : '';
      var a = document.createElement('a');
      a.className = 'tpl-btn tpl-btn-line tpl-btn-id';
      a.href = 'tpl-print.html?f=' + encodeURIComponent(pdf.getAttribute('href')) + '&t=' + encodeURIComponent(name);
      a.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9V4h12v5"/><path d="M6 18H4a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="7" rx="1"/></svg><span>بهوية المكتب</span>';
      a.title = 'يفتح الصيغة بترويسة مكتبك وتوقيعك وتاريخ';
      if (dl) dl.appendChild(a); else row.appendChild(a);
    }
  }

  window.AmalIdentity = { KEY: KEY, load: load, save: save, clear: clear, readImage: readImage };

  function boot() { initForm(); addIdentityButtons(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
