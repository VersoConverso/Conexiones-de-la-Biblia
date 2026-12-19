'use strict';
/* ---------- memorizar: versículos de memoria con repasos cada vez más espaciados ----------
   Cada versículo (o pasaje de hasta MZ_MAXV versículos) se guarda en el dispositivo con su versión y su «caja» (b): 0 es
   nuevo o por repasar; cada vez que se dice bien de memoria sube una y el repaso siguiente se aleja (MZ_IV días: mañana,
   a los 2, 4, 7, 15, 30, 60 y 120 días); si se dice mal, baja dos y queda para hoy. Solo cuenta el primer acierto del día
   (r) y solo se baja una vez al día (f). d: el día del repaso siguiente (días desde 1970 en la hora de aquí).
   Para practicar: Leer (y escuchar), Ocultar (de una cuarta parte a todas las palabras), Iniciales (solo la primera letra)
   y De memoria (escribir la primera letra de cada palabra; con hasta 1 de cada 20 palabras mal, cuenta como bien). */
const MZ_KEY = 'conexiones-biblia-memorizar', MZ_MAXV = 12, MZ_MAXN = 500, MZ_IV = [0, 1, 2, 4, 7, 15, 30, 60, 120], MZ_SABE = 6;
let MZ = null, mzSig = new Map();
const mz = { it: null, queue: [], p: 'leer', ws: [], perm: [], lv: 1, pos: 0, err: 0, hint: 0, done: false, last: null, val: '', gen: 0, talk: false, plain: '', undo: null };
const mzToday = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 864e5);
const mzFold = (t) => t.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
const mzId = (it) => it.v + ':' + it.x + ':' + it.k;
const mzLabel = (it) => refText(it.v, it.x);
/* la semana (de domingo a sábado): lo que se agrega se repasa cada día hasta el sábado de esa semana (en ella la caja sube
   hasta MZ_REP como mucho, «En repaso», de domingo a jueves; el viernes y el sábado, si ya iba «En repaso», dicho bien
   queda «Memorizado»); desde el domingo que sigue, con la secuencia de siempre. */
const mzWkEnd = (d) => d + 6 - (((d + 4) % 7) + 7) % 7;   /* el sábado de la semana del día d (el 1 de enero de 1970 fue jueves) */
const mzAddDay = (it) => Math.floor((it.t - new Date().getTimezoneOffset() * 60000) / 864e5);   /* el día en que se agregó */
const mzWeek = (it, t = mzToday()) => it.t > 0 && t <= mzWkEnd(mzAddDay(it));   /* en su semana */
function mzDay(it, t = mzToday()) {                    /* el día del repaso siguiente (en su semana, hoy si no lo ha repasado hoy) */
  if (it.d <= t || !mzWeek(it, t)) return it.d;
  if (it.r !== t) return t;
  return t < mzWkEnd(mzAddDay(it)) ? Math.min(it.d, t + 1) : it.d;
}
const mzDue = (it, t = mzToday()) => !it.pa && mzDay(it, t) <= t;   /* en pausa: no se repasa */
/* el estado del pasaje: sale de cómo van sus repasos (nada nuevo que guardar); solo «En pausa» se guarda (pa) */
const MZ_REP = 3, MZ_ST = { nuevo: 'Nuevo', apr: 'Aprendiendo', rep: 'En repaso', mem: 'Memorizado', pausa: 'En pausa' };
const mzStep0 = (it) => (it.b >= MZ_SABE ? 'mem' : it.b >= MZ_REP ? 'rep' : it.b || it.n || it.f >= 0 ? 'apr' : 'nuevo');   /* la etapa, sin la pausa */
const mzStage = (it) => (it.pa ? 'pausa' : mzStep0(it));
const MZ_MAXC = 3000, MZ_CITE = 'conexiones-biblia-memorizar-cita';
/* grupos (listas; por ejemplo, los versículos de la semana de Escuela Sabática) y una nota en cada versículo (Jóvenes,
   Adultos…): g, el nombre del grupo; gt, cuándo entró al grupo (el orden dentro de él); nt, la nota. Los grupos salen de
   los versículos: un grupo sin versículos no existe. Cada dispositivo recuerda qué grupos dejó cerrados. */
const MZ_GMAX = 60, MZ_NMAX = 80, MZ_SHUT = 'conexiones-biblia-memorizar-cerrados';
const mzTxt = (s, n) => String(s == null ? '' : s).replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);   /* texto simple, en un renglón */

const mzVer = (it) => it.c ? (it.cv || 'Texto propio') : VERS[it.k].short;   /* la versión que se memoriza (o la que él escribió) */
function mzCiteGet() { try { return localStorage.getItem(MZ_CITE) !== '0'; } catch (_) { return true; } }   /* marcada, si no la quitó */
function mzClean(o) {                                   /* uno bien formado, o null */
  if (!o || typeof o !== 'object') return null;
  const v = Math.floor(+o.v), x = Math.floor(+o.x || 0), k = Object.prototype.hasOwnProperty.call(VERS, o.k) ? o.k : null;   /* cualquiera de las versiones que haya */
  if (!k || !(v >= 0 && x >= 0 && x < MZ_MAXV && v + x < TOTAL)) return null;
  const t0 = mzToday(), int = (y, lo, hi, dflt) => { const n = Math.floor(+y); return Number.isFinite(n) ? Math.min(hi, Math.max(lo, n)) : dflt; };
  const c = typeof o.c === 'string' ? o.c.replace(/\r\n?/g, '\n').trim().slice(0, MZ_MAXC) : '', cv = c && typeof o.cv === 'string' ? o.cv.replace(/\s+/g, ' ').trim().slice(0, 24) : '';
  const g = mzTxt(o.g, MZ_GMAX), nt = mzTxt(o.nt, MZ_NMAX), u = Math.max(0, Math.floor(+o.u) || 0);
  return { v, x, k, t: Math.max(0, Math.floor(+o.t) || 0), b: int(o.b, 0, MZ_IV.length - 1, 0), d: int(o.d, 0, t0 + 400, t0),
    r: int(o.r, -1, t0 + 1, -1), f: int(o.f, -1, t0 + 1, -1), n: int(o.n, 0, 1e6, 0), ...(c ? { c, cv } : {}),   /* c: su propio texto; cv: de qué versión */
    ...(g ? { g, gt: Math.max(0, Math.floor(+o.gt) || 0) } : {}), ...(nt ? { nt } : {}), ...(u ? { u } : {}), ...(o.pa ? { pa: 1 } : {}) };   /* pa: en pausa */   /* el grupo (y desde cuándo está en él), la nota y u: la última vez que se repasó, agregó o cambió */
}
function mzLoad() {
  if (MZ) return MZ;
  if (!TOTAL) return [];
  let a = [];
  try { a = JSON.parse(localStorage.getItem(MZ_KEY) || '[]'); } catch (_) { a = []; }
  const ids = new Set();
  MZ = (Array.isArray(a) ? a : []).map(mzClean).filter((it) => it && !ids.has(mzId(it)) && ids.add(mzId(it))).slice(0, MZ_MAXN);
  mzSig = new Map(MZ.map((it) => [mzId(it), mzSigOf(it)]));
  return MZ;
}
/* «u» se pone sola: al guardar, el que cambió (o es nuevo) queda con la hora de ahora (repasarlo, agregarlo, cambiar su nota,
   su grupo o su texto) */
function mzSigOf(it) { const { u, ...r } = it; return JSON.stringify(r, Object.keys(r).sort()); }
const mzDayMs = (d) => (d >= 0 ? d * 864e5 + new Date().getTimezoneOffset() * 60000 : 0);
const mzAct = (it) => Math.max(it.u || 0, it.t || 0, it.gt || 0, mzDayMs(it.r), mzDayMs(it.f));   /* (lo viejo, sin «u», por sus otras fechas) */
function mzStore() {
  const now = Date.now(), L = mzLoad();
  for (const it of L) { const id = mzId(it), sg = mzSigOf(it); if (mzSig.get(id) !== sg) { it.u = now; mzSig.set(id, mzSigOf(it)); } }
  try { localStorage.setItem(MZ_KEY, JSON.stringify(mzLoad())); } catch (_) { mzSayMsg('No se pudo guardar en este dispositivo.'); }
  tabSync();
}
const mzFind = (v, x, k) => mzLoad().find((it) => it.v === v && it.x === x && it.k === k) || null;
function mzAdd(v, x, k, g) {                            /* [el versículo, si es nuevo]; null si ya hay demasiados. g: su grupo */
  let it = mzFind(v, x, k);
  if (it) return [it, false];
  const L = mzLoad(); if (L.length >= MZ_MAXN) return [null, false];
  it = { v, x, k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(g ? { g, gt: Date.now() } : {}) };
  L.push(it); mzStore();
  return [it, true];
}
/* el aviso: dentro de la ventana que está abierta (un aviso abajo quedaría detrás de ella) */
function mzSayMsg(msg) { if ($('mzDlg').open) mzMeta(msg); else if ($('mzList').open) { const m = $('mzMsg'); m.classList.add('err'); m.textContent = msg; } else toast(msg); }
function mzWhen(d) {                                    /* «hoy», «mañana», «en 4 días (6 de diciembre)» */
  const n = d - mzToday();
  if (n <= 0) return 'hoy';
  if (n === 1) return 'mañana';
  const dt = new Date(d * 864e5 + new Date().getTimezoneOffset() * 60000 + 12 * 36e5);   /* el mediodía de ese día */
  let f = ''; try { f = dt.toLocaleDateString('es-MX', { day: 'numeric', month: 'long' }); } catch (_) { f = dt.toDateString(); }
  return 'en ' + n + ' días (' + f + ')';
}
function mzDueTxt(it, t = mzToday()) {                 /* cuándo toca (en pausa, nada) */
  if (it.pa) return '';
  if (!mzDue(it, t)) return 'Próximo repaso: ' + mzWhen(mzDay(it, t));
  return mzStage(it) === 'nuevo' ? 'para practicar hoy' : 'para repasar hoy';
}
function mzStatus(it, t = mzToday()) { return [MZ_ST[mzStage(it)], mzDueTxt(it, t)].filter(Boolean).join(' · '); }
const MZ_STH = {
  nuevo: 'Todavía no lo has practicado.',
  apr: 'Lo practicas seguido (cada día o dos) hasta que te salga bien.',
  rep: 'Ya te sale: se repasa cada 4 a 15 días.',
  mem: 'Lo sabes de memoria: se repasa muy de vez en cuando (cada 30 a 120 días).'
};
const MZ_TLS = ['nuevo', 'apr', 'rep', 'mem'];
function mzStageSet(it, s) {                            /* elegir la etapa a mano: el avance se acomoda a ella (la pausa no cambia) */
  const t = mzToday(), was = mzStep0(it);
  if (s === was) return false;
  const b0 = it.b;
  if (s === 'nuevo') { it.b = 0; it.n = 0; it.r = -1; it.f = -1; it.d = t; return true; }   /* empezar de cero */
  const [lo, hi] = s === 'apr' ? [1, MZ_REP - 1] : s === 'rep' ? [MZ_REP, MZ_SABE - 1] : [MZ_SABE, MZ_IV.length - 1];
  it.b = Math.min(hi, Math.max(lo, it.b));
  if (it.b < b0) it.d = t;                              /* bajó: se repasa hoy */
  else if (s !== 'apr') it.d = t + MZ_IV[it.b];         /* subió: el repaso, más espaciado */
  return true;
}
function mzStSync(note) {
  const it = mz.it, w = $('mzStW'); if (!it || !w) return;
  w.hidden = !mzLoad().includes(it); if (w.hidden) return;
  const s = mzStep0(it), h = $('mzStH'), ci = MZ_TLS.indexOf(s);
  $('mzSts').classList.toggle('paused', !!it.pa);
  $('mzSts').querySelectorAll('li').forEach((li, i) => {
    const b = li.querySelector('button');
    li.classList.toggle('done', i < ci); li.classList.toggle('cur', i === ci);
    b.setAttribute('aria-checked', String(i === ci)); b.tabIndex = i === ci ? 0 : -1;
  });
  $('mzPause').checked = !!it.pa;
  h.textContent = (note ? note + ' ' : '') + (it.pa ? 'En pausa: no sale en «Repasar los de hoy». ' : '') + MZ_STH[s] + (it.pa ? '' : (mzWeek(it) ? ' Esta semana se repasa cada día, hasta el sábado (desde el viernes ya puede quedar memorizado).' : '') + ' ' + (mzDue(it) ? 'Le toca hoy.' : 'Próximo repaso: ' + mzWhen(mzDay(it)) + '.'));
}
const MZ_OWN = '*propio';                               /* en el combo de Versión: el texto que escribió */
function mzVerSync() {
  const it = mz.it, sel = $('mzVerSel'); if (!it) return;
  if (!sel.options.length) for (const k of Object.keys(VERS)) { const o = el('option', '', VERS[k].name + ' (' + VERS[k].short + ')'); o.value = k; sel.append(o); }   /* las que haya */
  if (!sel.querySelector('option[value="' + MZ_OWN + '"]')) { const o = el('option', '', 'Texto propio'); o.value = MZ_OWN; sel.append(o); }
  sel.value = it.c ? MZ_OWN : it.k;
  $('mzEdBtn').hidden = !it.c;                          /* con texto propio: «Editar el texto» */
}
function mzVerSet(k, from) {                            /* memorizarlo en otra versión (se queda con lo que lleva, su grupo y su nota); «Texto propio» abre el editor */
  const it = mz.it; if (!it) return;
  if (k === MZ_OWN) { if (!it.c) mzEdOpen(); return; }
  if (!VERS[k]) return;
  if (it.k === k) { if (it.c) mzOrigBack(); return; }
  const o = { step: 'leer', queue: mz.queue, keep: mzKeepFrom(from) }, had = mzFind(it.v, it.x, k);
  if (had) { o.msg = 'Ya tenías ' + mzLabel(had) + ' en la ' + VERS[k].short + ': este es.'; mzOpen(had, o); mzFocus(false); return; }
  const mine = mzLoad().includes(it);
  it.k = k; delete it.c; delete it.cv; if (mine) mzStore();
  o.msg = 'Ahora se memoriza en la ' + VERS[k].name + '.';
  mzOpen(it, o); mzFocus(false);
  if (mine && $('mzList').open) mzListRender();
}
/* las filas de la versión k (la RV1909 a veces junta dos versículos en una) */
const mzHas = (it) => hasBooks(it.k, booksOf(it.v, it.v + it.x));   /* ya está el texto de sus libros */
function mzRows(k, v, x) {
  const T = txOf(k), out = []; if (!T) return out;
  let s = v; while (s > 0 && !T[s] && v - s < 14) s--;
  for (let i = s; i <= v + x && i < TOTAL; i++) {
    if (!T[i]) continue;
    let e = i; while (e + 1 < TOTAL && !T[e + 1] && e - i < 14) e++;
    out.push({ s: i, e }); i = e;
  }
  return out;
}
function mzRowText(k, r) {                             /* el texto de la fila, sin el título del salmo (y desde dónde empieza) */
  const t = txOf(k)[r.s], tl = rd.titles && rd.titles.get(r.s);
  let off = tl ? tl[k === 'bes' ? 1 : 0] : 0;
  while (off < t.length && t[off] === ' ') off++;
  return [t, off];
}
function mzPreview(it) {                                /* para la lista: el principio del texto */
  if (it.c) return it.c.replace(/\s+/g, ' ').slice(0, 300);
  if (!mzHas(it)) return '';
  if (!rd.poem) rdInit();
  const out = []; let n = 0;
  for (const r of mzRows(it.k, it.v, it.x)) { const [t, off] = mzRowText(it.k, r); out.push(t.slice(off)); n += t.length - off; if (n > 220) break; }
  return out.join(' ');
}
function mzPerm(n, seed) {                              /* un orden al azar, siempre el mismo para el mismo pasaje */
  let a = seed >>> 0;
  const rnd = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const p = [...Array(n).keys()];
  for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; }
  return p;
}
/* el texto en palabras: <span class="mz-w"><span class="mz-a">P</span><span class="mz-b">orque</span></span> */
function mzBuild() {
  const it = mz.it, k = it.k, tx = $('mzTx'), ws = [], plain = [], re = /[\p{L}\p{M}\p{N}]+/gu;
  if (!rd.poem) rdInit();
  tx.textContent = '';
  const put = (host, t, off, sp) => {                   /* las palabras de t (desde off), cada una en su <span> */
    let last = off, m; re.lastIndex = off;
    while ((m = re.exec(t))) {
      const a = m.index, w = m[0], e = el('span', 'mz-w'), wj = sp === 1 || (!!sp && sp.some(([p0, p1]) => a >= p0 && a < p1));
      if (a > last) host.append(t.slice(last, a));
      e.dataset.i = String(ws.length);
      e.append(el('span', 'mz-a', w.slice(0, 1)), el('span', 'mz-b', w.slice(1)));
      host.append(e); ws.push({ e, c: mzFold(w.slice(0, 1)), wj });
      last = a + w.length;
    }
    if (last < t.length) host.append(t.slice(last));
  };
  if (it.c) {                                           /* su propio texto (de otra versión), con sus renglones */
    it.c.split('\n').forEach((ln, i) => { if (i) tx.append(el('br')); put(tx, ln, 0, null); });
    plain.push(it.c.replace(/\s+/g, ' '));
  } else {
    const rows = mzRows(k, it.v, it.x), multi = rows.length > 1;
    for (const r of rows) {
      const [t, off] = mzRowText(k, r), sp = WJ[k] && WJ[k].get(r.s);
      if (off >= t.length) continue;
      if (tx.childNodes.length) tx.append(' ');
      if (multi) tx.append(el('sup', 'mz-vn', verseNo(r.s) + (r.e > r.s ? '-' + verseNo(r.e) : '')));
      plain.push(t.slice(off));
      put(tx, t, off, sp);
    }
  }
  const nt = ws.length;
  if (mz.cite && nt) { const ct = el('span', 'mz-ct'); tx.append(ct); put(ct, mzLabel(it), 0, null); }   /* la cita, al final: también se memoriza */
  mz.ws = ws; mz.plain = plain.join(' ');
  mz.perm = mzPerm(ws.length, it.v * 31 + it.x * 7 + (k === 'bes' ? 3 : 0));
  if (!nt) tx.append(el('p', 'mz-msg', 'La ' + VERS[k].short + ' no tiene texto propio para ' + (it.x ? 'este pasaje' : 'este versículo') + '. Puedes escribirlo eligiendo «Texto propio» en Versión.'));
  return nt > 0;
}
const MZ_TIPS = {
  leer: 'Léelo con calma, mejor en voz alta, y fíjate en la cita.',
  ocultar: 'Dilo completo, también lo que está oculto. Toca una raya para ver la palabra.',
  letras: 'Dilo completo viendo solo la primera letra de cada palabra. Toca una para verla.',
  memoria: 'Escribe la primera letra de cada palabra, en orden. Si no te acuerdas, toca «Pista».',
  voz: 'Ahora dilo completo, de memoria y en voz alta: toca el micrófono para empezar y otra vez al terminar.'
};
/* la última etapa, decirlo en voz alta, solo donde el navegador reconoce la voz */
const MZ_STEPS = ['leer', 'ocultar', 'letras', 'memoria'].concat(window.SpeechRecognition || window.webkitSpeechRecognition ? ['voz'] : []);
const MZ_NAME = { leer: ['Leer', 'Leer'], ocultar: ['Ocultar', 'Ocultar palabras'], letras: ['Iniciales', 'Solo las iniciales'], memoria: ['De memoria', 'Decirlo de memoria'], voz: ['En voz alta', 'Decirlo en voz alta'] };
const mzMemo = (p = mz.p) => p === 'memoria' || p === 'voz';   /* las dos de memoria: el texto oculto y, al final, el resultado */
function mzTipSet(p, ok) {                              /* el consejo de un paso: la primera vez (hasta pasar al que sigue), solo en la práctica */
  $('mzTip').textContent = ok && mzFocusOn() && hintsGet()['mzt-' + p] !== -1 ? MZ_TIPS[p] : '';
}
function mzStep(p) {
  if (p !== mz.p) { mzHush(); if (mz.p && mzFocusOn()) hintDone('mzt-' + mz.p); }   /* otro paso: la voz se calla; el consejo del anterior ya se vio */
  mz.p = p;
  if (!mzMemo(p)) mz.done = false;
  for (const b of $('mzSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.p === p));
  const ok = mz.ws.length > 0;
  mzTipSet(p, ok);
  $('mzFoot').hidden = !ok; $('mzFoot').dataset.p = p;
  $('mzOcultar').hidden = p !== 'ocultar'; $('mzMem').hidden = !mzMemo(p); $('mzMem').classList.toggle('mz-ov', p === 'voz');
  $('mzOpts').hidden = p !== 'leer';                   /* cuántos versículos, la cita y el texto: al leerlo */
  $('mzTx').className = 'mz-tx p-' + (p === 'voz' ? 'memoria p-voz' : p);
  for (const w of mz.ws) w.e.className = 'mz-w' + (w.wj ? ' wj' : '');
  if (p === 'ocultar') mzLevel(mz.lv);
  if (mzMemo(p) && ok) mzRound(); else $('mzIn').blur();
  mzFwdSync(); mzTipSync(); mzDotsSync();
  if (mzFocusOn()) mzWake();
}
function mzDotsSync() {                                 /* los puntos de arriba y el nombre del paso */
  const i = MZ_STEPS.indexOf(mz.p);
  [...$('mzDots').children].forEach((b, j) => { b.classList.toggle('done', j < i); if (j === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
  $('mzStn').textContent = MZ_NAME[mz.p] ? MZ_NAME[mz.p][0] : '';
}
/* «Siguiente nivel», al centro de abajo; desde el segundo, con «Regresar» (al anterior) a su izquierda; en el último, «Regresar» y «Listo» */
function mzFwdSync() {
  const i = MZ_STEPS.indexOf(mz.p), last = i === MZ_STEPS.length - 1, on = $('mzOn'), bk = $('mzBack');
  on.hidden = last; $('mzOk').hidden = !last; bk.hidden = i < 1;
  if (!last) { const t = 'Siguiente nivel: ' + MZ_NAME[MZ_STEPS[i + 1]][1]; on.setAttribute('aria-label', t); on.title = t; }
  if (i > 0) { const t = 'Regresar a «' + MZ_NAME[MZ_STEPS[i - 1]][0] + '»'; bk.setAttribute('aria-label', t); bk.title = t; }
  const nx = $('mzNx');
  nx.classList.toggle('last', last); nx.querySelector('span').textContent = last ? 'Listo' : MZ_NAME[MZ_STEPS[i + 1]][0];
  { const t = last ? 'Listo' : 'Siguiente nivel: ' + MZ_NAME[MZ_STEPS[i + 1]][1]; nx.setAttribute('aria-label', t); nx.title = t; }
  mzOkSync(); mzCtlFit();
}
function mzOkSync() {                                   /* «Listo» cierra; en «Repasar los de hoy», abre el que sigue */
  const nx = mz.queue && mz.queue[0], b = $('mzOk'), t = nx ? 'Listo; sigue ' + mzLabel(nx) : 'Listo';
  b.setAttribute('aria-label', t); b.title = t;
  if (MZ_STEPS.indexOf(mz.p) === MZ_STEPS.length - 1) { $('mzNx').setAttribute('aria-label', t); $('mzNx').title = t; }
}
function mzCtlFit() {                                   /* si algún nombre no cabe en su botón, solo los iconos */
  const r = $('mzCtl'); if (!$('mzDlg').open || !r.getClientRects().length) return;
  r.classList.remove('mz-ic');
  r.classList.toggle('mz-ic', [...r.querySelectorAll('.mz-t:not(#mzOn):not(#mzOk) > span')].some((e) => e.getClientRects().length && e.scrollWidth > e.clientWidth + 0.5));
}
function mzLevel(lv) {                                  /* ocultar una, dos, tres o las cuatro cuartas partes */
  mz.lv = Math.min(4, Math.max(1, lv));
  const n = mz.ws.length, h = Math.ceil(n * mz.lv / 4), hide = new Set(mz.perm.slice(0, h));
  mz.ws.forEach((w, i) => { w.e.classList.toggle('h', hide.has(i)); w.e.classList.remove('v'); });
  const sl = $('mzSl'); sl.value = String(mz.lv); sl.style.setProperty('--p', ((mz.lv - 1) / 3 * 100) + '%');
  sl.setAttribute('aria-valuetext', 'Ocultas: ' + fmt(h) + ' de ' + fmt(n));
}
function mzRound() {                                    /* De memoria: otra vez desde la primera palabra */
  mzVozAbort();
  Object.assign(mz, { pos: 0, err: 0, hint: 0, done: false, val: '' });
  const inp = $('mzIn'); inp.value = ''; inp.disabled = false;
  $('mzType').hidden = false; $('mzRes').hidden = true;
  for (const w of mz.ws) w.e.classList.remove('v', 'ok', 'mal', 'pista', 'cur');
  if (mz.ws[0] && mz.p === 'memoria') mz.ws[0].e.classList.add('cur');
  mzProg(); mzTipSync();
  if (mz.p === 'memoria' && !MZ_SR) try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }   /* sin voz, el teclado de una vez */
  else inp.blur();
  if (mzFocusOn()) mzWake();
}
function mzProg() { /* sin «Palabra 1 de 30»; los errores y las pistas salen en el resultado */ }
/* con el resultado a la vista (o lo dicho en voz alta por calificar), sin la instrucción de arriba; «Otra vez» la trae de nuevo */
function mzTipSync() {
  const f = $('mzFoot');
  const v = mz.voz;
  f.classList.toggle('mz-rs', !!(mzMemo() && (mz.done || (v && v.state === 'review' && v.mode !== 'mark'))));
  f.classList.toggle('mz-mt', mz.p === 'memoria' && !mz.done && document.activeElement === $('mzIn'));   /* escribiendo: solo «Pista», arriba del teclado */
  f.classList.toggle('mz-vo', mz.p === 'voz' && !mz.done);       /* en voz alta: solo el micrófono */
  f.classList.toggle('mz-dl', !!v && v.state === 'on');          /* dictando: solo el micrófono (para terminar) */
  f.classList.toggle('mz-dr', !!v && v.state === 'review');      /* revisando lo dicho */
  f.classList.toggle('mz-vr', !!v && v.state === 'review' && v.mode === 'mark');   /* (Ocultar e Iniciales: con su tarjeta) */
}
function mzSee(e) {                                     /* que se vea la palabra que sigue, arriba de lo fijo de abajo (el consejo, lo de escribir y los
                                                           botones, aunque estén escondidos: al mostrarlos, nada se encima) */
  const dl = $('mzDlg'), r = e.getBoundingClientRect(), d = dl.getBoundingClientRect(), f = $('mzFoot').getBoundingClientRect();
  const lim = Math.min(d.bottom, f.top) - 8, top = d.top + 70;
  if (r.bottom > lim) dl.scrollTop += r.bottom - lim;
  else if (r.top < top) dl.scrollTop -= top - r.top;
}
function mzReveal(kind) {
  const w = mz.ws[mz.pos]; if (!w) return;
  w.e.classList.remove('cur'); w.e.classList.add('v', kind);
  mz.pos++;
  const nx = mz.ws[mz.pos];
  if (nx) { nx.e.classList.add('cur'); mzSee(nx.e); mzProg(); } else mzFinish();
}
function mzKey(ch) {
  if (mz.p !== 'memoria' || mz.done || mz.voz) return;
  const c = mzFold(ch); if (!/^[a-z0-9]$/.test(c)) return;   /* espacios y signos no cuentan */
  const w = mz.ws[mz.pos]; if (!w) return;
  if (c === w.c) mzReveal('ok'); else { mz.err++; mzReveal('mal'); }
}
const mzBad = () => [mz.err ? plural(mz.err, 'error', 'errores') : '', mz.hint ? plural(mz.hint, 'pista', 'pistas') : ''].filter(Boolean).join(' · ');
/* el repaso siguiente, según cómo le fue (ok); devuelve el aviso */
function mzApply(it, ok) {
  const t = mzToday();
  it.u = Date.now();                                    /* repasarlo lo sube en la lista (también si ya lo repasó hoy) */
  if (it.r === t) { mzStore(); return 'Ya lo repasaste hoy. Próximo repaso: ' + mzWhen(mzDay(it, t)) + '.'; }
  if (ok) {
    const wk = mzWeek(it, t);
    const b0 = it.b, fin = (((t + 4) % 7) + 7) % 7 >= 5;   /* fin: viernes o sábado */
    it.b = Math.min(MZ_IV.length - 1, b0 + 1);
    if (wk) it.b = fin && b0 >= MZ_REP ? Math.max(b0, MZ_SABE) : Math.min(it.b, Math.max(b0, fin ? MZ_SABE : MZ_REP));   /* en su semana: hasta «En repaso»; viernes y sábado, «Memorizado» */
    it.d = wk && t < mzWkEnd(mzAddDay(it)) ? t + 1 : t + MZ_IV[it.b];   /* en su semana, mañana; el sábado, la secuencia */
    it.r = t; it.n++; mzStore();
    return (it.b === MZ_SABE && b0 < MZ_SABE ? '¡Ya está memorizado! ' : '') + 'Próximo repaso: ' + mzWhen(it.d) + '.';
  }
  if (it.f !== t) { it.b = Math.max(0, it.b - 2); it.f = t; }
  it.d = t; mzStore();
  return '';
}
/* el repaso cuenta en cada nivel que se califica, pero el aviso de cierre (el repaso siguiente) solo sale en el último;
   antes, cómo seguir (mz.pend guarda el aviso para el último, que si no diría «Ya lo repasaste hoy») */
const mzFin = () => MZ_STEPS.indexOf(mz.p) === MZ_STEPS.length - 1;
function mzNextHint(ok) {
  return '';                                            /* el botón «Siguiente» ya dice a dónde sigue */
}
function mzRnText(it, ok) {
  const r = mzApply(it, ok), again = /^Ya lo repasaste hoy/.test(r);
  if (!mzFin()) { if (ok && !again) mz.pend = r; return mzNextHint(ok); }
  return again && mz.pend ? mz.pend : r;
}
const MZ_PRAISE = [                                     /* el título del resultado, según cómo salió (uno al azar, sin repetir el anterior; cortas, que quepan) */
  [100, ['¡Perfecto!', '¡Excelente!', '¡Impecable!', '¡Palabra por palabra!', '¡Lo tienes grabado!', '¡Sin un solo error!', '¡Gloria a Dios!', '¡Escondida en tu corazón!', '¡Palabra guardada!', '¡Lámpara a tus pies!']],
  [95, ['¡Muy bien!', '¡Casi perfecto!', '¡Gran trabajo!', '¡Vas muy bien!', '¡Qué buen repaso!', '¡Firme en la Palabra!', '¡Tu esfuerzo da fruto!', '¡La Palabra en tu mente!']],
  [70, ['¡Bien hecho!', 'Ya casi lo tienes', 'Vas por buen camino', '¡Buen avance!', 'Cristo habite en tu corazón', 'Más de la mitad ya es tuyo', 'Va echando raíces', 'La fe viene por oír']],
  [40, ['Sigue así', 'Cada repaso cuenta', 'Poco a poco se queda', 'Cristo en ti, tu esperanza', 'Su Palabra no vuelve vacía', 'Poco a poco, con Dios', 'Repetir es aprender', 'Medita y repasa']],
  [0, ['Sigue practicando', 'No te rindas', 'Inténtalo otra vez', 'Todos empezamos así', 'Siembra hoy, cosecha mañana', 'Dios te da fuerzas', 'Él te lo recordará a tiempo', 'No temas, sigue adelante']]];
const MZ_BETTER = ['¡Mejoraste!', '¡Subiste!', 'Vas mejorando', '¡Mejor que la vez anterior!', '¡Así se avanza!', '¡Se nota el progreso!', '¡Dios bendice tu esfuerzo!', '¡Más palabras que antes!', '¡Creces en la Palabra!', '¡Qué buen avance!']   /* subió respecto al intento anterior */
const MZ_BETTER_TOP = ['¡Ahora sí, perfecto!', '¡Lo lograste!', '¡Esta vez sin errores!', '¡Por fin perfecto!', '¡Alabado sea Dios!', '¡Tu constancia da fruto!']   /* subió hasta el 100 % */
const MZ_SAME_TOP = ['¡Otra vez perfecto!', '¡Constante!', '¡Firme como roca!', '¡Sin errores otra vez!', '¡Palabra firme en ti!', '¡Arraigado en la Palabra!']   /* 100 % otra vez */
const MZ_SAME = ['Igual que la vez anterior', 'Te mantienes', 'Mismo resultado', 'Sin cambios esta vez', 'Sigue perseverando', 'En su hora lo recordarás']
const MZ_WORSE = ['Esta vez costó más', 'Un tropiezo, otra vez', 'Respira y vuelve a intentarlo', 'Fue más difícil que antes', 'No te desanimes', 'El justo se levanta', 'Dios es tu fortaleza', 'Todo lo puedes en Cristo', 'Su gracia te sostiene']   /* bajó: nada de «mejoras» */
const MZ_PREV = new Map();                              /* último resultado por versículo y etapa (mientras la página esté abierta, hasta 30 min) */
function mzPraise(pct) {
  const k = mz.it ? mz.it.v + ':' + mz.it.x + ':' + (mz.it.k || 0) + ':' + mz.p : '', pv = k ? MZ_PREV.get(k) : null, now = Date.now();
  let L;
  if (pv && now - pv.t < 30 * 60000) {
    if (pct > pv.pct) L = pct >= 100 ? MZ_BETTER_TOP : MZ_BETTER;
    else if (pct === pv.pct) L = pct >= 100 ? MZ_SAME_TOP : MZ_SAME;
    else L = MZ_WORSE;
  } else L = MZ_PRAISE.find(([m]) => pct >= m)[1];
  if (k) MZ_PREV.set(k, { pct, t: now });
  const o = L.filter((t) => t !== mz.praise), t = (o.length ? o : L)[Math.floor(Math.random() * (o.length || L.length))];
  mz.praise = t; return t;
}
function mzFinish(vz) {                                /* vz: lo dicho en voz alta { n, bad, pct } */                                   /* terminó: el resultado y el repaso siguiente */
  mz.done = true;
  const it = mzFind(mz.it.v, mz.it.x, mz.it.k) || mz.it, n = vz ? vz.n : mz.ws.length, bad = vz ? vz.bad : mz.err + mz.hint, ok = bad <= Math.floor(n / 20), mine = mzLoad().includes(it);
  mz.it = it; mz.last = ok;
  $('mzRt').textContent = mzPraise(!bad ? 100 : Math.min(99, vz ? vz.pct : Math.round((n - bad) / Math.max(1, n) * 100)));
  $('mzRs').textContent = vz ? vz.pct + ' %' + (bad ? ' · ' + plural(bad, 'palabra', 'palabras') + ' sin acertar' : ' · completo') : bad ? mzBad() : 'Sin errores';
  $('mzRes').classList.toggle('mz-bad', !ok);
  $('mzRing').firstChild.innerHTML = ok ? '<path d="M5 12.5l4.5 4.5L19 7.5"/>' : '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>';
  hintDone('mzt-' + mz.p);
  $('mzRn').textContent = mine ? mzRnText(it, ok) : mzFin() ? 'No está en tus versículos de memoria: agrégalo para repasarlo en los días que siguen.' : '';
  $('mzAddR').hidden = mine;
  mzOkSync();
  $('mzIn').blur(); $('mzType').hidden = true; $('mzRes').hidden = false;
  mzMeta(); mzTipSync();
  if (mzFocusOn()) mzWake();                            /* el resultado: a la vista (no se esconde) */
  requestAnimationFrame(() => { try { $('mzRes').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } });
}
/* arriba: la versión y el repaso; si no está en la lista (se llegó con ‹ ›), «Agregar» */
function mzToast(msg) {                                 /* sin distracciones no se ve lo de arriba: el aviso, unos segundos */
  const t = $('mzNote'); t.textContent = msg; clearTimeout(mz.toastT);   /* en su renglón, debajo de los pasos: no tapa nada */
  mz.toastT = setTimeout(() => { t.textContent = ''; }, 4200);
}
function mzMeta(msg) {
  const it = mz.it, m = $('mzMeta'); if (!it) return;
  if (msg) { m.textContent = msg; if (mzFocusOn()) mzToast(msg); return; }
  if (mzLoad().includes(it)) { m.textContent = mzVer(it) + (it.nt ? ' · ' + it.nt : '') + ' · ' + mzStatus(it); return; }
  const b = el('button', 'linkbtn', 'Agregar'); b.type = 'button'; b.addEventListener('click', mzAddCur);
  m.textContent = mzVer(it) + ' · No está en tus versículos de memoria. '; m.append(b);
}
function mzAddCur() {                                   /* agregar el que se está practicando (y, si ya lo dijo de memoria, contarlo) */
  const it = mz.it; if (!it || mzLoad().includes(it)) return;
  const [got] = mzAdd(it.v, it.x, it.k, it.g);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mz.it = got;
  if (mz.done && mzMemo() && mz.last != null) { $('mzRn').textContent = mzRnText(got, mz.last); $('mzAddR').hidden = true; }
  mzMeta('Se agregó a «Memorizar».');
}
/* el versículo de al lado (d = 1, el siguiente; d = -1, el anterior), en la misma versión: su fila (la RV1909 a veces
   junta dos versículos en una), o null si no hay */
function mzSide(d) {
  const it = mz.it; if (!it || !mzHas(it)) return null;
  const rows = mzRows(it.k, it.v, it.x);
  const v = d > 0 ? (rows.length ? rows[rows.length - 1].e : it.v + it.x) + 1 : (rows.length ? rows[0].s : it.v) - 1;
  if (v < 0 || v >= TOTAL) return null;
  return mzRows(it.k, v, 0)[0] || { s: v, e: v };
}
/* otro versículo (tocando el título de la configuración): si el de ahora es nuevo (sin práctica ni texto propio), cambia ahí
   mismo; si ya lleva su avance, se queda en la lista y el otro se agrega (como al elegir «Memorizar» en la Biblia) */
function mzMove(v, x) {
  const it = mz.it; if (!it) return;
  const k = it.k, o = { queue: mz.queue }, had = mzFind(v, x, k), L = mzLoad();
  if (had) { mzOpen(had, o); return; }
  if (!L.includes(it)) { mzOpen({ v, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 }, o); return; }   /* el de ahora no estaba en la lista: el otro, tampoco */
  if (!it.n && !it.c) { it.v = v; it.x = x; it.d = Math.min(it.d, mzToday()); mzStore(); mzOpen(it, o); return; }
  const [got] = mzAdd(v, x, k, it.g);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mzOpen(got, { ...o, msg: 'Se agregó a «Memorizar»; ' + mzLabel(it) + ' sigue en la lista, con su avance.' });
}
function mzPick(v) {                                    /* el versículo elegido en la lista de los libros */
  const it = mz.it; if (!it || !$('mzDlg').open) return;
  const k = it.k, go = () => { if (mz.it !== it) return; const r = mzRows(k, v, 0)[0] || { s: v, e: v }; mzMove(r.s, r.e - r.s); };
  if (hasBooks(k, booksOf(v, v))) go(); else waitFirst(loadBooks(k, booksOf(v, v), true)).then(go, go);   /* su libro (la RV1909 a veces junta dos versículos) */
}
/* ---- lo que se memoriza ----
   Cuántos versículos: − y + quitan o agregan uno al final (en el mismo libro, hasta MZ_MAXV). Si el pasaje está en la lista
   y nunca se ha practicado ni tiene texto propio, cambia ahí mismo; si no, se abre el otro pasaje (con «Agregar»), sin
   tocar el que ya llevaba su avance. «Memorizar también la cita» la pone al final del texto (vale para todos).
   «Texto propio» (una opción de Versión): el suyo (por ejemplo, de otra versión), que se guarda con el versículo; elegir una
   versión otra vez lo quita. */
function mzOptsSync() {
  const it = mz.it; if (!it) return;
  const rows = mzHas(it) ? mzRows(it.k, it.v, it.x) : [], nx = mzSide(1);
  $('mzVn').textContent = plural(it.x + 1, 'versículo', 'versículos');
  $('mzFewer').disabled = rows.length < 2;
  $('mzMoreV').disabled = !nx || nx.e - it.v >= MZ_MAXV || chapBook[verseChap[nx.e]] !== chapBook[verseChap[it.v]];
  $('mzCite').checked = mz.cite;
  const gi = $('mzG'), ni = $('mzNt'), dl = $('mzGl');    /* su grupo y su nota (si no está en la lista, al ponerlos se agrega) */
  if (document.activeElement !== gi) gi.value = it.g || '';
  if (document.activeElement !== ni) ni.value = it.nt || '';
  dl.textContent = ''; for (const G of mzGroups()) { const op = el('option'); op.value = G.g; dl.append(op); }
  $('mzDelR').hidden = !mzLoad().includes(it);
  if ($('mzDelR').hidden) { $('mzDelQ').hidden = true; $('mzDel').parentNode.hidden = false; }
  mzVerSync(); mzStSync();
}
function mzExtent(d, from) {                            /* un versículo más (d = 1) o uno menos (d = -1), al final */
  const it = mz.it; if (!it || !mzHas(it)) return;
  let x;
  if (d > 0) {
    const nx = mzSide(1);
    if (!nx || nx.e - it.v >= MZ_MAXV || chapBook[verseChap[nx.e]] !== chapBook[verseChap[it.v]]) return;
    x = nx.e - it.v;
  } else {
    const rows = mzRows(it.k, it.v, it.x); if (rows.length < 2) return;
    x = Math.max(0, rows[rows.length - 2].e - it.v);
  }
  mzReshape(it.v, x, from);
}
function mzReshape(v, x, from) {                        /* from: el botón tocado, que se queda en su lugar */
  const it = mz.it, k = it.k, o = { step: 'leer', queue: mz.queue, keep: mzKeepFrom(from) }, had = mzFind(v, x, k);
  if (had) { mzOpen(had, o); return; }                  /* ese pasaje ya está en la lista */
  if (mzLoad().includes(it) && !it.n && !it.c) { it.x = x; mzStore(); mzOpen(it, o); return; }   /* nuevo: cambia ahí mismo */
  mzOpen({ v, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(it.g ? { g: it.g } : {}) }, o);
}
function mzRebuild() { mzHush(); mzBuild(); mzOptsSync(); mzStep('leer'); mzFit(); }
/* lo que se tocó (− y +, la cita) se queda en su lugar en la pantalla: el texto cambia, pero la ventana no salta hasta arriba */
function mzKeepFrom(e) { return e ? { e, y: e.getBoundingClientRect().top, s: $('mzDlg').scrollTop } : null; }
function mzKeepTo(k) {
  if (!k || !k.e.isConnected || !k.e.getClientRects().length) return;
  const d = $('mzDlg'); d.scrollTop = k.s;
  d.scrollTop += k.e.getBoundingClientRect().top - k.y;
}
function mzOrigText(it) {                               /* el texto de la versión, como se memoriza (sin números ni títulos) */
  const out = [];
  if (!mzHas(it)) return '';
  for (const r of mzRows(it.k, it.v, it.x)) { const [t, off] = mzRowText(it.k, r); if (off < t.length) out.push(t.slice(off)); }
  return out.join(' ');
}
function mzEdOpen() {
  const it = mz.it; if (!it) return;
  mzHush();
  $('mzEdTx').value = it.c || mzOrigText(it); $('mzEdV').value = it.c ? it.cv || '' : '';
  $('mzDlg').classList.add('mz-editing'); $('mzEd').hidden = false;
  const ta = $('mzEdTx'); ta.scrollTop = 0;
  try { ta.focus({ preventScroll: true }); ta.setSelectionRange(0, 0); } catch (_) { /* sin foco */ }
}
function mzEdClose() { $('mzDlg').classList.remove('mz-editing'); $('mzEd').hidden = true; mzVerSync(); }   /* el combo vuelve a decir lo que de verdad se memoriza */
function mzKeep(it) {                                   /* que esté en la lista (para guardarle su texto); null si ya no caben */
  if (mzLoad().includes(it)) return it;
  const [got] = mzAdd(it.v, it.x, it.k, it.g); if (!got) return null;   /* (con su grupo, si lo traía) */
  mz.it = got; return got;
}
function mzEdSave() {
  const it0 = mz.it; if (!it0) return;
  const t = $('mzEdTx').value.replace(/\r\n?/g, '\n').replace(/[ \t ]+/g, ' ').replace(/ ?\n ?/g, '\n').replace(/\n{3,}/g, '\n\n').trim().slice(0, MZ_MAXC);
  const vn = $('mzEdV').value.replace(/\s+/g, ' ').trim().slice(0, 24);
  const own = !!t && t.replace(/\s+/g, ' ') !== mzOrigText(it0).replace(/\s+/g, ' ');
  if (!own && !it0.c) { mzEdClose(); return; }          /* sin cambios */
  const was = mzLoad().includes(it0), it = mzKeep(it0);
  if (!it) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  if (own) { it.c = t; it.cv = vn; } else { delete it.c; delete it.cv; }
  mzStore(); mzEdClose(); mzRebuild();
  mzMeta(!own ? 'Se usa otra vez el texto de la ' + VERS[it.k].short + '.' : was ? 'Se guardó tu texto.' : 'Se guardó tu texto y se agregó a «Memorizar».');
}
function mzOrigBack() {
  const it = mz.it; if (!it || !it.c) return;
  delete it.c; delete it.cv; mzStore(); mzRebuild();
  mzMeta('Se usa otra vez el texto de la ' + VERS[it.k].short + '.');
}
/* ---- la letra del pasaje: lo más grande que quepa ----
   Se busca el tamaño más grande con el que el pasaje, con lo de arriba (en la configuración, la cita; en pantalla
   completa, nada: la x va a un lado del primer renglón) y lo de abajo (los controles y lo de cada paso), cabe en la pantalla sin
   desplazarse. Se aparta lo más alto de abajo en los cuatro pasos, y el lugar del consejo más largo, para que la letra y
   el texto no cambien de un paso a otro (las opciones de «Leer» van arriba de los controles: si no caben, se ven al
   bajar). Nunca baja de la letra que se lee en la página (la del tamaño elegido): si un pasaje largo no cabe ni así, se queda en
   esa y el texto sigue abajo. El alto de la pantalla es el más alto visto con ese ancho: al abrirse el teclado, la letra
   no cambia. */
let mzVW = 0, mzVH = 0;
function mzScreenH() {
  if (innerWidth !== mzVW) { mzVW = innerWidth; mzVH = 0; }
  return (mzVH = Math.max(mzVH, innerHeight));
}
function mzFit() {
  const d = $('mzDlg'), tx = $('mzTx'), box = $('mzBox');
  if (!d.open || !mz.it || !mz.ws || !mz.ws.length || d.classList.contains('mz-editing')) return;
  const full = document.fullscreenElement === box, focus = d.classList.contains('mz-focus'), sc = full ? box : d;
  const fsv = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--fs')) || 1;
  const floor = (innerWidth <= 480 ? 17 : 18) * fsv, cap = floor * (focus ? 3.6 : 1);   /* la letra de la página (Lectura), y el tope (en la configuración, la misma letra normal; en pantalla completa, mucho más) */
  const H = full ? box.clientHeight : mzScreenH() - (focus ? 0 : 22);   /* la ventana: hasta 20 px menos que la pantalla, y su borde */
  const ids = ['mzOcultar', 'mzMem'], keep = [...ids, 'mzFoot', 'mzOpts', 'mzType', 'mzRes'].map((id) => [$(id), $(id).hidden]), top = sc.scrollTop;
  try {
    d.classList.add('mz-meas'); $('mzFoot').classList.remove('mz-rs');   /* (con la instrucción, que es lo más alto)
    /* sin estirarse (en pantalla completa, los botones van abajo) */
    tx.style.overflowWrap = 'normal';                  /* para notar una palabra que no quepa a lo ancho */
    $('mzFoot').hidden = false; $('mzOpts').hidden = focus; $('mzType').hidden = false; $('mzRes').hidden = true;   /* en la configuración, el texto y sus opciones a la vista */
    const tip = $('mzTip'), t0 = tip.textContent;      /* el consejo: el lugar del más largo de todos (el texto no se mueve) */
    tip.style.minHeight = '';
    let th = 0;
    const hs = hintsGet();
    for (const k of MZ_STEPS) if (!focus || hs['mzt-' + k] !== -1) { tip.textContent = MZ_TIPS[k]; th = Math.max(th, tip.offsetHeight); }   /* (solo de los consejos que aún faltan) */
    tip.textContent = t0; tip.style.minHeight = th + 'px';
    const org = sc.getBoundingClientRect().top + sc.clientTop - sc.scrollTop;
    const above = tx.getBoundingClientRect().top - org;
    let below = 0;
    const mem = $('mzMem'), ov = mem.classList.contains('mz-ov');
    const F = $('mzFoot');
    for (const [id, fc] of focus ? [['mzOcultar', ''], ['mzMem', 'mz-mt'], ['voz', 'mz-vo'], ['res', 'mz-rs']] : [[null, '']]) {
      F.dataset.p = { mzOcultar: 'ocultar', mzMem: 'memoria', voz: 'voz', res: 'memoria' }[id] || (mz.p || '');   /* lo más alto de abajo, en cualquiera de los pasos (en la configuración no hay pasos) */
      for (const k of ids) $(k).hidden = k !== (id === 'voz' || id === 'res' ? 'mzMem' : id);
      mem.classList.toggle('mz-ov', id === 'voz' || (id !== 'mzMem' && id !== 'res' && ov));
      F.classList.remove('mz-mt', 'mz-vo', 'mz-rs', 'mz-dl', 'mz-dr'); if (fc) F.classList.add(fc);
      $('mzType').hidden = id === 'res'; $('mzRes').hidden = id !== 'res';
      below = Math.max(below, $('mzBody').getBoundingClientRect().bottom - tx.getBoundingClientRect().bottom);
    }
    mem.classList.toggle('mz-ov', ov);
    const room = H - above - below;
    const fits = (f) => { tx.style.fontSize = f + 'px'; return tx.offsetHeight <= room && tx.scrollWidth <= tx.clientWidth + 1; };
    let f = floor;
    if (fits(cap)) f = cap;
    else if (fits(floor)) { let lo = floor, hi = cap; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; } f = lo; }
    tx.style.fontSize = Math.max(Math.floor(f * 4) / 4, floor) + 'px';   /* (redondeado, sin bajar de la de la página) */
  } finally {
    for (const [e, h] of keep) e.hidden = h;
    tx.style.overflowWrap = ''; d.classList.remove('mz-meas'); $('mzFoot').dataset.p = mz.p || '';
    mzTipSync();
    sc.scrollTop = top;                                 /* al medir se oculta lo de «Leer»: que la ventana no suba */
  }
}
/* ---- la práctica, a pantalla completa ----
   Al abrir un versículo para memorizar (y con «Iniciar», desde la configuración) quedan solo la x de salir (arriba, a la
   derecha), el texto, y el consejo y los botones, con «Siguiente nivel» al centro (abajo), en toda la ventana, con la letra aún más grande.
   No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 12 segundos sin tocarlos (las veces
   siguientes, después de mostrarlos a mano, a los 30) se
   desvanecen la x, el consejo y los botones (el texto se queda), también en «De memoria» (se sigue escribiendo); tocar
   cualquier parte de la pantalla (y la rayita de abajo, o Tab) los trae otra vez, y tocarla con los controles a la vista los
   esconde. Menos lo que se toca para responder: una palabra que se puede ver (en «Ocultar», las ocultas; en «Iniciales»,
   todas) y, en «De memoria», el texto, que trae el teclado (ya escribiendo, también muestra u oculta). Con el resultado de
   «De memoria» a la vista, o el menú de la velocidad abierto, no se esconden solos. Abajo a la derecha, compartir y la
   configuración (la ventana con el versículo, cuántos versículos, la cita y el texto propio). La x, «atrás» o Esc
   cierran la práctica. Al pasar al siguiente de «Repasar los de hoy», sigue así. */
const MZ_CALM_MS = 12000, MZ_CALM_MS2 = 30000;
function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); if (on) mzSwipeHint(); }
function mzSwipeHint() {                                /* en el teléfono: deslizar desde abajo trae los controles (y hacia abajo los esconde) */
  if (!matchMedia('(pointer: coarse)').matches || !mzFocusOn()) return;
  setTimeout(() => {
    const d = $('mzDlg'), y = innerHeight - 30;
    if (d.open && d.classList.contains('mz-calm')) hintShow('mzswipe', d, 'Desliza hacia arriba para ver los controles', { left: innerWidth / 2, right: innerWidth / 2, top: y, bottom: y });
  }, 500);
}
function mzShowByHand() { mz.manual = true; mzWake(); }   /* mostrados a mano: desde ahora se esconden a los 30 s (hasta cerrar la pantalla) */
function mzTapKind(t) {                                 /* un toque sin distracciones: 'ctl' (un control), 'act' (responder) o 'tog' */
  if (!t || !t.closest) return 'ctl';
  if (t.closest('button, input, textarea, select, label, a, .menu-pop, #mzEd, #mzTop, #mzFoot')) return 'ctl';   /* (escondidos no reciben toques) */
  if (t.closest('#mzTx')) {
    if (mz.p === 'memoria') return !mz.done && document.activeElement !== $('mzIn') ? 'act' : 'tog';   /* el texto trae el teclado */
    if (mz.p === 'voz') return mz.voz && mz.voz.state === 'review' && t.closest('.mz-w') ? 'act' : 'tog';   /* una palabra en rosa: dada por dicha */
    const w = t.closest('.mz-w');
    if (w && (mz.p === 'letras' || (mz.p === 'ocultar' && w.classList.contains('h')))) return 'act';   /* ver la palabra */
  }
  return 'tog';
}
function mzWake() {                                     /* los controles a la vista, y contar otra vez (también en «De memoria») */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || mzStay()) return;
  mz.calmT = setTimeout(() => { if (mzFocusOn() && !mzStay()) mzCalm(true); }, mz.manual ? MZ_CALM_MS2 : MZ_CALM_MS);   /* la primera vez, 12 s; ya mostrados a mano, 30 s */
}
function mzStay() { return (mzMemo() && mz.done) || !$('mzRates').hidden || !!mz.voz; }   /* (también mientras escucha o se califica lo dicho) */   /* el resultado, o el menú de la velocidad: no se esconden */
const MZ_I = {                                          /* los iconos de los botones de abajo */
  spk: '<path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/>',
  stop: '<rect class="f" x="6.5" y="6.5" width="11" height="11" rx="2"/>',
  fsIn: '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
  fsOut: '<path d="M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5"/>',
  ok: '<path d="M5 12.5l4.5 4.5L19 7.5"/>'
};
const mzFocusOn = () => $('mzDlg').classList.contains('mz-focus');
function mzFocus(on) {                                  /* on: la práctica (pantalla completa); si no, la configuración */
  const d = $('mzDlg');
  if (on === mzFocusOn()) return;
  if (!on) { mzRateMenu(false); mzHush(); }            /* (la configuración no tiene bocina: la voz se calla) */
  d.classList.toggle('mz-focus', on);
  if (!on) { clearTimeout(mz.toastT); $('mzNote').textContent = ''; }   /* el aviso ya se ve arriba, en su lugar */
  if (!on && mz.p !== 'leer' && mz.ws.length) mzStep('leer');   /* la configuración muestra el texto completo; «Iniciar» empieza en «Leer» */
  mzCtlFit();
  if (on) { mzTipSet(mz.p, mz.ws.length > 0); mzWake(); } else { clearTimeout(mz.calmT); mzCalm(false); }
  requestAnimationFrame(() => mzFit());
}
/* escuchar el pasaje con la voz y la velocidad de «Escuchar» (la bocina de la página) */
function mzListenUi() {                                 /* la bocina; mientras lee, el icono de detener */
  const b = $('mzListen'), t = mz.talk ? 'Detener' : 'Escuchar';
  b.setAttribute('aria-pressed', String(mz.talk)); b.setAttribute('aria-label', t); b.title = t;
  b.querySelector('svg').innerHTML = mz.talk ? MZ_I.stop : MZ_I.spk;
  mzRateUi();
}
function mzRateUi() {                                   /* a su lado, la velocidad de ahora */
  const b = $('mzRate'), r = TTS.rate + '×';
  b.setAttribute('aria-label', 'Más opciones'); b.title = 'Más opciones';   /* (la velocidad de ahora se marca dentro del menú: ' + r + ') */
}
function mzRateMenu(open) {                             /* al tocarla: las cinco, en un menú hacia arriba */
  const m = $('mzRates'), b = $('mzRate');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) { if (mzFocusOn()) mzWake(); return; }
  clearTimeout(mz.calmT);                               /* sin distracciones: con el menú abierto no se esconde */
  m.textContent = '';
  if (TTS_OK) m.append(el('div', 'mn-h', 'Velocidad de la voz'));
  for (const [r, name] of TTS_OK ? TTS_SPEEDS : []) {
    const it = el('button'); it.type = 'button'; it.dataset.rate = String(r);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(r === TTS.rate));
    const chk = chkEl('mn-chk'), nm = el('span', 'sz-name', r + '×');
    chk.setAttribute('aria-hidden', 'true'); nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  if (TTS_OK) m.append(el('div', 'mn-sep'));
  for (const [act, nm, src] of [['share', 'Compartir', 'mzShare'], ['cfg', 'Configuración', 'mzCfg']]) {
    const it = el('button'); it.type = 'button'; it.dataset.act = act; it.setAttribute('role', 'menuitem');
    it.innerHTML = $(src).innerHTML; it.append(el('span', null, nm)); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button');
  if (f && document.activeElement !== $('mzIn')) f.focus({ preventScroll: true });   /* escribiendo de memoria, el teclado sigue */
}
