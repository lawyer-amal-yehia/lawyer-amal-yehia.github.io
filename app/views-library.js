/* تطبيق حقّك — شاشات: المكتبة، الأسعار، الاستشارة، الخدمات، الفيديوهات، من نحن، تواصل */
(function () {
  'use strict';
  var U = window.HAQ_UTIL, O = window.HAQ_OFFICE, S = window.HAQ_STORE;
  var esc = U.esc, arNum = U.arNum, wa = U.wa, tel = U.tel, norm = U.norm;

  function priceHtml(b) {
    if (b.free) return '<span class="price">مجاني</span>';
    if (b.pending) return '<span class="price pend">السعر يُعلن قريبًا</span>';
    return '<span class="price">' + arNum(b.price) + ' <small>ج.م</small></span>';
  }
  function orderMsg(b) {
    var p = b.pending ? 'السعر يُعلن قريبًا' : (b.free ? 'مجاني' : arNum(b.price) + ' جنيه');
    return 'السلام عليكم، عايزة أشتري كتاب «' + b.title + '» من المكتبة القانونية الإلكترونية — ' + p + '. اسمي: … ومحافظتي: …';
  }
  function bookHtml(b) {
    var cover = b.slug === 'fihris-maktaba' ? '' : '<img src="../assets/ebooks/covers/' + esc(b.slug) + '.jpg" alt="" loading="lazy" onerror="this.remove()">';
    return '<article class="book" data-slug="' + esc(b.slug) + '" data-cat="' + esc(b.cat) + '">' +
      '<div class="book-cv"><span>' + esc((b.short || b.title).slice(0, 26)) + '</span>' + cover + '</div>' +
      '<div class="book-b"><div class="book-t">' + esc(b.title) + '</div>' +
      '<div class="book-m">' + esc(b.catName) + (b.pages ? ' · ' + arNum(b.pages) + ' صفحة' : '') + '</div>' +
      '<div class="book-f">' + priceHtml(b) +
      '<div class="btn-row">' +
      '<a class="btn btn-wa btn-sm" href="' + wa(O.amal.wa, orderMsg(b)) + '" target="_blank" rel="noopener">اطلب على واتساب</a>' +
      '<a class="btn btn-line btn-sm" href="../ebook-' + esc(b.slug) + '.html">معاينة</a>' +
      '</div></div></div></article>';
  }

  /* ================= المكتبة ================= */
  window.HAQ_VIEW_LIBRARY = function () {
    var books = window.HAQ_BOOKS || [], cats = window.HAQ_CATS || [];
    var h = '<div class="h-sec" style="margin-top:4px"><h2>المكتبة القانونية</h2><a href="#/prices">طريقة الشراء</a></div>';
    h += '<div class="search"><input id="q" type="search" inputmode="search" placeholder="ابحث باسم الكتاب أو القانون" aria-label="بحث في المكتبة"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg></div>';
    h += '<div class="chips" id="chips"><button class="chip on" data-cat="all" type="button">الكل</button>' +
      cats.map(function (c) { return '<button class="chip" type="button" data-cat="' + esc(c.id) + '">' + esc(c.name) + '</button>'; }).join('') + '</div>';
    h += '<p class="form-note" id="count" style="margin:2px 0 10px"></p>';
    h += '<div id="list">' + books.map(bookHtml).join('') + '</div>';
    h += '<div class="note" style="margin-top:14px"><b>الطلب والدفع:</b> مفيش دفع على التطبيق. بتضغطي «اطلب على واتساب» وتكملي مع المكتب على نفس المحادثة، والمكتب يبعتلك بيانات الدفع والكتاب PDF على واتساب.</div>';
    return h;
  };
  window.HAQ_AFTER = window.HAQ_AFTER || {};
  window.HAQ_AFTER['/library'] = function () {
    var books = window.HAQ_BOOKS || [];
    var q = document.getElementById('q'), list = document.getElementById('list'), count = document.getElementById('count');
    var cat = 'all';
    function apply() {
      var term = norm(q.value);
      var shown = 0;
      Array.prototype.forEach.call(list.querySelectorAll('.book'), function (el) {
        var b = books.filter(function (x) { return x.slug === el.getAttribute('data-slug'); })[0];
        var okCat = cat === 'all' || el.getAttribute('data-cat') === cat;
        var hay = norm([b.title, b.short, b.catName, b.note].join(' '));
        var okQ = !term || term.split(' ').every(function (w) { return hay.indexOf(w) > -1; });
        var ok = okCat && okQ;
        el.style.display = ok ? '' : 'none';
        if (ok) shown++;
      });
      count.textContent = shown ? 'عدد الكتب المعروضة: ' + arNum(shown) : 'مفيش نتائج بالبحث ده.';
    }
    q.addEventListener('input', apply);
    Array.prototype.forEach.call(document.querySelectorAll('#chips .chip'), function (c) {
      c.addEventListener('click', function () {
        Array.prototype.forEach.call(document.querySelectorAll('#chips .chip'), function (x) { x.classList.remove('on'); });
        c.classList.add('on'); cat = c.getAttribute('data-cat'); apply();
      });
    });
    apply();
  };

  /* ================= الأسعار والشراء ================= */
  window.HAQ_VIEW_PRICES = function () {
    var books = window.HAQ_BOOKS || [];
    var rows = books.map(function (b) {
      return '<div class="rec"><div class="rec-h"><b>' + esc(b.short || b.title) + '</b>' + priceHtml(b) + '</div>' +
        '<div class="rec-m"><span>' + esc(b.catName) + '</span>' + (b.pages ? '<span>' + arNum(b.pages) + ' صفحة</span>' : '') + '</div>' +
        '<div class="rec-x"><a class="btn btn-wa btn-sm" href="' + wa(O.amal.wa, orderMsg(b)) + '" target="_blank" rel="noopener">اطلب على واتساب</a>' +
        '<a class="mini" href="../ebook-' + esc(b.slug) + '.html">صفحة الكتاب</a></div></div>';
    }).join('');
    var h = '<div class="h-sec" style="margin-top:4px"><h2>الأسعار والشراء</h2><a href="#/library">المكتبة</a></div>';
    h += '<div class="card"><p class="card-t">إزاي تشتري كتاب</p>' +
      '<p class="small">١ — تختاري الكتاب من المكتبة أو من القايمة تحت وتضغطي «اطلب على واتساب».</p>' +
      '<p class="small">٢ — المكتب يبعتلك بيانات الدفع على نفس المحادثة، وتدفعي بفودافون كاش أو أورانج كاش أو إنستاباي.</p>' +
      '<p class="small">٣ — بعد تأكيد التحويل يوصلك الكتاب PDF كامل على واتساب خلال ٥ إلى ١٠ دقائق.</p>' +
      '<p class="form-note" style="margin-top:8px">بيانات الدفع بتتبعت على واتساب المكتب، ومش منشورة على التطبيق. ومفيش أي دفع من جوه التطبيق.</p></div>';
    h += '<div class="h-sec"><h2>أسعار الكتب</h2><span class="small mut">' + arNum(books.length) + ' كتاب</span></div>' + rows;
    return h;
  };

  /* ================= الاستشارة ================= */
  var TYPES = ['قضايا الأحوال الشخصية والأسرة', 'الطلاق والخلع والتطليق للشقاق', 'النفقات وأجور الحضانة', 'الحضانة والرؤية والاستضافة', 'المواريث وتقسيم التركات', 'القضايا الجنائية والجنح والجنايات', 'القضايا المدنية والتعويضات', 'القضايا التجارية', 'قضايا الشركات والاستثمار', 'قضايا العمل والتأمينات', 'العقود ومراجعتها وصياغتها', 'المنازعات العقارية والإيجارية', 'مجلس الدولة والمنازعات الإدارية', 'التنفيذ على الأحكام', 'التظلمات والشكاوى', 'صياغة عقد أو مذكرة', 'استشارة عامة', 'موضوع آخر'];
  window.HAQ_VIEW_CONSULT = function () {
    var h = '<div class="h-sec" style="margin-top:4px"><h2>حجز استشارة</h2><a href="#/contact">التواصل</a></div>';
    h += '<div class="card"><p class="card-t">الاستشارة بالحجز المسبق</p><p class="small mut">اختاري المحامي المناسب لنوع الموضوع، والحجز على أرقام المكتب الرسمية. مفيش أي مبلغ بيتدفع من التطبيق، والأتعاب بتتحدد قبل بدء الاستشارة.</p>' +
      '<div class="btn-row" style="margin-top:10px">' +
      '<a class="btn btn-wa btn-sm" href="' + wa(O.amal.wa, 'السلام عليكم، عايزة أحجز استشارة قانونية.') + '" target="_blank" rel="noopener">واتساب أ. أمل</a>' +
      '<a class="btn btn-wa btn-sm" href="' + wa(O.mohammed.wa, 'السلام عليكم، عايزة أحجز استشارة قانونية.') + '" target="_blank" rel="noopener">واتساب أ. محمد</a>' +
      '<a class="btn btn-line btn-sm" href="' + tel(O.amal.phone) + '">اتصال ' + arNum(O.amal.phone) + '</a></div></div>';

    h += '<div class="card"><p class="card-t">طلب استشارة</p>' +
      '<form id="cf" novalidate>' +
      '<label class="field"><span>الاسم</span><input id="c-name" type="text" autocomplete="name" required></label>' +
      '<label class="field"><span>رقم الموبايل / واتساب</span><input id="c-phone" type="tel" inputmode="tel" autocomplete="tel" required></label>' +
      '<label class="field"><span>نوع الموضوع</span><select id="c-type">' + TYPES.map(function (t) { return '<option>' + esc(t) + '</option>'; }).join('') + '</select></label>' +
      '<label class="field"><span>ملخص الموضوع</span><textarea id="c-sum" placeholder="اكتبي ملخص قصير، وهل في مستندات؟"></textarea></label>' +
      '<p class="form-note" id="c-err" style="color:#9a2f2f;margin:0 0 8px" hidden>اكتبي الاسم والموبايل وملخص الموضوع.</p>' +
      '<button class="btn btn-gold btn-block" type="submit">أرسل الطلب على واتساب</button>' +
      '<p class="form-note" style="margin-top:8px">الزرار بيفتح واتساب برسالة جاهزة فيها اللي كتبتيه، وأنت اللي بتضغطي إرسال. مفيش حاجة بتتبعت لوحدها.</p>' +
      '</form></div>';

    h += '<div class="note"><b>الخصوصية:</b> اللي بتكتبيه هنا مش بيتحفظ على أي سيرفر، ولا بيخرج من جهازك غير في رسالة الواتساب اللي بتبعتينها بنفسك.</div>';
    return h;
  };
  window.HAQ_AFTER['/consult'] = function () {
    var f = document.getElementById('cf'); if (!f) return;
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = document.getElementById('c-name').value.trim();
      var phone = document.getElementById('c-phone').value.trim();
      var type = document.getElementById('c-type').value;
      var sum = document.getElementById('c-sum').value.trim();
      var err = document.getElementById('c-err');
      if (!name || !phone || !sum) { err.hidden = false; return; }
      err.hidden = true;
      var msg = 'السلام عليكم، طلب استشارة قانونية من تطبيق «حقّك».\nالاسم: ' + name + '\nالموبايل: ' + phone + '\nنوع الموضوع: ' + type + '\nالملخص: ' + sum;
      window.open(wa(O.amal.wa, msg), '_blank', 'noopener');
    });
  };


  /* ================= الخدمات القانونية ================= */
  var SERVICES = [
    ['family', 'قضايا الأحوال الشخصية والأسرة', 'دعاوى الأسرة من النفقة والطلاق والحضانة حتى التنفيذ.'],
    ['divorce', 'الطلاق والخلع والتطليق للشقاق', 'الفرق بين الطرق الثلاث، وأثر كل واحدة على الحقوق.'],
    ['nafaqa', 'النفقات بأنواعها ونفقة الصغار وأجور الحضانة', 'تقدير النفقة، زيادتها أو تخفيضها، وتنفيذ أحكامها.'],
    ['custody', 'الحضانة والرؤية والاستضافة وإسقاط الحضانة', 'مصلحة الصغير أولًا، في الدعوى وفي التنفيذ.'],
    ['inheritance', 'قضايا المواريث والفرائض وتقسيم التركات', 'حصر الإرث، الأنصبة، وقسمة التركة.'],
    ['criminal', 'القضايا الجنائية والجنح والجنايات', 'الدفاع أمام محاكم الجنح والجنايات ومتابعة التحقيقات.'],
    ['civil', 'القضايا المدنية والتعويضات', 'دعاوى التعويض والالتزامات ومنازعات العقود.'],
    ['commercial', 'القضايا التجارية', 'المنازعات التجارية والأوراق التجارية والتحكيم.'],
    ['companies', 'قضايا الشركات والاستثمار', 'تأسيس الشركات، اتفاقيات الشركاء، ونزاعاتهم.'],
    ['labor', 'قضايا العمل والتأمينات', 'دعاوى العمال والمستحقات وعقود العمل.'],
    ['contracts', 'العقود والاتفاقيات ومراجعتها وصياغتها', 'صياغة ومراجعة العقود قبل التوقيع.'],
    ['realestate', 'المنازعات العقارية والإيجارية', 'الإخلاء، الملكية، الشفعة، ومنازعات المقاولات.'],
    ['administrative', 'قضايا مجلس الدولة والمنازعات الإدارية', 'الطعن في القرارات الإدارية ومنازعات التعيين.'],
    ['execution', 'التنفيذ على الأحكام والسندات التنفيذية', 'التنفيذ الجبري وإشكالات التنفيذ.'],
    ['grievances', 'التظلمات والشكاوى القانونية', 'صياغة التظلم ومتابعته وتقييم جدواه.']
  ];
  window.HAQ_VIEW_SERVICES = function () {
    var h = '<div class="h-sec" style="margin-top:4px"><h2>الخدمات القانونية</h2><a href="#/consult">احجز استشارة</a></div>';
    h += '<div class="card"><p class="small mut">خمسة عشر فرع عمل. كل خدمة ليها صفحة كاملة على موقع المكتب فيها المستندات المطلوبة والأخطاء الشائعة.</p></div>';
    h += SERVICES.map(function (s, i) {
      return '<a class="tool" href="../service-' + s[0] + '.html"><span class="tool-i svc-n">' + arNum(i + 1) + '</span>' +
        '<span class="tool-b"><b>' + esc(s[1]) + '</b><span>' + esc(s[2]) + '</span></span><span class="tool-go">‹</span></a>';
    }).join('');
    h += '<div class="card" style="margin-top:14px"><p class="card-t">مش لاقية خدمتك؟</p>' +
      '<p class="small mut">ابعتلي على واتساب المكتب واحنا نوجّهك للفرع الصح.</p>' +
      '<div class="btn-row" style="margin-top:10px"><a class="btn btn-wa btn-sm" href="' + wa(O.amal.wa, 'السلام عليكم، عايزة أعرف الخدمة المناسبة لحالتي.') + '" target="_blank" rel="noopener">واتساب المكتب</a>' +
      '<a class="btn btn-line btn-sm" href="../services.html">صفحة الخدمات الكاملة</a></div></div>';
    return h;
  };

  /* ================= الفيديوهات ================= */
  window.HAQ_VIEW_VIDEOS = function () {
    return '<div class="h-sec" style="margin-top:4px"><h2>اعرف حقك في دقيقة</h2></div>' +
      '<div class="card"><p class="card-t">الخلع ولا الطلاق للضرر؟</p><p class="small mut">شرح الفرق بين الطريقين قبل ما توقّعي — المدة: دقيقتان و٢٩ ثانية.</p>' +
      '<div class="btn-row" style="margin-top:10px"><a class="btn btn-gold btn-sm" href="' + O.youtube + '" target="_blank" rel="noopener">شوف السلسلة على يوتيوب</a><a class="btn btn-line btn-sm" href="../videos.html">فيديوهات المكتب</a></div>' +
      '<p class="form-note" style="margin-top:8px">الفيديو شرح عام، ومش بديل عن استشارة في واقعة بعينها.</p></div>' +
      '<div class="card"><p class="card-t">فيديوهات المكتب على الموقع</p><p class="small mut">كل الفيديوهات وصفحة «اعرف حقك في دقيقة» موجودة على موقع المكتب، وتتفتح من هنا.</p>' +
      '<div class="btn-row" style="margin-top:10px"><a class="btn btn-line btn-sm" href="../minute.html">صفحة «اعرف حقك في دقيقة»</a><a class="btn btn-line btn-sm" href="../videos.html">كل الفيديوهات</a></div></div>';
  };

  /* ================= من نحن ================= */
  window.HAQ_VIEW_ABOUT = function () {
    return '<div class="h-sec" style="margin-top:4px"><h2>من نحن</h2></div>' +
      '<div class="card"><p class="card-t">مكتب يعمل على الملف من أوله إلى آخره</p>' +
      '<p class="small">' + esc(O.name) + '، بفريق من المحامين، يعمل في قضايا الأسرة والجنائية والمدنية والتجارية والمنازعات الإدارية والعقارية، إلى جانب أعمال الصياغة القانونية.</p>' +
      '<p class="small">نبدأ بمراجعة المستندات وتقييم المركز القانوني قبل أي إجراء، وبعدها نضع خطة عمل واضحة: ما نفعله نحن، وما تحتاجه منك، وما يمكن أن يحدث في كل مرحلة.</p>' +
      '<p class="small">نعمل على مستوى الجمهورية: نستقبل القضايا والتوكيلات من جميع المحافظات، ونتابع القضايا أمام مختلف المحاكم المصرية وفق درجات القيد والاختصاص القانوني لكل محامٍ.</p></div>' +
      '<div class="card"><p class="card-t">«المكتب يتحمل أعباء غير القادرين»</p><p class="small mut">هذا هو الشعار الإنساني للمكتب، وهو ما نعمل به في التعامل مع القضايا.</p></div>' +
      '<div class="card"><p class="card-t">فريق المحاماة</p>' +
      '<p class="small"><b>' + esc(O.amal.name) + '</b> — ' + esc(O.amal.title) + '</p>' +
      '<p class="small"><b>' + esc(O.mohammed.name) + '</b> — ' + esc(O.mohammed.title) + '</p>' +
      '<p class="small"><b>الأستاذ ياسين يحيى</b> — محامٍ</p>' +
      '<p class="small"><b>الأستاذ مختار يحيى</b> — محامٍ</p>' +
      '<div class="btn-row" style="margin-top:10px"><a class="btn btn-line btn-sm" href="../about.html">الصفحة الكاملة على الموقع</a></div></div>' +
      '<div class="card"><p class="card-t">سرية التعامل</p><p class="small mut">مستنداتك وبياناتك تُعامل بسرية المهنة، ولا تُشارك خارج نطاق العمل على الملف.</p></div>';
  };

  /* ================= تواصل ================= */
  window.HAQ_VIEW_CONTACT = function () {
    function person(p) {
      return '<div class="card"><p class="card-t">' + esc(p.name) + '</p><p class="small mut">' + esc(p.title) + '</p>' +
        '<p class="small" style="margin-top:6px">واتساب / موبايل: <b>' + arNum(p.phone) + '</b></p>' +
        '<p class="small">البريد: ' + esc(p.mail) + '</p>' +
        '<div class="btn-row" style="margin-top:10px"><a class="btn btn-wa btn-sm" href="' + wa(p.wa, 'السلام عليكم، عايزة أتواصل مع المكتب.') + '" target="_blank" rel="noopener">واتساب</a>' +
        '<a class="btn btn-line btn-sm" href="' + tel(p.phone) + '">اتصال</a>' +
        '<a class="btn btn-line btn-sm" href="mailto:' + esc(p.mail) + '">بريد</a></div></div>';
    }
    return '<div class="h-sec" style="margin-top:4px"><h2>تواصل معنا</h2></div>' +
      person(O.amal) + person(O.mohammed) +
      '<div class="card"><p class="card-t">العنوان والمواعيد</p>' +
      '<p class="small">العنوان: <b>' + esc(O.address) + '</b></p>' +
      '<p class="small">المواعيد: <b>' + esc(O.hours) + '</b></p>' +
      '<p class="small mut">الحجز مسبق على أرقام المكتب.</p>' +
      '<div class="btn-row" style="margin-top:10px"><a class="btn btn-line btn-sm" href="' + O.map + '" target="_blank" rel="noopener">افتح الموقع على الخريطة</a>' +
      '<a class="btn btn-line btn-sm" href="../contact.html">صفحة التواصل الكاملة</a></div></div>' +
      '<div class="note"><b>نطاق العمل:</b> استقبال القضايا والتوكيلات من جميع محافظات مصر، والترافع أمام مختلف المحاكم وفق درجات القيد والاختصاص.</div>';
  };
})();
