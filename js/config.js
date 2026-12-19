'use strict';
/* ---- la ventana de la configuración (con «Tu cuenta») y el engrane de abajo ---- */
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
function acctBadge(t) {                                 /* el engrane: encima, la foto o la inicial (sin sesión, una silueta) */
  const b = t.querySelector('.tab-ac'); if (!b) return;
  const on = FB_ON && !!acct, key = on ? (acct.photo || '') + '|' + (acct.name || acct.email || '') : '';
  b.hidden = !FB_ON;
  b.classList.toggle('in', on);
  b.classList.toggle('sync', on && !!syBusy);
  b.classList.toggle('err', on && !syBusy && !!syState.err);
  if (b.dataset.k !== key) {                            /* (la foto se vuelve a poner solo si cambió) */
    b.dataset.k = key;
    for (const im of b.querySelectorAll('img')) im.remove();
    const ini = b.querySelector('.ac-ini');
    if (on) { acctFace(ini, false); const im = ini.querySelector('img'); if (im) b.append(im); } else ini.textContent = '';
  }
  t.setAttribute('aria-label', 'Perfil' + (!FB_ON ? '' : !on ? ' (sin iniciar sesión)'
    : ' (' + (acct.email || acct.name) + (syBusy ? ', sincronizando' : syState.err ? ', no se pudo sincronizar' : '') + ')'));
}
function acctUi() {
  for (const t of document.querySelectorAll('.tab[data-tab="cfg"]')) acctBadge(t);
  const d = $('acctDlg');
  $('cfgAcct').hidden = !FB_ON;                         /* (sin cuentas, la configuración es solo el texto y la apariencia) */
  if (!FB_ON || !d.open) return;
  const ask = d.classList.contains('ask') && !acct;     /* al abrir la app: «Inicia sesión», con «Ahora no» */
  $('acTitle').textContent = ask ? 'Inicia sesión' : 'Perfil'; $('acLater').hidden = !ask;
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
function acctOpen(ask) {                               /* ask: al abrir la app (solo la cuenta, con «Ahora no») */
  const d = $('acctDlg');
  acctMsg('');
  d.classList.toggle('ask', ask === true && !acct);
  if (FB_ON && !FB_HERE) {                              /* (en una copia de la página en otra dirección) */
    const box = $('acGBox'); box.textContent = '';
    const p = el('p', 'ac-note', 'Para iniciar sesión, abre la app en su dirección: '), a = el('a', null, 'versoconverso.github.io');
    a.href = SITE; a.target = '_blank'; a.rel = 'noopener'; p.append(a, '.'); box.append(p);
  } else if (FB_ON && !acct) acctButton();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  try { $('acTitle').focus({ preventScroll: true }); } catch (_) { /* sin foco */ }   /* (sin el anillo del foco en la x) */
  d.scrollTop = 0;
  acctUi();
  if (typeof rsUi === 'function') rsUi();              /* («Volver a lo de antes», si hay) */
}
function acctClose() { const d = $('acctDlg'); if (d.close) d.close(); else d.removeAttribute('open'); }
function acctInit() {
  const d = $('acctDlg');
  $('acX').addEventListener('click', acctClose);
  $('acLater').addEventListener('click', acctClose);
  d.addEventListener('click', (e) => { if (e.target === d) acctClose(); });     /* clic en el fondo */
  d.addEventListener('close', () => { d.classList.remove('ask'); $('acTitle').textContent = 'Perfil'; $('acLater').hidden = true; });
  acctUi();
  if (!FB_ON) return;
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
  else acctAskSoon();
}
/* al abrir la app sin la sesión iniciada, se pide (cada vez que se abre; «Ahora no» o la x la dejan para la próxima vez que
   se abra). Si el enlace abre una ventana (un estudio o un versículo de memoria compartidos, las fuentes), al cerrarla.
   No se pide sin conexión, dentro de otra página ni en otra dirección (ahí no se puede iniciar sesión). */
const ASK_KEY = 'conexiones-biblia-pedir-sesion';       /* (en sessionStorage: ya se pidió en esta visita) */
function acctAskSoon() {
  try { if (sessionStorage.getItem(ASK_KEY)) return; } catch (_) { /* sin memoria: se pide */ }
  const link = /^#((estudio|memorizar|e|m)=|agregar-)/.test(location.hash) || location.hash === '#fuentes', t0 = Date.now();
  let seen = false;
  const tick = () => {
    if (acct) return;
    const busy = !!document.querySelector('dialog[open]');
    if (busy) seen = true;
    if (!busy && (!link || seen || Date.now() - t0 > 15000)) { acctAsk(); return; }
    setTimeout(tick, 400);
  };
  tick();
}
function acctAsk() {
  let framed = true; try { framed = window.self !== window.top; } catch (_) { /* dentro de otra página */ }
  if (acct || !FB_HERE || framed || navigator.onLine === false) return;   /* (dentro de otra página, no) */
  try { if (sessionStorage.getItem(ASK_KEY)) return; sessionStorage.setItem(ASK_KEY, '1'); } catch (_) { /* sin memoria */ }
  acctOpen(true);
}

