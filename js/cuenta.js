'use strict';
/* ---------- tu cuenta (Google): lo guardado y los ajustes, en todos tus dispositivos; y enlaces cortos ----------
   Sin servidor propio: Google Identity Services da la identidad (con el botón de Google), Firebase Authentication (por su
   API REST) la sesión, y Cloud Firestore (también por REST) guarda lo de cada quien en usuarios/{uid}/datos/{parte} y los
   enlaces cortos en enlaces/{id}. Las reglas de Firestore dejan leer y cambiar los datos solo a su dueño; los enlaces,
   abrirlos a cualquiera y crearlos solo a quien inició sesión. Los valores de FB identifican el proyecto (no son secretos).
   Iniciar sesión solo se puede en la dirección de la app (es la que está autorizada en Google). */
const FB = {"apiKey": "AIzaSyCF-HuN5Ak3MKi6h6piMs-xYB0ZMvh3Jq0", "projectId": "conexiones-de-la-biblia", "clientId": "148457932695-vfp5pku99ci6gcl6qk2okt8r82qb6bvo.apps.googleusercontent.com"};
const FB_ON = !!(FB && FB.apiKey && FB.projectId && FB.clientId);
const FB_HERE = FB_ON && (location.origin === new URL(SITE).origin || /^(localhost|127\.0\.0\.1)$/.test(location.hostname));
const ACCT_KEY = 'conexiones-biblia-cuenta', SINC_KEY = 'conexiones-biblia-sincronizacion', LINK_KEY = 'conexiones-biblia-enlaces';
let acct = null, idTok = '', idExp = 0, delStop = false;   /* delStop: mientras se elimina la cuenta, no se sincroniza */
try { const a = JSON.parse(localStorage.getItem(ACCT_KEY) || 'null'); if (a && typeof a.uid === 'string' && typeof a.rt === 'string') acct = a; } catch (_) { acct = null; }
if (!FB_ON) acct = null;
function acctSave() { try { if (acct) localStorage.setItem(ACCT_KEY, JSON.stringify(acct)); else localStorage.removeItem(ACCT_KEY); } catch (_) { /* sin memoria */ } }
function fbErr(e) {                                    /* el porqué, en pocas palabras */
  const m = String((e && (e.code || e.message)) || e || '');
  if (/Failed to fetch|NetworkError|Load failed|TypeError|network/i.test(m)) return 'no hay conexión.';
  if (/PERMISSION_DENIED|UNAUTHENTICATED|403/.test(m)) return 'Firestore no dio permiso (revisa sus reglas).';
  if (/OPERATION_NOT_ALLOWED/.test(m)) return 'el acceso con Google no está activado en Firebase.';
  if (/INVALID_IDP_RESPONSE|INVALID_ID_TOKEN|audience/i.test(m)) return 'Google no aceptó el inicio de sesión.';
  if (/NOT_FOUND|404/.test(m)) return 'no se encontró la base de datos.';
  if (/RESOURCE_EXHAUSTED|429/.test(m)) return 'se llegó al límite de uso de hoy; se intentará más tarde.';
  if (/INVALID_ARGUMENT|too large|exceeds/i.test(m)) return 'hay demasiados datos para guardarlos juntos.';
  return 'intenta de nuevo más tarde.';
}
async function fbJson(url, init) {
  const r = await fetch(url, init);
  let j = null; try { j = await r.json(); } catch (_) { j = null; }
  if (!r.ok) {
    const er = j && j.error, e = new Error((er && (er.message || er.status)) || ('HTTP ' + r.status));
    e.status = r.status; e.code = (er && (er.status || er.message)) || ''; throw e;
  }
  return j || {};
}
/* el token de Firebase para Firestore (dura una hora; se renueva con el de renovación de la sesión) */
async function fbToken() {
  if (!acct) throw new Error('SIN_SESION');
  if (idTok && Date.now() < idExp) return idTok;
  const a = acct;
  let j;
  try {
    j = await fbJson('https://securetoken.googleapis.com/v1/token?key=' + encodeURIComponent(FB.apiKey), {
      method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: 'grant_type=refresh_token&refresh_token=' + encodeURIComponent(a.rt) });
  } catch (e) {
    if (/TOKEN_EXPIRED|INVALID_REFRESH_TOKEN|USER_DISABLED|USER_NOT_FOUND|MISSING_REFRESH_TOKEN|INVALID_GRANT/.test(e.message) && acct === a) acctBye(true);
    throw e;
  }
  if (acct !== a) throw new Error('SIN_SESION');
  idTok = j.id_token; idExp = Date.now() + (Math.max(120, +j.expires_in || 3600) - 60) * 1000;
  if (j.refresh_token && j.refresh_token !== a.rt) { a.rt = j.refresh_token; acctSave(); }
  return idTok;
}
const FS_URL = () => 'https://firestore.googleapis.com/v1/projects/' + encodeURIComponent(FB.projectId) + '/databases/(default)/documents';
async function fsCall(method, path, body, auth, again) {
  const h = {};
  if (body) h['Content-Type'] = 'application/json';
  if (auth) h.Authorization = 'Bearer ' + await fbToken();
  try {
    return await fbJson(FS_URL() + path + (path.indexOf('?') < 0 ? '?' : '&') + 'key=' + encodeURIComponent(FB.apiKey),
      { method, headers: h, body: body ? JSON.stringify(body) : undefined, cache: 'no-store' });
  } catch (e) {
    if (auth && e.status === 401 && !again && acct) { idTok = ''; idExp = 0; return fsCall(method, path, body, auth, true); }   /* el token ya no vale: uno nuevo */
    throw e;
  }
}

/* ---- iniciar sesión: el botón de Google (con FedCM donde el navegador lo tiene: también en la app instalada) ---- */
let gisP = null, gisReady = false, acctReauth = null;   /* acctReauth: quién recibe la respuesta de Google (al confirmar antes de eliminar la cuenta) */
function gisLoad() {
  if (!gisP) {
    gisP = new Promise((ok, ko) => {
      if (window.google && google.accounts && google.accounts.id) { ok(); return; }
      const sc = document.createElement('script');
      sc.src = 'https://accounts.google.com/gsi/client'; sc.async = true;
      sc.onload = () => (window.google && google.accounts && google.accounts.id ? ok() : ko(new Error('gis')));
      sc.onerror = () => ko(new Error('gis'));
      document.head.append(sc);
    }).catch((e) => { gisP = null; throw e; });
  }
  return gisP;
}
function gisInit() {
  if (gisReady) return;
  google.accounts.id.initialize({ client_id: FB.clientId, callback: (r) => (acctReauth ? acctReauth(r) : acctCred(r)), ux_mode: 'popup', use_fedcm_for_button: true,
    itp_support: true, auto_select: false, cancel_on_tap_outside: true, context: 'signin' });
  gisReady = true;
}
function acctButton() {
  const box = $('acGBox');
  box.textContent = ''; box.append(el('p', 'ac-note', 'Cargando el botón de Google…'));
  gisLoad().then(() => {
    if (!$('acctDlg').open || acct) return;
    gisInit();
    box.textContent = '';
    google.accounts.id.renderButton(box, { type: 'standard', theme: 'outline', size: 'large', text: 'continue_with', shape: 'pill',
      logo_alignment: 'left', locale: 'es', width: Math.max(200, Math.min(320, (box.clientWidth || 300) - 8)) });
  }, () => {
    box.textContent = '';
    box.append(el('p', 'ac-note', 'No se pudo cargar el botón de Google. Revisa la conexión (o si algún bloqueador lo impide) y vuelve a abrir esta ventana.'));
  });
}
async function acctCred(resp) {                        /* Google ya dijo quién es: se abre la sesión en Firebase */
  if (acct) return;                                     /* (ya hay sesión: una respuesta tardía no la cambia) */
  acctMsg('Iniciando sesión…');
  try {
    const j = await fbJson('https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key=' + encodeURIComponent(FB.apiKey), {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ postBody: 'id_token=' + encodeURIComponent(resp.credential) + '&providerId=google.com', requestUri: location.href.split('#')[0],
        returnSecureToken: true, returnIdpCredential: true }) });
    if (!j.localId || !j.refreshToken) throw new Error('INVALID_IDP_RESPONSE');
    acct = { uid: j.localId, email: j.email || '', name: j.displayName || j.fullName || j.firstName || '', photo: j.photoUrl || '', rt: j.refreshToken };
    idTok = j.idToken || ''; idExp = Date.now() + (Math.max(120, +j.expiresIn || 3600) - 60) * 1000;
    acctSave(); acctMsg('');
    const asked = $('acctDlg').classList.contains('ask');
    acctUi();
    syncRun();
    if (asked) { acctClose(); toast('Sesión iniciada: ' + (acct.name || acct.email) + '.'); }   /* (se pidió al abrir: a lo que venía) */
  } catch (e) { acctMsg('No se pudo iniciar sesión: ' + fbErr(e), true); }
}
function acctBye(expired) {                            /* lo guardado se queda en el dispositivo */
  acct = null; idTok = ''; idExp = 0; acctSave();
  try { localStorage.removeItem(SINC_KEY); } catch (_) { /* sin memoria */ }
  for (const k of Object.keys(syDirty)) delete syDirty[k];
  clearTimeout(syTimer);
  try { if (window.google && google.accounts && google.accounts.id) google.accounts.id.disableAutoSelect(); } catch (_) { /* sin Google */ }
  syState = { ok: 0, err: '' };
  acctUi();
  if ($('acctDlg').open) acctButton();
  if (expired) toast('Tu sesión terminó: vuelve a iniciarla para seguir sincronizando.');
}

/* ---- sincronizar: cada parte es una lista de entradas (clave → [cuándo cambió, contenido o null si se borró]).
   Se mezcla lo de aquí con lo de la nube, entrada por entrada: gana lo más reciente (también al borrar). La primera vez se juntan
   las dos cosas. Lo de aquí se lee de lo guardado en el dispositivo; se sabe qué cambió comparando con la última vez. ---- */
const SY = [
  { c: 'notas', k: MK_KEY, t: 'map', time: (x) => +x.t || 0 },
  { c: 'estudios', k: ST_KEY, t: 'list', id: (x) => (x && typeof x.id === 'string' ? x.id : null), time: (x) => +x.t || 0 },
  { c: 'memorizar', k: MZ_KEY, t: 'list', id: (x) => (x && x.v != null ? x.v + ':' + x.x + ':' + x.k : null), time: () => 0 },
  { c: 'recientes', k: RECENT_KEY, t: 'whole' },
  { c: 'ajustes', ks: [VER_KEY, WJ_KEY, MZ_CITE, TTS_RATE_KEY, PJ_KEY, PK_KEY, RD_KEY,
    THEME_KEY, SIZE_KEY, TTS_VOICE_KEY, ICO_KEYS.nt, ICO_KEYS.st, NL_KEY, STV_KEY, LVT_KEY, FS_KEY], t: 'keys' }   /* (desde 1.5.0-beta también el tema, la letra, la voz y la vista) */
];
const syDirty = {};                                     /* parte → desde cuándo cambió aquí */
let syTimer = 0, syApplying = false, syBusy = null, syAgain = false, syLast = 0, syState = { ok: 0, err: '' };
function syRaw(k) { try { return localStorage.getItem(k); } catch (_) { return null; } }
function syHash(t) { let h = 0x811c9dc5; for (let i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(36) + '.' + t.length.toString(36); }
function syEntries(d) {                                 /* lo de este dispositivo: clave → contenido (JSON) */
  const m = new Map();
  if (d.t === 'keys') { for (const k of d.ks) { const v = syRaw(k); if (v != null) m.set(k, JSON.stringify(v)); } return m; }
  const raw = syRaw(d.k);
  if (d.t === 'whole') { if (raw != null) m.set('_', JSON.stringify(raw)); return m; }
  let x = null; try { x = JSON.parse(raw || 'null'); } catch (_) { x = null; }
  if (d.t === 'map') { if (x && typeof x === 'object' && !Array.isArray(x)) for (const k of Object.keys(x)) m.set(k, JSON.stringify(x[k])); }
  else if (Array.isArray(x)) for (const it of x) { const id = d.id(it); if (id != null && !m.has(String(id))) m.set(String(id), JSON.stringify(it)); }
  return m;
}
function syOwnTime(d, j) { if (!d.time) return 0; try { return d.time(JSON.parse(j)) || 0; } catch (_) { return 0; } }
function syShadow(uid) {
  let x = null; try { x = JSON.parse(syRaw(SINC_KEY) || 'null'); } catch (_) { x = null; }
  return x && x.u === uid && x.s && typeof x.s === 'object' ? x : { u: uid, s: {} };
}
function syShadowSave(sh) { try { localStorage.setItem(SINC_KEY, JSON.stringify(sh)); } catch (_) { /* sin memoria: la próxima vez se vuelve a comparar todo */ } }
function syMerge(d, sh, rem) {
  const loc = syEntries(d), old = sh.s[d.c], first = !old, s0 = old || {}, now = Date.now(), dt = Math.min(now, syDirty[d.c] || now);
  const mine = {};
  for (const [k, j] of loc) {
    const o = s0[k];
    mine[k] = o && o[1] === syHash(j) ? [o[0], j] : [first ? syOwnTime(d, j) || -1 : dt, j];   /* cambió aquí (la primera vez, con su propia fecha si la tiene) */
  }
  for (const k of Object.keys(s0)) if (!loc.has(k)) mine[k] = s0[k][1] === 0 ? [s0[k][0], null] : [dt, null];   /* se borró aquí */
  const R = (rem && rem.e) || {}, out = {}, keys = new Set([...Object.keys(mine), ...Object.keys(R)]);
  let push = false, apply = false;
  for (const k of keys) {
    const a = mine[k] || null, b0 = R[k], b = Array.isArray(b0) && typeof b0[0] === 'number' && (b0[1] === null || typeof b0[1] === 'string') ? b0 : null;
    /* gana lo más reciente; empatados, la primera vez lo de la nube (lo de un dispositivo nuevo suele ser lo de fábrica) y después
       el mismo en todos (para que no se queden cambiando uno por otro) */
    const w = !b ? a : !a ? b : b[0] !== a[0] ? (b[0] > a[0] ? b : a) : first || (b[1] || '') > (a[1] || '') ? b : a;
    if (!w) continue;
    out[k] = [w[0], w[1]];
    if (!b || b[0] !== w[0] || b[1] !== w[1]) push = true;
    if ((a ? a[1] : null) !== w[1]) apply = true;
  }
  const cut = now - 180 * 864e5;                        /* lo borrado se recuerda medio año (para borrarlo también en los demás) */
  for (const k of Object.keys(out)) if (out[k][1] === null && out[k][0] < cut) { delete out[k]; push = true; }
  if (!rem && !Object.keys(out).length) push = false;
  return { out, push, apply };
}
function syApply(d, out) {                              /* lo que ganó de la nube, aquí */
  syApplying = true;
  try {
    const val = (k) => (out[k] && out[k][1] != null ? JSON.parse(out[k][1]) : null);
    if (d.t === 'keys') {
      for (const k of d.ks) {
        const v = val(k);
        if (v === syRaw(k)) continue;
        if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, String(v));
        if (k === WJ_KEY) applyWj(v !== '0', false);   /* lo demás vale desde la próxima vez que se abra */
      }
      syApplyLook();
    } else if (d.t === 'whole') {
      const v = val('_');
      if (v == null) localStorage.removeItem(d.k); else localStorage.setItem(d.k, String(v));
      if (d.k === RECENT_KEY) recentMem = null;
    } else {
      let v;
      if (d.t === 'map') { v = {}; for (const k of Object.keys(out)) if (out[k][1] != null) v[k] = JSON.parse(out[k][1]); }
      else {
        let cur = null; try { cur = JSON.parse(syRaw(d.k) || 'null'); } catch (_) { cur = null; }
        const pos = new Map();
        (Array.isArray(cur) ? cur : []).forEach((x, i) => { const id = d.id(x); if (id != null && !pos.has(String(id))) pos.set(String(id), i); });
        const at = (k) => (pos.has(k) ? pos.get(k) : 1e9 + out[k][0]);   /* lo nuevo, al final y en el orden en que llegó */
        v = Object.keys(out).filter((k) => out[k][1] != null).sort((a, b) => at(a) - at(b)).map((k) => JSON.parse(out[k][1]));
      }
      localStorage.setItem(d.k, JSON.stringify(v));
      window.dispatchEvent(new StorageEvent('storage', { key: d.k }));   /* lo vuelven a leer y lo redibujan (como desde otra pestaña) */
    }
  } catch (_) { /* sin memoria */ } finally { syApplying = false; }
}
/* los ajustes que llegaron de la nube se ven de una vez (tema, letra, íconos, renglón, voz); la vista de Estudio, en el próximo dibujo */
function syApplyLook() {
  try {
    if (document.documentElement.dataset.theme !== ({ claro: 'light', oscuro: 'dark' })[savedTheme()]) applyTheme(savedTheme(), false);
    if ((document.documentElement.dataset.tam || 'm') !== savedSize()) applySize(savedSize(), false);
    applyIco('nt', icoOn('nt'), false); applyIco('st', icoOn('st'), false); applyNl(nlOn(), false);
    const sv = syRaw(STV_KEY) === 'all' ? 'all' : 'tab'; if (sv !== stView) stView = sv;
    const tg = syRaw(LVT_KEY); if (tg === 'con' || tg === 'gr' || tg === 'no' || tg === 'off') lvTabG = tg;
    if (TTS_OK && typeof speechSynthesis !== 'undefined') ttsPickVoice();   /* si esa voz no existe en este dispositivo, la primera en español */
  } catch (_) { /* lo demás vale desde la próxima vez que se abra */ }
}
const syOutShadow = (out) => { const o = {}; for (const k of Object.keys(out)) o[k] = [out[k][0], out[k][1] == null ? 0 : syHash(out[k][1])]; return o; };
const SY_RETRY = /FAILED_PRECONDITION|ALREADY_EXISTS|ABORTED/;
async function syncOnce() {
  const a = acct, uid = a.uid, sh = syShadow(uid);
  for (let round = 0; round < 4; round++) {
    const j = await fsCall('GET', '/usuarios/' + encodeURIComponent(uid) + '/datos?pageSize=50', null, true);
    if (acct !== a) return;
    const docs = {};
    for (const doc of j.documents || []) {
      let e = {};
      try { const x = JSON.parse((doc.fields && doc.fields.d && doc.fields.d.stringValue) || '{}'); e = x && typeof x.e === 'object' && x.e ? x.e : {}; } catch (_) { e = {}; }
      docs[doc.name.split('/').pop()] = { e, ut: doc.updateTime };
    }
    let again = false;
    for (const d of SY) {
      const r = syMerge(d, sh, docs[d.c]);
      if (r.push) {
        const pre = docs[d.c] ? 'currentDocument.updateTime=' + encodeURIComponent(docs[d.c].ut) : 'currentDocument.exists=false';
        try {
          await fsCall('PATCH', '/usuarios/' + encodeURIComponent(uid) + '/datos/' + d.c + '?' + pre,
            { fields: { d: { stringValue: JSON.stringify({ v: 1, e: r.out }) }, t: { integerValue: String(Date.now()) } } }, true);
        } catch (e) { if (SY_RETRY.test(e.code || '')) { again = true; continue; } throw e; }   /* otro dispositivo escribió antes: se vuelve a leer */
        if (acct !== a) return;
      }
      if (r.apply) syApply(d, r.out);
      sh.s[d.c] = syOutShadow(r.out);
      delete syDirty[d.c];
      syShadowSave(sh);
    }
    if (!again) return;
  }
  throw new Error('ABORTED');
}
function syncRun() {
  if (!FB_HERE || !acct || delStop) return Promise.resolve();
  if (syBusy) { syAgain = true; return syBusy; }
  clearTimeout(syTimer);
  syBusy = syncOnce().then(() => { syState = { ok: Date.now(), err: '' }; }, (e) => { if (acct) syState = { ok: syState.ok, err: fbErr(e) }; })
    .then(() => { syBusy = null; syLast = Date.now(); acctUi(); if (syAgain) { syAgain = false; syTimer = setTimeout(syncRun, 1500); } });
  acctUi();
  return syBusy;
}
function syMark(k) {                                    /* algo de lo que se sincroniza cambió aquí: en unos segundos se sube */
  if (syApplying || !acct || !FB_HERE || delStop) return;
  const d = SY.find((x) => x.k === k || (x.ks && x.ks.includes(k)));
  if (!d) return;
  if (!syDirty[d.c]) syDirty[d.c] = Date.now();
  clearTimeout(syTimer); syTimer = setTimeout(syncRun, 4000);
}

/* ---- enlaces cortos: …/#m=AbC12xy (un versículo de memoria) o …/#e=… (un estudio). Se crean solo con la sesión iniciada; los
   abre cualquiera. El mismo contenido usa siempre el mismo enlace (se recuerda en el dispositivo). ---- */
const LINK_ABC = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789';
function linkId() { const r = crypto.getRandomValues(new Uint8Array(7)); let t = ''; for (const x of r) t += LINK_ABC[x % LINK_ABC.length]; return t; }
function linkMem() { let x = null; try { x = JSON.parse(syRaw(LINK_KEY) || 'null'); } catch (_) { x = null; } return x && typeof x === 'object' && !Array.isArray(x) ? x : {}; }
const linkP = new Map();
function linkMake(kind, data) {
  const key = kind + syHash(data), mem = linkMem();
  if (mem[key]) return Promise.resolve(mem[key]);
  if (!linkP.has(key)) {
    const a = acct;
    linkP.set(key, (async () => {
      for (let i = 0; i < 4; i++) {
        const id = linkId();
        try {
          await fsCall('POST', '/enlaces?documentId=' + id, { fields: { u: { stringValue: a.uid }, t: { stringValue: kind }, d: { stringValue: data } } }, true);
        } catch (e) { if (/ALREADY_EXISTS/.test(e.code || '')) continue; throw e; }
        const m = linkMem(); m[key] = id;
        const ks = Object.keys(m); if (ks.length > 400) delete m[ks[0]];
        try { localStorage.setItem(LINK_KEY, JSON.stringify(m)); } catch (_) { /* sin memoria */ }
        return id;
      }
      throw new Error('ABORTED');
    })().finally(() => linkP.delete(key)));
  }
  return linkP.get(key);
}
/* el enlace corto (o null para usar el largo): si ya existe, enseguida; si no, se espera hasta `wait` ms */
function linkShort(kind, data, wait) {
  if (!FB_HERE || !acct) return Promise.resolve(null);
  const p = linkMake(kind, data).catch(() => null);
  return wait ? Promise.race([p, new Promise((ok) => setTimeout(() => ok(null), wait))]) : p;
}
async function linkOpen() {                             /* al abrir un enlace corto */
  const m = /^#([me])=([A-Za-z0-9]{4,24})$/.exec(location.hash);
  if (!m) return;
  const [, kind, id] = m, back = () => setHash(curHash() || location.pathname + location.search, false);
  if (!FB_ON) { back(); toast('No se pudo abrir el enlace.'); return; }
  toast('Abriendo el enlace…');
  try {
    const j = await fsCall('GET', '/enlaces/' + id, null, false), f = j.fields || {};
    const t = f.t && f.t.stringValue, data = f.d && f.d.stringValue;
    if (t !== kind || !data) throw new Error('NOT_FOUND');
    if (location.hash !== m[0]) return;                 /* ya se fue a otra parte */
    $('toast').hidden = true; clearTimeout(toastTimer);  /* (el «Abriendo el enlace…») */
    if (kind === 'm') mzFromHash(data); else stFromHash(data);
  } catch (e) {
    if (location.hash === m[0]) back();
    toast(/NOT_FOUND|404/.test(e.code || e.message) ? 'Ese enlace no existe (revisa que esté completo).' : 'No se pudo abrir el enlace: ' + fbErr(e));
  }
}

