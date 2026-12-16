/* تطبيق حقّك — الأدوات: الأجندة القضائية، دفتر المحضرين، قانون المحاماة */
(function () {
  'use strict';
  var U = window.HAQ_UTIL, S = window.HAQ_STORE, I = window.HAQ_ICON;
  var esc = U.esc, arNum = U.arNum, norm = U.norm;

  /* ================= مركز الأدوات ================= */
  window.HAQ_VIEW_TOOLS = function () {
    var ag = S.get('agenda', []), mh = S.get('mahdar', []);
    return '<div class="h-sec" style="margin-top:4px"><h2>أدوات المحامي</h2></div>' +
      '<a class="tool" href="#/agenda"><span class="tool-i">' + I.cal + '</span><span class="tool-b"><b>الأجندة القضائية</b><span>' + (ag.length ? arNum(ag.length) + ' جلسة محفوظة' : 'سجّل جلساتك: التاريخ والمحكمة ورقم القضية') + '</span></span><span class="tool-go">‹</span></a>' +
      '<a class="tool" href="#/mahdar"><span class="tool-i">' + I.note + '</span><span class="tool-b"><b>دفتر المحضرين</b><span>' + (mh.length ? arNum(mh.length) + ' محضر محفوظ' : 'إعلانات ومحاضر المحضرين والنتيجة') + '</span></span><span class="tool-go">‹</span></a>' +
      '<a class="tool" href="#/law"><span class="tool-i">' + I.law + '</span><span class="tool-b"><b>قانون المحاماة ١٧ لسنة ١٩٨٣</b><span>النص الكامل مع البحث داخل المواد</span></span><span class="tool-go">‹</span></a>' +
      '<div class="note" style="margin-top:14px"><b>البيانات على جهازك:</b> الأجندة ودفتر المحضرين بيتحفظوا في ذاكرة المتصفح على نفس الجهاز، وبيشتغلوا بدون إنترنت. مفيش أي بيانات بتطلع لمكتب أو سيرفر. ولو مسحت بيانات المتصفح، السجلات بتتمسح — خد نسخة احتياطية من زرار «نسخ».</div>';
  };

  /* ================= الأجندة القضائية ================= */
  window.HAQ_VIEW_AGENDA = function () {
    return '<div class="h-sec" style="margin-top:4px"><h2>الأجندة القضائية</h2><a href="#/tools">الأدوات</a></div>' +
      '<div class="card"><p class="card-t" id="ag-form-t">إضافة جلسة</p>' +
      '<form id="agf" novalidate>' +
      '<div class="row2"><label class="field"><span>التاريخ *</span><input id="ag-date" type="date" required></label>' +
      '<label class="field"><span>الوقت</span><input id="ag-time" type="time"></label></div>' +
      '<label class="field"><span>المحكمة / الجهة *</span><input id="ag-court" type="text" placeholder="مثال: محكمة أسرة الجيزة" required></label>' +
      '<div class="row2"><label class="field"><span>رقم القضية</span><input id="ag-case" type="text" inputmode="numeric" placeholder="١٢٣٤ لسنة ٢٠٢٦"></label>' +
      '<label class="field"><span>الخصم / الطرف</span><input id="ag-party" type="text"></label></div>' +
      '<label class="field"><span>ملاحظات</span><textarea id="ag-notes" placeholder="المطلوب في الجلسة، مستندات، شاهد…"></textarea></label>' +
      '<p class="form-note" id="ag-err" style="color:#9a2f2f;margin:0 0 8px" hidden>اكتبي التاريخ والمحكمة على الأقل.</p>' +
      '<div class="btn-row"><button class="btn btn-gold" type="submit" id="ag-save">حفظ الجلسة</button><button class="btn btn-line" type="button" id="ag-cancel" hidden>إلغاء التعديل</button></div>' +
      '</form></div>' +
      '<div class="h-sec"><h2>الجلسات</h2><span class="small mut" id="ag-count"></span></div>' +
      '<div id="ag-list"></div>';
  };
  window.HAQ_AFTER = window.HAQ_AFTER || {};
  window.HAQ_AFTER['/agenda'] = function () {
    var list = document.getElementById('ag-list'), form = document.getElementById('agf');
    var editing = null;
    function today() { var d = new Date(); return d.toISOString().slice(0, 10); }
    function render() {
      var rows = S.get('agenda', []);
      rows.sort(function (a, b) { return (a.date + (a.time || '')).localeCompare(b.date + (b.time || '')); });
      document.getElementById('ag-count').textContent = rows.length ? arNum(rows.length) + ' جلسة' : '';
      if (!rows.length) { list.innerHTML = '<div class="empty">مفيش جلسات محفوظة. أضيفي أول جلسة من الفورم فوق.</div>'; return; }
      var t = today();
      list.innerHTML = rows.map(function (r) {
        var past = r.date < t;
        return '<div class="rec" data-id="' + esc(r.id) + '">' +
          '<div class="rec-h"><b>' + esc(r.court || '—') + '</b><span class="rec-date">' + arNum(r.date) + (r.time ? ' · ' + arNum(r.time) : '') + '</span></div>' +
          '<div class="rec-m">' + (r.case ? '<span>قضية: <b>' + esc(r.case) + '</b></span>' : '') + (r.party ? '<span>الخصم: <b>' + esc(r.party) + '</b></span>' : '') + (past ? '<span style="color:#8a6a22">جلسة سابقة</span>' : '') + '</div>' +
          (r.notes ? '<p class="small mut" style="margin:7px 0 0">' + esc(r.notes) + '</p>' : '') +
          '<div class="rec-x"><button class="mini" type="button" data-act="edit">تعديل</button><button class="mini" type="button" data-act="copy">نسخ</button><button class="mini del" type="button" data-act="del">حذف</button></div></div>';
      }).join('');
    }
    function reset() {
      editing = null; form.reset();
      document.getElementById('ag-form-t').textContent = 'إضافة جلسة';
      document.getElementById('ag-save').textContent = 'حفظ الجلسة';
      document.getElementById('ag-cancel').hidden = true;
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var date = document.getElementById('ag-date').value;
      var court = document.getElementById('ag-court').value.trim();
      var err = document.getElementById('ag-err');
      if (!date || !court) { err.hidden = false; return; }
      err.hidden = true;
      var rec = {
        id: editing || window.HAQ_UID(), date: date,
        time: document.getElementById('ag-time').value,
        court: court,
        case: document.getElementById('ag-case').value.trim(),
        party: document.getElementById('ag-party').value.trim(),
        notes: document.getElementById('ag-notes').value.trim()
      };
      var rows = S.get('agenda', []);
      if (editing) { rows = rows.map(function (r) { return r.id === editing ? rec : r; }); }
      else { rows.push(rec); }
      S.set('agenda', rows); reset(); render();
    });
    document.getElementById('ag-cancel').addEventListener('click', reset);
    list.addEventListener('click', function (e) {
      var btn = e.target.closest('button[data-act]'); if (!btn) return;
      var id = btn.closest('.rec').getAttribute('data-id');
      var rows = S.get('agenda', []);
      var r = rows.filter(function (x) { return x.id === id; })[0]; if (!r) return;
      var act = btn.getAttribute('data-act');
      if (act === 'del') { if (!confirm('تحذف الجلسة دي؟')) return; S.set('agenda', rows.filter(function (x) { return x.id !== id; })); render(); }
      if (act === 'edit') {
        editing = id;
        document.getElementById('ag-date').value = r.date;
        document.getElementById('ag-time').value = r.time || '';
        document.getElementById('ag-court').value = r.court || '';
        document.getElementById('ag-case').value = r.case || '';
        document.getElementById('ag-party').value = r.party || '';
        document.getElementById('ag-notes').value = r.notes || '';
        document.getElementById('ag-form-t').textContent = 'تعديل جلسة';
        document.getElementById('ag-save').textContent = 'حفظ التعديل';
        document.getElementById('ag-cancel').hidden = false;
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
      if (act === 'copy') {
        var txt = 'جلسة: ' + r.date + (r.time ? ' - ' + r.time : '') + '\nالمحكمة: ' + r.court + (r.case ? '\nرقم القضية: ' + r.case : '') + (r.party ? '\nالخصم: ' + r.party : '') + (r.notes ? '\nملاحظات: ' + r.notes : '');
        copy(txt);
      }
    });
    render();
  };
  function copy(txt) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(function () { toast('تم النسخ'); }).catch(function () { fallback(txt); });
    } else { fallback(txt); }
    function fallback(t) {
      var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select();
      try { document.execCommand('copy'); toast('تم النسخ'); } catch (e) { window.prompt('انسخ النص:', t); }
      a.remove();
    }
  }
  function toast(msg) {
    var d = document.createElement('div');
    d.textContent = msg;
    d.style.cssText = 'position:fixed;bottom:84px;left:50%;transform:translateX(-50%);background:#0a0a0b;color:#e8d39a;padding:9px 16px;border-radius:10px;font-size:13px;z-index:99;border:1px solid rgba(201,164,76,.4)';
    document.body.appendChild(d);
    setTimeout(function () { d.remove(); }, 1600);
  }

  /* ================= دفتر المحضرين ================= */
  var RESULTS = ['تم الإعلان', 'تعذر الإعلان', 'مؤجل', 'مطلوب إعادة', 'آخر'];
  window.HAQ_VIEW_MAHDAR = function () {
    return '<div class="h-sec" style="margin-top:4px"><h2>دفتر المحضرين</h2><a href="#/tools">الأدوات</a></div>' +
      '<div class="card"><p class="card-t" id="mh-form-t">تسجيل محضر</p>' +
      '<form id="mhf" novalidate>' +
      '<div class="row2"><label class="field"><span>رقم المحضر</span><input id="mh-no" type="text"></label>' +
      '<label class="field"><span>التاريخ *</span><input id="mh-date" type="date" required></label></div>' +
      '<label class="field"><span>المحضر / الموضوع *</span><input id="mh-subject" type="text" placeholder="مثال: إعلان بصحيفة دعوى" required></label>' +
      '<label class="field"><span>المعلن إليه</span><input id="mh-against" type="text"></label>' +
      '<label class="field"><span>النتيجة</span><select id="mh-result">' + RESULTS.map(function (r) { return '<option>' + esc(r) + '</option>'; }).join('') + '</select></label>' +
      '<label class="field"><span>ملاحظات</span><textarea id="mh-notes" placeholder="اسم المحضر، عنوان الإعلان، أسباب التعذر…"></textarea></label>' +
      '<p class="form-note" id="mh-err" style="color:#9a2f2f;margin:0 0 8px" hidden>اكتبي التاريخ والموضوع على الأقل.</p>' +
      '<div class="btn-row"><button class="btn btn-gold" type="submit" id="mh-save">حفظ المحضر</button><button class="btn btn-line" type="button" id="mh-cancel" hidden>إلغاء التعديل</button></div>' +
      '</form></div>' +
      '<div class="h-sec"><h2>المحاضر</h2><span class="small mut" id="mh-count"></span></div>' +
      '<div id="mh-list"></div>';
  };
  window.HAQ_AFTER['/mahdar'] = function () {
    var list = document.getElementById('mh-list'), form = document.getElementById('mhf'), editing = null;
    function render() {
      var rows = S.get('mahdar', []);
      rows.sort(function (a, b) { return (b.date || '').localeCompare(a.date || ''); });
      document.getElementById('mh-count').textContent = rows.length ? arNum(rows.length) + ' محضر' : '';
      if (!rows.length) { list.innerHTML = '<div class="empty">مفيش محاضر محفوظة. سجّلي أول محضر من الفورم فوق.</div>'; return; }
      list.innerHTML = rows.map(function (r) {
        var color = r.result === 'تم الإعلان' ? '#1f7a4d' : (r.result === 'تعذر الإعلان' ? '#9a2f2f' : '#8a6a22');
        return '<div class="rec" data-id="' + esc(r.id) + '">' +
          '<div class="rec-h"><b>' + esc(r.subject || '—') + '</b><span class="rec-date">' + arNum(r.date || '') + '</span></div>' +
          '<div class="rec-m">' + (r.no ? '<span>رقم: <b>' + esc(r.no) + '</b></span>' : '') + (r.against ? '<span>المعلن إليه: <b>' + esc(r.against) + '</b></span>' : '') + '<span style="color:' + color + '"><b>' + esc(r.result || '') + '</b></span></div>' +
          (r.notes ? '<p class="small mut" style="margin:7px 0 0">' + esc(r.notes) + '</p>' : '') +
          '<div class="rec-x"><button class="mini" type="button" data-act="edit">تعديل</button><button class="mini" type="button" data-act="copy">نسخ</button><button class="mini del" type="button" data-act="del">حذف</button></div></div>';
      }).join('');
    }
    function reset() {
      editing = null; form.reset();
      document.getElementById('mh-form-t').textContent = 'تسجيل محضر';
      document.getElementById('mh-save').textContent = 'حفظ المحضر';
      document.getElementById('mh-cancel').hidden = true;
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var date = document.getElementById('mh-date').value;
      var subject = document.getElementById('mh-subject').value.trim();
      var err = document.getElementById('mh-err');
      if (!date || !subject) { err.hidden = false; return; }
      err.hidden = true;
      var rec = {
        id: editing || window.HAQ_UID(), no: document.getElementById('mh-no').value.trim(), date: date,
        subject: subject, against: document.getElementById('mh-against').value.trim(),
        result: document.getElementById('mh-result').value, notes: document.getElementById('mh-notes').value.trim()
      };
      var rows = S.get('mahdar', []);
      if (editing) { rows = rows.map(function (r) { return r.id === editing ? rec : r; }); } else { rows.push(rec); }
      S.set('mahdar', rows); reset(); render();
    });
    document.getElementById('mh-cancel').addEventListener('click', reset);
    list.addEventListener('click', function (e) {
      var btn = e.target.closest('button[data-act]'); if (!btn) return;
      var id = btn.closest('.rec').getAttribute('data-id');
      var rows = S.get('mahdar', []);
      var r = rows.filter(function (x) { return x.id === id; })[0]; if (!r) return;
      var act = btn.getAttribute('data-act');
      if (act === 'del') { if (!confirm('تحذف المحضر ده؟')) return; S.set('mahdar', rows.filter(function (x) { return x.id !== id; })); render(); }
      if (act === 'edit') {
        editing = id;
        document.getElementById('mh-no').value = r.no || '';
        document.getElementById('mh-date').value = r.date || '';
        document.getElementById('mh-subject').value = r.subject || '';
        document.getElementById('mh-against').value = r.against || '';
        document.getElementById('mh-result').value = r.result || RESULTS[0];
        document.getElementById('mh-notes').value = r.notes || '';
        document.getElementById('mh-form-t').textContent = 'تعديل محضر';
        document.getElementById('mh-save').textContent = 'حفظ التعديل';
        document.getElementById('mh-cancel').hidden = false;
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
      if (act === 'copy') {
        copy('محضر: ' + (r.no || '—') + ' — ' + r.date + '\nالموضوع: ' + r.subject + (r.against ? '\nالمعلن إليه: ' + r.against : '') + '\nالنتيجة: ' + (r.result || '') + (r.notes ? '\nملاحظات: ' + r.notes : ''));
      }
    });
    render();
  };

  /* ================= قانون المحاماة ================= */
  function loadLaw(cb) {
    if (window.HAQ_LAW) { cb(); return; }
    var s = document.createElement('script');
    s.src = 'law.js?v=1';
    s.onload = cb;
    s.onerror = function () { document.getElementById('law-body').innerHTML = '<div class="empty">تعذر تحميل نص القانون. اتأكد من الإنترنت وحاول تاني.</div>'; };
    document.head.appendChild(s);
  }
  window.HAQ_VIEW_LAW = function () {
    return '<div class="h-sec" style="margin-top:4px"><h2>قانون المحاماة</h2><span class="small mut">قانون ١٧ لسنة ١٩٨٣</span></div>' +
      '<div class="lawbar"><input id="law-q" type="search" inputmode="search" placeholder="ابحث برقم المادة أو بكلمة في النص" aria-label="بحث في قانون المحاماة"></div>' +
      '<div class="note"><b>عن النص:</b> قانون المحاماة الصادر بالقانون رقم ١٧ لسنة ١٩٨٣، بآخر تعديل موثق ٨ يوليو ٢٠٢٠. النص هنا مقارن مادة بمادة مع نسخة الجريدة الرسمية (مركز معلومات محكمة النقض)، وكل مادة معاها علامة تحقق. المواد اللي ماقدرناش نطابقها بالكامل متعلَّمة صريح.</div>' +
      '<div id="law-body"><div class="empty">بيتم تحميل نص القانون…</div></div>';
  };
  window.HAQ_AFTER['/law'] = function () {
    var body = document.getElementById('law-body'), q = document.getElementById('law-q');
    loadLaw(function () {
      var L = window.HAQ_LAW || { prom: [], law: [] };
      var all = [];
      L.prom.forEach(function (a) { a.g = 'prom'; all.push(a); });
      L.law.forEach(function (a) { a.g = 'law'; all.push(a); });
      var open = {};
      function label(a) {
        var words = { 1: 'الأولى', 2: 'الثانية', 3: 'الثالثة', 4: 'الرابعة', 5: 'الخامسة', 6: 'السادسة' };
        if (a.g === 'prom') return 'المادة ' + (words[a.n] || a.n);
        return 'مادة ' + arNum(a.n) + (a.suf ? ' ' + a.suf : '');
      }
      function badge(a) {
        if (a.v === 'ok') return '<span class="art-badge">متحققة</span>';
        if (a.v === 'manual') return '<span class="art-badge manual">متحققة — مراجعة يدوية</span>';
        return '<span class="art-badge manual" style="color:#9a2f2f;border-color:rgba(154,47,47,.35);background:rgba(154,47,47,.07)">غير متحققة</span>';
      }
      function render(term) {
        var t = norm(term || '');
        var out = [], shown = 0, lastSec = '';
        all.forEach(function (a, i) {
          var hit = !t;
          if (t) {
            var hay = norm(a.text + ' ' + label(a));
            hit = t.split(' ').every(function (w) { return hay.indexOf(w) > -1; });
          }
          if (!hit) return;
          shown++;
          if (a.g === 'prom' && (i === 0)) out.push('<div class="art-sec">قانون الإصدار</div>');
          if (a.g === 'law' && a === L.law[0]) out.push('<div class="art-sec">القانون المرافق — قانون المحاماة</div>');
          if (a.sec && a.sec !== lastSec) { out.push('<div class="art-sec">' + esc(a.sec) + '</div>'); lastSec = a.sec; }
          var isOpen = t || open[a.g + a.n + a.suf];
          var snip = a.text.length > 110 ? a.text.slice(0, 110) + '…' : a.text;
          out.push('<article class="art' + (isOpen ? '' : ' collapsed') + '" data-k="' + a.g + a.n + a.suf + '">' +
            '<div class="art-h"><span class="art-n">' + label(a) + '</span>' + badge(a) + '</div>' +
            '<p class="art-snip">' + esc(snip) + '</p>' +
            '<div class="art-txt">' + esc(a.text) + '</div>' +
            '<div class="art-act"><button class="mini" type="button" data-copy="' + a.g + a.n + a.suf + '">نسخ نص المادة</button></div></article>');
        });
        body.innerHTML = (t ? '<p class="form-note" style="margin:0 0 8px">عدد المواد المطابقة: ' + arNum(shown) + '</p>' : '') + (out.join('') || '<div class="empty">مفيش مادة مطابقة للبحث.</div>');
      }
      body.addEventListener('click', function (e) {
        var cp = e.target.closest('[data-copy]');
        if (cp) {
          var k = cp.getAttribute('data-copy');
          var a = all.filter(function (x) { return (x.g + x.n + x.suf) === k; })[0];
          if (a) copy(label(a) + '\n' + a.text);
          return;
        }
        var h = e.target.closest('.art-h'); if (!h) return;
        var art = h.parentNode;
        art.classList.toggle('collapsed');
        open[art.getAttribute('data-k')] = !art.classList.contains('collapsed');
      });
      var timer = null;
      q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { render(q.value); }, 180); });
      render('');
    });
  };
})();
