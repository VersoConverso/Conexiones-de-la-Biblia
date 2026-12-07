r"""v80: tu cuenta (Google). Lo guardado (notas y marcadores, estudios, versículos de memoria, búsquedas recientes) y los
ajustes, en todos tus dispositivos; y enlaces cortos para compartir un versículo de memoria o un estudio.
Uso: python3 patch_v80.py BASE.html SALIDA.html CONFIG.json   (CONFIG: {"apiKey", "projectId", "clientId"})"""
import json, os, sys
base, out, conf = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(base, encoding='utf-8').read()
C = json.load(open(conf))
assert set(C) == {'apiKey', 'projectId', 'clientId'} and all(isinstance(v, str) and v for v in C.values()), C
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:180])
    s = s.replace(old, new)

rep("""  version: 79, fecha: '4 de diciembre de 2026',""", """  version: 80, fecha: '4 de diciembre de 2026',""")

PERSON = '<svg class="ac-ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="8.5" r="3.6"/><path d="M4.8 19.6c1.2-3.4 4-5.2 7.2-5.2s6 1.8 7.2 5.2"/></svg>'
XI = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'

# ======================= el botón de la cuenta, junto a «Aa» =======================
rep("""          <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra" hidden></div>
        </div>
      </div>""", """          <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra" hidden></div>
        </div>
        <button class="btn acct-b" type="button" id="acctBtn" aria-haspopup="dialog" aria-label="Tu cuenta: iniciar sesión" title="Tu cuenta" hidden>""" + PERSON + """<span class="ac-ini" aria-hidden="true"></span></button>
      </div>""")

# ======================= la ventana de la cuenta =======================
rep("""<dialog class="src rep" id="repDlg" aria-labelledby="repTitle">""", """<dialog class="src rep ac" id="acctDlg" aria-labelledby="acTitle">
  <div class="src-head">
    <h2 id="acTitle">Tu cuenta</h2>
    <button class="src-x" type="button" id="acX" aria-label="Cerrar">""" + XI + """</button>
  </div>
  <div class="src-body">
    <div id="acOut">
      <p>Inicia sesión con tu cuenta de Google para tener tus notas y marcadores, tus estudios, tus versículos de memoria y tus ajustes en todos tus dispositivos, y para compartir con enlaces cortos.</p>
      <div class="ac-gbox" id="acGBox"></div>
      <p class="ac-note" id="acOutNote">Sin iniciar sesión, todo sigue guardado solo en este dispositivo. Lo que guardes en tu cuenta solo lo puedes ver tú.</p>
    </div>
    <div id="acIn" hidden>
      <div class="ac-who"><span class="ac-av" id="acAv" aria-hidden="true"></span><div class="ac-nm"><b id="acName"></b><span id="acMail"></span></div></div>
      <p class="ac-st" id="acSt" role="status"></p>
      <div class="rep-go"><button class="btn" type="button" id="acSync">Sincronizar ahora</button><button class="btn" type="button" id="acBye">Cerrar sesión</button></div>
      <p class="ac-note">Al cerrar sesión, lo guardado se queda también en este dispositivo.</p>
    </div>
    <p class="ac-msg" id="acMsg" role="status"></p>
  </div>
</dialog>
<dialog class="src rep" id="repDlg" aria-labelledby="repTitle">""")

# ======================= estilos =======================
rep(""".rep-go { display: flex; flex-wrap: wrap; gap: 10px; margin: 14px 0 4px; }""", """.rep-go { display: flex; flex-wrap: wrap; gap: 10px; margin: 14px 0 4px; }
.tb-head .acct-b { flex: none; position: relative; width: 40px; height: 40px; padding: 0; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; overflow: hidden; }
.acct-b .ac-ic { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.7; stroke-linecap: round; }
.acct-b .ac-ini { display: none; font: 600 16px/1 var(--font-display); }
.acct-b.in { background: var(--grid); }
.acct-b.in .ac-ic { display: none; }
.acct-b.in .ac-ini { display: inline; }
.acct-b img, .ac-av img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; border-radius: 50%; }
.acct-b.sync::after { content: ''; position: absolute; right: 3px; bottom: 3px; width: 8px; height: 8px; border-radius: 50%; background: var(--accent, #2a6); box-shadow: 0 0 0 2px var(--bg); }
.acct-b.err::after { content: ''; position: absolute; right: 3px; bottom: 3px; width: 8px; height: 8px; border-radius: 50%; background: #c62; box-shadow: 0 0 0 2px var(--bg); }
.ac .ac-gbox { min-height: 48px; display: flex; justify-content: center; align-items: center; margin: 16px 0 8px; }
.ac .ac-note { font-size: 14px; color: var(--muted); }
.ac .ac-msg:empty { display: none; }
.ac .ac-msg { margin-top: 10px; font-size: 15px; }
.ac .ac-msg.err, .ac .ac-st.err { color: var(--err, #b3261e); }
.ac .ac-who { display: flex; align-items: center; gap: 12px; margin: 4px 0 8px; }
.ac .ac-av { position: relative; flex: none; width: 48px; height: 48px; border-radius: 50%; background: var(--grid); display: inline-flex; align-items: center; justify-content: center; font: 600 20px/1 var(--font-display); overflow: hidden; }
.ac .ac-nm { min-width: 0; display: flex; flex-direction: column; }
.ac .ac-nm b { font-weight: 600; }
.ac .ac-nm span { font-size: 14px; color: var(--muted); overflow-wrap: anywhere; }
.ac .ac-st { margin: 6px 0 0; }
@media (max-width: 374px) { .brand { gap: 8px; } .brand-ic { width: 34px; height: 34px; border-radius: 9px; } .brand h1 { font-size: 18px; } }   /* con «Tu cuenta», el nombre cabe en dos renglones */
@media (max-width: 340px) { .brand-ic { display: none; } }
.tb-head.ac-on .verbox #verMenu { right: -96px; }       /* con «Tu cuenta» a la derecha, los menús siguen alineados con la orilla */
.tb-head.ac-on .sizebox #sizeMenu { right: -48px; }""")

# ======================= la cuenta, la sincronización y los enlaces cortos =======================
JS = r"""/* ---------- tu cuenta (Google): lo guardado y los ajustes, en todos tus dispositivos; y enlaces cortos ----------
   Sin servidor propio: Google Identity Services da la identidad (con el botón de Google), Firebase Authentication (por su
   API REST) la sesión, y Cloud Firestore (también por REST) guarda lo de cada quien en usuarios/{uid}/datos/{parte} y los
   enlaces cortos en enlaces/{id}. Las reglas de Firestore dejan leer y cambiar los datos solo a su dueño; los enlaces,
   abrirlos a cualquiera y crearlos solo a quien inició sesión. Los valores de FB identifican el proyecto (no son secretos).
   Iniciar sesión solo se puede en la dirección de la app (es la que está autorizada en Google). */
const FB = __FB__;
const FB_ON = !!(FB && FB.apiKey && FB.projectId && FB.clientId);
const FB_HERE = FB_ON && (location.origin === new URL(SITE).origin || /^(localhost|127\.0\.0\.1)$/.test(location.hostname));
const ACCT_KEY = 'conexiones-biblia-cuenta', SINC_KEY = 'conexiones-biblia-sincronizacion', LINK_KEY = 'conexiones-biblia-enlaces';
let acct = null, idTok = '', idExp = 0;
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
let gisP = null, gisReady = false;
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
function acctButton() {
  const box = $('acGBox');
  box.textContent = ''; box.append(el('p', 'ac-note', 'Cargando el botón de Google…'));
  gisLoad().then(() => {
    if (!$('acctDlg').open || acct) return;
    if (!gisReady) {
      google.accounts.id.initialize({ client_id: FB.clientId, callback: acctCred, ux_mode: 'popup', use_fedcm_for_button: true, itp_support: true,
        auto_select: false, cancel_on_tap_outside: true, context: 'signin' });
      gisReady = true;
    }
    box.textContent = '';
    google.accounts.id.renderButton(box, { type: 'standard', theme: 'outline', size: 'large', text: 'continue_with', shape: 'pill',
      logo_alignment: 'left', locale: 'es', width: Math.max(200, Math.min(320, (box.clientWidth || 300) - 8)) });
  }, () => {
    box.textContent = '';
    box.append(el('p', 'ac-note', 'No se pudo cargar el botón de Google. Revisa la conexión (o si algún bloqueador lo impide) y vuelve a abrir esta ventana.'));
  });
}
async function acctCred(resp) {                        /* Google ya dijo quién es: se abre la sesión en Firebase */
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
    acctUi();
    syncRun();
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
  { c: 'ajustes', ks: [VER_KEY, WJ_KEY, MZ_CITE, TTS_RATE_KEY, PJ_KEY, PK_KEY, RD_KEY], t: 'keys' }   /* (el tamaño de letra y la voz son de cada dispositivo) */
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
  if (!FB_HERE || !acct) return Promise.resolve();
  if (syBusy) { syAgain = true; return syBusy; }
  clearTimeout(syTimer);
  syBusy = syncOnce().then(() => { syState = { ok: Date.now(), err: '' }; }, (e) => { if (acct) syState = { ok: syState.ok, err: fbErr(e) }; })
    .then(() => { syBusy = null; syLast = Date.now(); acctUi(); if (syAgain) { syAgain = false; syTimer = setTimeout(syncRun, 1500); } });
  acctUi();
  return syBusy;
}
function syMark(k) {                                    /* algo de lo que se sincroniza cambió aquí: en unos segundos se sube */
  if (syApplying || !acct || !FB_HERE) return;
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

/* ---- la ventana «Tu cuenta» y el botón de arriba ---- */
function acctMsg(t, err) { const m = $('acMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }
function acctFace(box, big) {                          /* la foto (si la hay) o la inicial */
  box.textContent = '';
  const n = (acct.name || acct.email || '?').trim();
  box.append(document.createTextNode(n ? n[0].toUpperCase() : '?'));
  if (acct.photo && /^https:\/\//.test(acct.photo)) {
    const im = new Image(); im.alt = ''; im.referrerPolicy = 'no-referrer'; im.decoding = 'async';
    im.onerror = () => im.remove(); im.src = acct.photo; box.append(im);
  }
}
function acctUi() {
  const b = $('acctBtn');
  b.hidden = !FB_ON;
  if (!FB_ON) return;
  b.classList.toggle('in', !!acct);
  b.classList.toggle('sync', !!acct && !!syBusy);
  b.classList.toggle('err', !!acct && !syBusy && !!syState.err);
  const ini = b.querySelector('.ac-ini');
  b.querySelectorAll('img').forEach((x) => x.remove());
  if (acct) {
    acctFace(ini, false);
    const im = ini.querySelector('img'); if (im) b.append(im);
    b.setAttribute('aria-label', 'Tu cuenta: ' + (acct.email || acct.name) + (syState.err ? ' (no se pudo sincronizar)' : ''));
  } else { ini.textContent = ''; b.setAttribute('aria-label', 'Tu cuenta: iniciar sesión'); }
  const d = $('acctDlg');
  if (!d.open) return;
  $('acOut').hidden = !!acct; $('acIn').hidden = !acct;
  if (!acct) return;
  acctFace($('acAv'), true);
  $('acName').textContent = acct.name || acct.email; $('acMail').textContent = acct.name ? acct.email : '';
  const st = $('acSt');
  st.classList.toggle('err', !syBusy && !!syState.err);
  st.textContent = syBusy ? 'Sincronizando…' : syState.err ? 'No se pudo sincronizar: ' + syState.err
    : syState.ok ? 'Todo está sincronizado (' + new Date(syState.ok).toLocaleTimeString('es-MX', { hour: 'numeric', minute: '2-digit' }) + ').' : 'Se sincroniza solo al abrir la app y al guardar algo.';
  $('acSync').disabled = !!syBusy;
}
function acctOpen() {
  const d = $('acctDlg');
  acctMsg('');
  if (!FB_HERE) {                                       /* (en una copia de la página en otra dirección) */
    const box = $('acGBox'); box.textContent = '';
    const p = el('p', 'ac-note', 'Para iniciar sesión, abre la app en su dirección: '), a = el('a', null, 'versoconverso.github.io');
    a.href = SITE; a.target = '_blank'; a.rel = 'noopener'; p.append(a, '.'); box.append(p);
  } else if (!acct) acctButton();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  acctUi();
}
function acctClose() { const d = $('acctDlg'); if (d.close) d.close(); else d.removeAttribute('open'); }
function acctInit() {
  if (!FB_ON) return;
  document.querySelector('.tb-head').classList.add('ac-on');   /* (los menús de la versión y de «Aa», hasta la orilla) */
  acctUi();
  $('acctBtn').addEventListener('click', acctOpen);
  $('acX').addEventListener('click', acctClose);
  const d = $('acctDlg');
  d.addEventListener('click', (e) => { if (e.target === d) acctClose(); });     /* clic en el fondo */
  $('acSync').addEventListener('click', () => syncRun());
  $('acBye').addEventListener('click', () => acctBye(false));
  if (!FB_HERE) return;
  const set = Storage.prototype.setItem, del = Storage.prototype.removeItem;   /* lo que se guarda aquí, para subirlo */
  Storage.prototype.setItem = function (k, v) { set.call(this, k, v); try { if (this === window.localStorage) syMark(k); } catch (_) { /* sin memoria */ } };
  Storage.prototype.removeItem = function (k) { del.call(this, k); try { if (this === window.localStorage) syMark(k); } catch (_) { /* sin memoria */ } };
  document.addEventListener('visibilitychange', () => {
    if (!acct) return;
    if (document.visibilityState === 'visible') { if (Date.now() - syLast > 20000) syncRun(); }
    else if (Object.keys(syDirty).length) syncRun();    /* al salir, lo pendiente */
  });
  window.addEventListener('online', () => { if (acct) syncRun(); });
  if (acct) setTimeout(syncRun, 1200);                  /* al abrir: después de lo primero que se ve */
}

"""
rep("""/* ---------- arranque ---------- */""", JS.replace('__FB__', json.dumps(C, separators=(', ', ': '))) + """/* ---------- arranque ---------- */""")

# ======================= al abrir y al cambiar de dirección: los enlaces cortos =======================
rep("""  window.addEventListener('hashchange', onHashChange);""", """  window.addEventListener('hashchange', onHashChange);
  acctInit();
  if (/^#[me]=/.test(location.hash)) linkOpen();        /* un enlace corto (de un versículo de memoria o de un estudio) */""")
rep("""  if (!pas.text && !wantSrc && !/^#(estudio|memorizar)=/.test(location.hash)) startLast();""",
    """  if (!pas.text && !wantSrc && !/^#(estudio|memorizar|e|m)=/.test(location.hash)) startLast();""")
rep("""  if (/^#memorizar=/.test(location.hash)) { mzFromHash(); return; }""", """  if (/^#memorizar=/.test(location.hash)) { mzFromHash(); return; }
  if (/^#[me]=/.test(location.hash)) { linkOpen(); return; }""")
rep("""  if (!t || t === 'fuentes' || /^(estudio|memorizar)=/.test(t)) return null;""", """  if (!t || t === 'fuentes' || /^(estudio|memorizar|e|m)=/.test(t)) return null;""")
rep("""function mzUnhash() { if (/^#memorizar=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function mzFromHash() {
  let o = null;
  try { o = JSON.parse(stUnB64(decodeURIComponent(location.hash.slice(11)))); } catch (_) { o = null; }""",
    """function mzUnhash() { if (/^#(memorizar|m)=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function mzFromHash(raw) {                              /* raw: lo que va después de «#memorizar=» (de un enlace corto) */
  let o = null;
  try { o = JSON.parse(stUnB64(decodeURIComponent(raw != null ? raw : location.hash.slice(11)))); } catch (_) { o = null; }""")
rep("""function stUnhash() { if (/^#estudio=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function stFromHash() {
  const x = stDecode(location.hash.slice(9));""", """function stUnhash() { if (/^#(estudio|e)=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function stFromHash(raw) {                              /* raw: lo que va después de «#estudio=» (de un enlace corto) */
  const x = stDecode(raw != null ? raw : location.hash.slice(9));""")

# compartir: con la sesión iniciada, el enlace corto
rep("""async function mzShare(it) {
  if (!it) return;
  const ref = mzLabel(it), tx = mzFullText(it), out = [ref + ' (' + mzVer(it) + ')'];
  if (tx) out.push(tx);
  out.push('', 'Apréndelo de memoria en Conexiones de la Biblia:', SITE + mzHash(it));""", """async function mzShare(it) {
  if (!it) return;
  const ref = mzLabel(it), tx = mzFullText(it), out = [ref + ' (' + mzVer(it) + ')'], h = mzHash(it);
  const id = await linkShort('m', h.slice(11), 1500);  /* con la sesión iniciada, el enlace corto (casi siempre ya hecho al abrirlo) */
  if (tx) out.push(tx);
  out.push('', 'Apréndelo de memoria en Conexiones de la Biblia:', SITE + (id ? '#m=' + id : h));""")
rep("""function stShareText(x) {
  const out = [stTitle(x)];""", """function stShareText(x, link) {
  const out = [stTitle(x)];""")
rep("""  out.push('', 'Ábrelo en Conexiones de la Biblia:', stLink(x));""", """  out.push('', 'Ábrelo en Conexiones de la Biblia:', link || stLink(x));""")
rep("""  if (x === stCur && $('stDlg').open) stFlush();
  const text = stShareText(x), data = { title: stTitle(x) + ' · Conexiones de la Biblia', text };""", """  if (x === stCur && $('stDlg').open) stFlush();
  const id = await linkShort('e', stHash(x).slice(9), 1500);   /* con la sesión iniciada, el enlace corto */
  const text = stShareText(x, id ? SITE + '#e=' + id : ''), data = { title: stTitle(x) + ' · Conexiones de la Biblia', text };""")
# al abrir uno, su enlace corto se prepara (así, al compartir, ya está)
rep("""  stRender();
  const d = $('stDlg'); stDlgShow(d); d.scrollTop = 0;""", """  stRender();
  if (acct && x.it.length) linkShort('e', stHash(x).slice(9), 0);   /* su enlace corto, listo para compartir */
  const d = $('stDlg'); stDlgShow(d); d.scrollTop = 0;""")
rep("""  mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = []; mz.last = null; mz.done = false;""",
    """  mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = []; mz.last = null; mz.done = false;
  if (acct) linkShort('m', mzHash(it).slice(11), 0);   /* su enlace corto, listo para compartir */""")

# ======================= novedades =======================
rep("""    ['Abre más rápido:', ' baja primero solo el libro que vas a leer; el resto de la Biblia llega mientras lees.'],
    ['Las conexiones', ' se bajan la primera vez que estudias (o mientras lees, si no tienes activado el ahorro de datos).'],
    ['Con poca señal,', ' un versículo de memoria o un pasaje que te comparten se abre en segundos.']""",
    """    ['Tu cuenta:', ' arriba, junto a «Aa», inicia sesión con Google y tendrás tus notas, estudios, versículos de memoria y ajustes en todos tus dispositivos.'],
    ['Enlaces cortos:', ' con la sesión iniciada, un versículo de memoria o un estudio se comparte con un enlace corto.'],
    ['Abre más rápido:', ' baja primero solo el libro que vas a leer; el resto de la Biblia y las conexiones llegan después.']""")

for bad in ('__FB__',):
    assert bad not in s, bad
open(out + '.tmp', 'w', encoding='utf-8').write(s); os.replace(out + '.tmp', out)
print('ok')
