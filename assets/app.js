// الحسابات والطلبات: يتصل بـ Supabase مباشرة من المتصفح بالمفتاح العام فقط.
// كلمة سر المشرف وكلمة سر أي حساب لا تُخزَّن هنا؛ التحقق يتم عند الخدمة نفسها.
const SUPA_URL = 'https://ntnjdrmurkcbngwwlced.supabase.co';
const SUPA_KEY = 'sb_publishable_lmD1-ZZvv-FEcDgn5FKv0A_FndaC6Xw';
const SESSION_KEY = 'amal_session';

export const statuses = ['جديد', 'تحت المراجعة', 'خلص'];

const headers = (token) => {
  const h = { apikey: SUPA_KEY, 'Content-Type': 'application/json' };
  if (token) h.Authorization = 'Bearer ' + token;
  else h.Authorization = 'Bearer ' + SUPA_KEY;
  return h;
};

function readSession() {
  try {
    const s = JSON.parse(localStorage.getItem(SESSION_KEY) || 'null');
    if (!s || !s.access_token) return null;
    return s;
  } catch (e) {
    return null;
  }
}

function writeSession(data) {
  if (!data || !data.access_token) {
    localStorage.removeItem(SESSION_KEY);
    return null;
  }
  const s = {
    access_token: data.access_token,
    refresh_token: data.refresh_token,
    expires_at: Date.now() + (data.expires_in ? data.expires_in * 1000 : 3600000),
    user: data.user ? { id: data.user.id, email: data.user.email } : null,
  };
  localStorage.setItem(SESSION_KEY, JSON.stringify(s));
  return s;
}

export function currentSession() {
  return readSession();
}

export function signOut() {
  localStorage.removeItem(SESSION_KEY);
  location.href = 'index.html';
}

async function authPost(path, body) {
  const r = await fetch(SUPA_URL + '/auth/v1/' + path, { method: 'POST', headers: headers(), body: JSON.stringify(body) });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error_description || data.msg || data.error || 'تعذّر إتمام الطلب.');
  return data;
}

export async function signIn(email, password) {
  const data = await authPost('token?grant_type=password', { email, password });
  return writeSession(data);
}

export async function signUp(email, password, fullName) {
  const data = await authPost('signup', { email, password, data: { full_name: fullName || '' } });
  if (data.access_token) return writeSession(data);
  // إن كان تأكيد البريد مغلقًا نحصل على جلسة فورًا؛ وإلا نسجّل الدخول مباشرة.
  return signIn(email, password);
}

async function ensureSession() {
  const s = readSession();
  if (!s) return null;
  if (s.expires_at - 60000 > Date.now()) return s;
  try {
    const data = await authPost('token?grant_type=refresh_token', { refresh_token: s.refresh_token });
    return writeSession(data);
  } catch (e) {
    localStorage.removeItem(SESSION_KEY);
    return null;
  }
}

async function api(path, { method = 'GET', body, prefer } = {}) {
  const s = await ensureSession();
  const h = headers(s && s.access_token);
  if (prefer) h.Prefer = prefer;
  const r = await fetch(SUPA_URL + '/rest/v1/' + path, { method, headers: h, body: body ? JSON.stringify(body) : undefined });
  const text = await r.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch (e) { data = text; }
  if (!r.ok) {
    const msg = (data && (data.message || data.hint)) || 'تعذّر تنفيذ الطلب.';
    throw new Error(msg);
  }
  return data;
}

export async function myProfile() {
  const s = await ensureSession();
  if (!s) return null;
  const rows = await api('profiles?select=id,email,role&id=eq.' + s.user.id);
  return rows && rows[0] ? rows[0] : null;
}

// يُستدعى من نماذج الطلبات في الموقع. يحاول أولًا باسم الحساب إن كان مسجّلًا،
// ثم يحفظ الطلب كزائر (بدون ربط بحساب) حتى لا يضيع الطلب لو انتهت الجلسة أو رفض الحساب.
export async function saveRequest(payload) {
  const s = await ensureSession();
  const row = {
    name: payload.name,
    phone: payload.phone,
    governorate: payload.governorate || null,
    type: payload.type,
    details: payload.details,
  };
  const post = (token, prefer, body) => {
    const h = headers(token);
    h.Prefer = prefer;
    return fetch(SUPA_URL + '/rest/v1/requests', { method: 'POST', headers: h, body: JSON.stringify(body) });
  };
  if (s && s.user) {
    const r = await post(s.access_token, 'return=representation', { ...row, user_id: s.user.id });
    if (r.ok) {
      const rows = await r.json().catch(() => null);
      return { ok: true, id: rows && rows[0] ? rows[0].id : null, linked: true };
    }
  }
  const r2 = await post(null, 'return=minimal', { ...row, user_id: null });
  if (r2.ok) return { ok: true, id: null, linked: false };
  const text = await r2.text().catch(() => '');
  return { ok: false, error: text.slice(0, 200) };
}

const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fmtDate = (iso) => {
  if (!iso) return '';
  try {
    return new Date(iso).toLocaleString('ar-EG', { dateStyle: 'short', timeStyle: 'short' });
  } catch (e) {
    return iso;
  }
};

function setMsg(el, text, isErr) {
  if (!el) return;
  el.textContent = text || '';
  el.hidden = !text;
  el.classList.toggle('is-err', !!isErr);
}

/* ---------- صفحة الدخول ---------- */
export function initLoginPage() {
  const form = document.querySelector('#auth-form');
  if (!form) return;
  const msg = document.querySelector('#auth-msg');
  const modeBox = document.querySelectorAll('input[name="mode"]');
  const nameWrap = document.querySelector('#name-wrap');
  const syncMode = () => {
    const isSignup = form.querySelector('input[name="mode"]:checked').value === 'signup';
    if (nameWrap) nameWrap.hidden = !isSignup;
  };
  modeBox.forEach((m) => m.addEventListener('change', syncMode));
  syncMode();

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const isSignup = form.querySelector('input[name="mode"]:checked').value === 'signup';
    const email = form.email.value.trim();
    const password = form.password.value;
    const fullName = form.full_name ? form.full_name.value.trim() : '';
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return setMsg(msg, 'اكتب بريدًا إلكترونيًا صحيحًا.', true);
    if (password.length < 6) return setMsg(msg, 'كلمة السر ٦ أحرف على الأقل.', true);
    const btn = form.querySelector('button[type="submit"]');
    if (btn) btn.disabled = true;
    setMsg(msg, 'جارٍ التنفيذ…', false);
    try {
      if (isSignup) await signUp(email, password, fullName);
      else await signIn(email, password);
      const prof = await myProfile();
      setMsg(msg, 'تم الدخول. جارٍ التحويل…', false);
      location.href = prof && prof.role === 'admin' ? 'admin.html' : 'account.html';
    } catch (e) {
      const m = /Invalid login/i.test(e.message) ? 'البريد أو كلمة السر غير صحيحة.'
        : /already registered/i.test(e.message) ? 'البريد مسجّل بالفعل. اختر «دخول» بدل «حساب جديد».'
        : e.message;
      setMsg(msg, m, true);
    } finally {
      if (btn) btn.disabled = false;
    }
  });
}

/* ---------- لوحة العميل ---------- */
export async function initAccountPage() {
  const list = document.querySelector('#acc-list');
  if (!list) return;
  const msg = document.querySelector('#acc-msg');
  const who = document.querySelector('#acc-user');
  const s = await ensureSession();
  if (!s) {
    setMsg(msg, 'سجّل الدخول لعرض طلباتك.', true);
    location.href = 'login.html?next=account.html';
    return;
  }
  if (who) who.textContent = s.user.email || '';
  try {
    const rows = await api('requests?select=id,type,name,status,created_at&order=created_at.desc');
    if (!rows || !rows.length) {
      list.innerHTML = '<p class="muted">لا توجد طلبات بعد.</p>';
    } else {
      list.innerHTML = rows
        .map(
          (r) => `<article class="req-row">
  <div class="req-row-h"><strong>${esc(r.type)}</strong><span class="chip-status st-${esc(String(r.status).replace(/\s+/g,"_"))}">${esc(r.status)}</span></div>
  <p class="req-row-m">رقم الطلب: ${esc(r.id)} · ${esc(fmtDate(r.created_at))}</p>
</article>`
        )
        .join('');
    }
  } catch (e) {
    setMsg(msg, e.message, true);
  }
}

/* ---------- لوحة الإدارة ---------- */
export async function initAdminPage() {
  const panel = document.querySelector('#adm-panel');
  if (!panel) return;
  const msg = document.querySelector('#adm-msg');
  const listEl = document.querySelector('#adm-list');
  const filter = document.querySelector('#adm-filter');
  const search = document.querySelector('#adm-search');
  const s = await ensureSession();
  if (!s) {
    location.href = 'login.html?next=admin.html';
    return;
  }
  let prof;
  try {
    prof = await myProfile();
  } catch (e) {
    setMsg(msg, e.message, true);
    return;
  }
  if (!prof || prof.role !== 'admin') {
    panel.innerHTML = '<p class="muted">هذه الصفحة لحساب المكتب فقط. سجّل الدخول بحساب المشرف.</p>';
    return;
  }
  const who = document.querySelector('#adm-user');
  if (who) who.textContent = prof.email || '';

  let all = [];
  async function load() {
    setMsg(msg, 'جارٍ التحميل…', false);
    try {
      all = await api('requests?select=id,type,name,phone,governorate,details,status,created_at&order=created_at.desc');
      render();
      setMsg(msg, '', false);
    } catch (e) {
      setMsg(msg, e.message, true);
    }
  }
  function render() {
    const f = filter ? filter.value : '';
    const q = (search ? search.value : '').trim();
    const rows = all.filter((r) => (!f || r.status === f) && (!q || (r.name + ' ' + r.phone + ' ' + r.type + ' ' + (r.details || '')).includes(q)));
    if (!rows.length) {
      listEl.innerHTML = '<p class="muted">لا توجد طلبات مطابقة.</p>';
      return;
    }
    listEl.innerHTML = rows
      .map(
        (r) => `<article class="adm-row" data-id="${esc(r.id)}">
  <div class="req-row-h"><strong>#${esc(r.id)} · ${esc(r.type)}</strong><span class="chip-status st-${esc(String(r.status).replace(/\s+/g,"_"))}">${esc(r.status)}</span></div>
  <p class="req-row-m">${esc(r.name)} · <bdi dir="ltr">${esc(r.phone)}</bdi> · ${esc(r.governorate || '')} · ${esc(fmtDate(r.created_at))}</p>
  <p class="adm-det">${esc(r.details || '')}</p>
  <div class="adm-act">${statuses
    .map((st) => `<button type="button" class="btn btn-line btn-sm" data-set="${esc(st)}"${st === r.status ? ' disabled' : ''}>${esc(st)}</button>`)
    .join('')}</div>
</article>`
      )
      .join('');
  }
  if (filter) filter.addEventListener('change', render);
  if (search) search.addEventListener('input', render);
  listEl.addEventListener('click', async (e) => {
    const btn = e.target.closest('button[data-set]');
    if (!btn) return;
    const row = btn.closest('.adm-row');
    const id = row && row.dataset.id;
    if (!id) return;
    btn.disabled = true;
    try {
      await api('requests?id=eq.' + encodeURIComponent(id), { method: 'PATCH', body: { status: btn.dataset.set }, prefer: 'return=minimal' });
      await load();
    } catch (err) {
      setMsg(msg, err.message, true);
      btn.disabled = false;
    }
  });

  const artForm = document.querySelector('#adm-article-form');
  if (artForm) {
    artForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      try {
        await api('articles', { method: 'POST', body: { title: artForm.title.value.trim(), body: artForm.body.value.trim() }, prefer: 'return=minimal' });
        artForm.reset();
        setMsg(msg, 'تم حفظ المقال.', false);
        loadArticles();
      } catch (err) {
        setMsg(msg, err.message, true);
      }
    });
  }
  const vidForm = document.querySelector('#adm-video-form');
  if (vidForm) {
    vidForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      try {
        await api('videos', { method: 'POST', body: { title: vidForm.title.value.trim(), url: vidForm.url.value.trim() }, prefer: 'return=minimal' });
        vidForm.reset();
        setMsg(msg, 'تم حفظ الفيديو.', false);
        loadVideos();
      } catch (err) {
        setMsg(msg, err.message, true);
      }
    });
  }
  async function loadArticles() {
    const box = document.querySelector('#adm-articles');
    if (!box) return;
    try {
      const rows = await api('articles?select=id,title,created_at&order=created_at.desc');
      box.innerHTML = rows.length ? rows.map((r) => `<li>${esc(r.title)} <small>${esc(fmtDate(r.created_at))}</small></li>`).join('') : '<li class="muted">لا مقالات.</li>';
    } catch (e) { box.innerHTML = ''; }
  }
  async function loadVideos() {
    const box = document.querySelector('#adm-videos');
    if (!box) return;
    try {
      const rows = await api('videos?select=id,title,url,created_at&order=created_at.desc');
      box.innerHTML = rows.length ? rows.map((r) => `<li>${esc(r.title)} <small><bdi dir="ltr">${esc(r.url)}</bdi></small></li>`).join('') : '<li class="muted">لا فيديوهات.</li>';
    } catch (e) { box.innerHTML = ''; }
  }
  load();
  loadArticles();
  loadVideos();
}

export function initAuthPages() {
  document.querySelectorAll('[data-signout]').forEach((b) => b.addEventListener('click', signOut));
  initLoginPage();
  if (document.querySelector('#acc-list')) initAccountPage();
  if (document.querySelector('#adm-panel')) initAdminPage();
}
