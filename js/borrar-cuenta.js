'use strict';
/* ---------- eliminar la cuenta ----------
   Se escribe ELIMINAR y se toca «Eliminar para siempre». Firebase solo deja borrar una cuenta si se entró hace poco (unos
   5 minutos): si no, primero se confirma con el botón de Google. Luego, con la sincronización detenida: los enlaces cortos
   que creó la cuenta (enlaces/{id} con u = su uid; las reglas de Firestore deben dejar list y delete a su dueño), lo de
   usuarios/{uid}/datos y la cuenta de Firebase Authentication. Lo del dispositivo se queda, salvo que pida borrarlo también. */
let delBusy = false;                                   /* (delStop, en cuenta.js: la sincronización no corre mientras se borra) */
const DEL_WORD = 'ELIMINAR';
function delStep(s) {                                   /* ask: escribir ELIMINAR; auth: confirmar con Google; run: borrando; done: listo */
  const d = $('delSh'); d.dataset.s = s;
  for (const x of d.querySelectorAll('[data-for]')) x.hidden = !x.dataset.for.split(' ').includes(s);
}
function delMsg(t, err) { const m = $('delMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }
function delOpen() {
  if (!acct || !FB_HERE) return;
  const d = $('delSh');
  $('delIn').value = ''; delCheck(); delMsg(''); delStep('ask');
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
}
function delClose() {
  if (delBusy) return;
  const d = $('delSh'); d.style.transform = '';
  if (d.close) d.close(); else { d.removeAttribute('open'); delClosed(); }
}
function delClosed() {                                  /* al cerrarse la hoja (también con atrás o Esc) */
  acctReauth = null;
  if (delStop && !delBusy) { delStop = false; if (acct) syncRun(); }   /* (se dejó a medias: sigue sincronizando) */
  if ($('acctDlg').open) acctUi();
}
function delCheck() { $('delGo').disabled = $('delIn').value.trim().toUpperCase() !== DEL_WORD; }
/* ¿el token es de un inicio de sesión de hace menos de 4 minutos? (auth_time, en segundos) */
function delFresh() {
  if (!idTok || Date.now() >= idExp) return false;
  try {
    const p = JSON.parse(atob(idTok.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
    return Date.now() / 1000 - (+p.auth_time || 0) < 240;
  } catch (_) { return false; }
}
function delAuth(why) {                                 /* confirmar con Google (vuelve a delRun cuando contesta) */
  delStep('auth'); delMsg(why || '');
  const box = $('delGBox'); box.textContent = ''; box.append(el('p', 'ac-note', 'Cargando el botón de Google…'));
  acctReauth = delCred;
  gisLoad().then(() => {
    if (!$('delSh').open || acctReauth !== delCred) return;
    gisInit();
    box.textContent = '';
    google.accounts.id.renderButton(box, { type: 'standard', theme: 'outline', size: 'large', text: 'continue_with', shape: 'pill',
      logo_alignment: 'left', locale: 'es', width: Math.max(200, Math.min(320, (box.clientWidth || 300) - 8)) });
  }, () => { box.textContent = ''; box.append(el('p', 'ac-note', 'No se pudo cargar el botón de Google. Revisa la conexión y vuelve a intentarlo.')); });
}
async function delCred(resp) {
  acctReauth = null;
  delMsg('Confirmando…');
  try {
    const j = await fbJson('https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key=' + encodeURIComponent(FB.apiKey), {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ postBody: 'id_token=' + encodeURIComponent(resp.credential) + '&providerId=google.com', requestUri: location.href.split('#')[0],
        returnSecureToken: true }) });
    if (!acct) throw new Error('SIN_SESION');
    if (j.localId !== acct.uid) { delAuth('Esa es otra cuenta de Google. Elige ' + (acct.email || 'la de esta sesión') + '.'); return; }
    idTok = j.idToken || ''; idExp = Date.now() + (Math.max(120, +j.expiresIn || 3600) - 60) * 1000;
    if (j.refreshToken) { acct.rt = j.refreshToken; acctSave(); }
    delRun();
  } catch (e) { delAuth('No se pudo confirmar: ' + fbErr(e)); }
}
/* los enlaces cortos de la cuenta; si las reglas no dejan buscarlos, los que se crearon en este dispositivo */
async function delLinks(uid) {
  const ids = new Set();
  try {
    for (let round = 0; round < 40; round++) {
      const r = await fsCall('POST', ':runQuery', { structuredQuery: { from: [{ collectionId: 'enlaces' }], select: { fields: [{ fieldPath: 'u' }] },
        where: { fieldFilter: { field: { fieldPath: 'u' }, op: 'EQUAL', value: { stringValue: uid } } }, limit: 200 } }, true);
      const got = (Array.isArray(r) ? r : []).map((x) => x && x.document && x.document.name).filter(Boolean).map((n) => n.split('/').pop());
      if (!got.length) return true;
      for (const id of got) await fsCall('DELETE', '/enlaces/' + encodeURIComponent(id), null, true);
      if (got.length < 200) return true;
    }
    return true;
  } catch (e) {
    if (!/PERMISSION_DENIED|403/.test(e.code || e.message)) throw e;
  }
  for (const id of Object.values(linkMem())) ids.add(String(id));
  let ok = true;
  for (const id of ids) {
    try { await fsCall('DELETE', '/enlaces/' + encodeURIComponent(id), null, true); } catch (e) { if (/PERMISSION_DENIED|403/.test(e.code || e.message)) ok = false; else throw e; }
  }
  return ok;
}
async function delData(uid) {
  const base = '/usuarios/' + encodeURIComponent(uid) + '/datos', names = new Set(SY.map((d) => d.c));
  const j = await fsCall('GET', base + '?pageSize=100', null, true);
  for (const doc of j.documents || []) names.add(doc.name.split('/').pop());
  for (const n of names) await fsCall('DELETE', base + '/' + encodeURIComponent(n), null, true);
}
async function delRun() {
  if (delBusy || !acct) return;
  if (!delFresh()) { delAuth(''); return; }
  delBusy = true; delStop = true; delStep('run'); delMsg('');
  clearTimeout(syTimer);
  const a = acct, uid = a.uid;
  try {
    if (syBusy) await syBusy.catch(() => null);         /* (que no suba nada mientras se borra) */
    $('delRunT').textContent = 'Borrando tus enlaces cortos…';
    const linksOk = await delLinks(uid);
    $('delRunT').textContent = 'Borrando tus datos de la nube…';
    await delData(uid);
    $('delRunT').textContent = 'Eliminando tu cuenta…';
    await fbJson('https://identitytoolkit.googleapis.com/v1/accounts:delete?key=' + encodeURIComponent(FB.apiKey), {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ idToken: await fbToken() }) });
    const email = a.email;
    try { localStorage.removeItem(LINK_KEY); } catch (_) { /* sin memoria */ }
    acctBye(false);                                     /* (también quita lo de la sincronización) */
    try { if (email && window.google && google.accounts && google.accounts.id) google.accounts.id.revoke(email, () => {}); } catch (_) { /* sin Google */ }
    delBusy = false; delStop = false;
    $('delDoneT').textContent = 'Tu cuenta y tus datos de la nube se borraron.' + (linksOk ? '' : ' Algunos enlaces cortos no se pudieron borrar: escríbenos y los quitamos.')
      + ' Lo guardado en este dispositivo sigue aquí.';
    delStep('done');
  } catch (e) {
    delBusy = false;                                    /* (delStop sigue: la nube pudo quedar a medias; se reanuda al cerrar) */
    if (/CREDENTIAL_TOO_OLD|INVALID_ID_TOKEN/.test(e.code || e.message) && acct) { idTok = ''; idExp = 0; delAuth(''); return; }
    delStep('ask'); delCheck();
    delMsg('No se pudo eliminar la cuenta: ' + fbErr(e) + ' Lo de este dispositivo sigue aquí.', true);
  }
}
function delLocal() {                                   /* borrar también lo de este dispositivo (lo de la app) */
  if (!trashSure($('delLocal'), 'Borrar todo')) return;
  try {
    const ks = []; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.startsWith(RS_PRE) && k !== SEEN_KEY) ks.push(k); }
    for (const k of ks) localStorage.removeItem(k);
  } catch (_) { /* sin memoria */ }
  location.reload();
}
function delInit() {
  const d = $('delSh');
  $('acDel').hidden = !FB_HERE;                          /* (en otra copia de la página no se puede) */
  $('acDel').addEventListener('click', delOpen);
  $('delIn').addEventListener('input', delCheck);
  $('delIn').addEventListener('keydown', (e) => { if (e.key === 'Enter' && !$('delGo').disabled) { e.preventDefault(); delRun(); } });
  $('delGo').addEventListener('click', delRun);
  $('delDown').addEventListener('click', rsDownload);
  $('delNo').addEventListener('click', delClose);
  $('delOk').addEventListener('click', delClose);
  $('delLocal').addEventListener('click', delLocal);
  d.addEventListener('click', (e) => { if (e.target === d) delClose(); });
  d.addEventListener('cancel', (e) => { if (delBusy) e.preventDefault(); });
  d.addEventListener('close', delClosed);
  sheetSwipe(d, d.querySelector('.sh-top'), delClose);
}
