
(() => {
'use strict';
const $ = (id) => document.getElementById(id);
const NF = new Intl.NumberFormat('es-MX');
const fmt = (n) => NF.format(n);
const plural = (n, one, many) => fmt(n) + ' ' + (n === 1 ? one : many);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

/* nombre, abreviatura, nombre en inglés (para enlaces), grupo, capítulos */
const BOOKS = [
['Génesis','Gn','Genesis',0,50],['Éxodo','Éx','Exodus',0,40],['Levítico','Lv','Leviticus',0,27],['Números','Nm','Numbers',0,36],['Deuteronomio','Dt','Deuteronomy',0,34],
['Josué','Jos','Joshua',1,24],['Jueces','Jue','Judges',1,21],['Rut','Rt','Ruth',1,4],['1 Samuel','1 S','1 Samuel',1,31],['2 Samuel','2 S','2 Samuel',1,24],['1 Reyes','1 R','1 Kings',1,22],['2 Reyes','2 R','2 Kings',1,25],['1 Crónicas','1 Cr','1 Chronicles',1,29],['2 Crónicas','2 Cr','2 Chronicles',1,36],['Esdras','Esd','Ezra',1,10],['Nehemías','Neh','Nehemiah',1,13],['Ester','Est','Esther',1,10],
['Job','Job','Job',2,42],['Salmos','Sal','Psalms',2,150],['Proverbios','Pr','Proverbs',2,31],['Eclesiastés','Ec','Ecclesiastes',2,12],['Cantares','Cnt','Song of Solomon',2,8],
['Isaías','Is','Isaiah',3,66],['Jeremías','Jer','Jeremiah',3,52],['Lamentaciones','Lm','Lamentations',3,5],['Ezequiel','Ez','Ezekiel',3,48],['Daniel','Dn','Daniel',3,12],['Oseas','Os','Hosea',3,14],['Joel','Jl','Joel',3,3],['Amós','Am','Amos',3,9],['Abdías','Abd','Obadiah',3,1],['Jonás','Jon','Jonah',3,4],['Miqueas','Miq','Micah',3,7],['Nahúm','Nah','Nahum',3,3],['Habacuc','Hab','Habakkuk',3,3],['Sofonías','Sof','Zephaniah',3,3],['Hageo','Hag','Haggai',3,2],['Zacarías','Zac','Zechariah',3,14],['Malaquías','Mal','Malachi',3,4],
['Mateo','Mt','Matthew',4,28],['Marcos','Mr','Mark',4,16],['Lucas','Lc','Luke',4,24],['Juan','Jn','John',4,21],['Hechos','Hch','Acts',4,28],
['Romanos','Ro','Romans',5,16],['1 Corintios','1 Co','1 Corinthians',5,16],['2 Corintios','2 Co','2 Corinthians',5,13],['Gálatas','Gá','Galatians',5,6],['Efesios','Ef','Ephesians',5,6],['Filipenses','Fil','Philippians',5,4],['Colosenses','Col','Colossians',5,4],['1 Tesalonicenses','1 Ts','1 Thessalonians',5,5],['2 Tesalonicenses','2 Ts','2 Thessalonians',5,3],['1 Timoteo','1 Ti','1 Timothy',5,6],['2 Timoteo','2 Ti','2 Timothy',5,4],['Tito','Tit','Titus',5,3],['Filemón','Flm','Philemon',5,1],['Hebreos','He','Hebrews',5,13],['Santiago','Stg','James',5,5],['1 Pedro','1 P','1 Peter',5,5],['2 Pedro','2 P','2 Peter',5,3],['1 Juan','1 Jn','1 John',5,5],['2 Juan','2 Jn','2 John',5,1],['3 Juan','3 Jn','3 John',5,1],['Judas','Jud','Jude',5,1],
['Apocalipsis','Ap','Revelation',6,22]
];
const NB = BOOKS.length, NCH = 1189, NT_FIRST = 39;
const GROUPS = ['Pentateuco','Históricos','Poéticos','Profetas','Evangelios y Hechos','Cartas','Apocalipsis'];
const TYPES = [
  { id: 0, name: 'AT ↔ NT', title: 'Entre el Antiguo y el Nuevo Testamento' },
  { id: 1, name: 'Dentro del AT', title: 'Entre capítulos del Antiguo Testamento' },
  { id: 2, name: 'Dentro del NT', title: 'Entre capítulos del Nuevo Testamento' }
];
const STEPS = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 50, 100];
const BIN_LO = [1, 3, 5, 8, 13, 21, 35, 61];
const BIN_LABELS = ['1–2', '3–4', '5–7', '8–12', '13–20', '21–34', '35–60', '61+'];
const binOf = (v) => { let k = 7; while (k > 0 && v < BIN_LO[k]) k--; return k; };
const RAMP = ['#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0f4a96', '#0e3d7e']; /* azul, pasos 100-700 */
const DEFAULTS = { minIdx: 2, mode: 'tipo', view: 'pasajes' };
const LIMIT = 20, TXT_MAX = 6, PRESS_MS = 500;   /* 20 referencias por versículo antes de «Ver las N»; en la vista compacta, hasta 6 versículos se ven con textos; medio segundo = mantener pulsado */
/* Filtro «Libros»: el libro del otro extremo de la conexión, por testamento, sección o libro */
const BGROUPS = [
  { id: 'at', name: 'Antiguo Testamento', en: 'el Antiguo Testamento', a: 0, z: 38 },
  { id: 'nt', name: 'Nuevo Testamento', en: 'el Nuevo Testamento', a: 39, z: 65 },
  { id: 'pent', name: 'Pentateuco', en: 'el Pentateuco', a: 0, z: 4 },
  { id: 'hist', name: 'Históricos', en: 'los libros históricos', a: 5, z: 16 },
  { id: 'poet', name: 'Poéticos', en: 'los libros poéticos', a: 17, z: 21 },
  { id: 'pmay', name: 'Profetas mayores', en: 'los profetas mayores', a: 22, z: 26 },
  { id: 'pmen', name: 'Profetas menores', en: 'los profetas menores', a: 27, z: 38 },
  { id: 'evan', name: 'Evangelios', en: 'los Evangelios', a: 39, z: 42 },
  { id: 'pablo', name: 'Cartas de Pablo', en: 'las cartas de Pablo', a: 44, z: 56 },
  { id: 'gen', name: 'Cartas generales', en: 'las cartas generales', a: 57, z: 64 },
  { id: 'apoc', name: 'Apocalipsis', en: 'Apocalipsis', a: 65, z: 65 }
];

/* ---------- datos ---------- */
let TOTAL = 0, NT_CH = 0, nrefs = 0;
let qN = 0, qf = null, qt = null, qv = null, qr = null, capState = 'idle';   /* referencias dentro de un mismo capítulo: solo «Pasajes» y «Capítulo» */
let chapVerses, chapStart, chapBook, chapNum, bookFirst, verseChap;
let rf, rt, rv, rr, cf, ct;
let tk = new Uint8Array(0), qk = new Uint8Array(0), tipState = 'idle';   /* clase de cada conexión: 0 temática, 1 eco verbal, 2 paralelo, 3 cita */
let ready = false;

/* Cuántos versículos tiene cada capítulo (1189 bytes, en base64): con esto se arma lo demás al abrir, sin esperar a las
   conexiones (unos 3 MB que solo usa Estudio) */
const CHV = 'HxkYGiAWGBYdICAUEhgVEBshJhIiGBRDIiMuFiMrNyAUHx0rJB4XFzkmIiIcIh8WIRoWGRYfFx4ZICMdCjMWHxskEBsZGiQfIRIoJRUrLiYSIxcjIyYdHysmERARIxMeJiQYFC8IOzkhIhAeJRsYISwXNy4iNiIzMR8bWRoXJCMQIS0pMg0gFh0jKR4ZEkEXHygQNio4HSINLiUdMSEZGhQdFiAgEh0XFhQWFRQXHhkWExMaRB0UHjQdDBIYERgPGxojGysXGCEPPwoSHDMJLSIQISQXHxgfKBkjORIoDxkUFB8NHx4wGRYXEhYcJBUWDBURFhsbDxkXNCMXOh4YKg8XHRYsGQwZCx8NGyAnDBkXHRINExsfJyElFx0hKxoWMycZNS4cIhImM0IcHSshIh8iIhguFSsdNRIZGywbIRQdJSQVFRkdJhQpJSUVGhQlFB42NxgrGlEoKCwOLygOER0rGxETCB4TIB8fICIVHhESERYOKhYSHxMXEBYPEw4TIgslFAwVGxwXCRskGxUhGSEbFwtGDRgRFhwkDywLFCAXExNJEiYnJC8fFhcPEQ4OChEgAxYNGhUbHhUWIxYUGRwWIxYQFR0dIh4RGQYOFxwZHygWISUQIRgpHhgiEQYMCAgMChEJFBIHCAYHBQsPMg4JDR8GChYMDgkLDBgLFhYcDCgWDRENCwUaEQsJDhQXEwkGBxcNCwsRDAgMCwoNFAcjJAUYFBwXCgwUSA0TEAgSDA0RBxI0ERAPBRcLDQwJCQUIHBYjLTArDR8HCgoJCBITAh2wBwgJBAgFBgUGCAgDEgMDFRoJCBgNCgcMDxUKFA4JBiEWIxsXIxskEiAfHBkjISEcGB0eHx0jIhwcGxwbIR8SGhYQFAwdERIUCg4REQsQEA0NDh8WGgYeDRkWFSIQBhYgCQ4OBxkGERkSFwwVDR0YIQkUGBEKFiYWCB8dGRwcGQ0PFhoLFw8MEQ0MFQ4VFgsMEwwZGBMlGR8fHiIWGhkXERsWFRUbFw8SDh4oCiYYFhEgGCgsGhYTIBUcEhASFg0eBRwHLycuQCIWFkIWFhwKGxERDhsSCxYZHBcXCD8YIA4xIB8xGxEVJBoVGhIgIR8PJhwXHTEaFBsfGRgXIxUxHiUfHBwbGxUtDQsXBRMPCxAOEQ8MDhAJFCAVDxAPDRsOEQ4PFREKCgsQDQwNDxAUDw0TERQTEg8UDxcVDQoOCw8OFxEMEQ4JFQ4REgYZFxEZMCIdIiYqHjI6JCccGyMeIi4uJzMuS0IULRwjKSs4JSYyNCEsJUgvFFA0JiwnMTI4Pio2OyMjIB8lKzAvJkc4NTMZJDYvRzU7KSo5MiYfGyEaKCofGRovGiUqDzwoKzAeGTQcKSgiHCkmKB4jGxsgLB8gHR8ZFRcZJyEVJBUOFyEbHxAXFQ0UKA0bISIfDSg6GBgREhIVEhAYDxIhFQ4YFR0fGhIXFhUgIRgeHhUXHRcZEgoUDRIcDBESFA8QEBkVEhoRFhAPDxkOEhMQDhQcDRwnKB0ZGxoSERQZGRYTDhUWEgodGBUVDQ4ZFB0WCw4REQ0VCxMREhQIFRIYFQ8bFQ==';
function buildStructure() {
  const bin = atob(CHV);
  if (bin.length !== NCH) throw new Error('Capítulos inconsistentes');
  chapVerses = new Uint8Array(NCH);
  for (let c = 0; c < NCH; c++) chapVerses[c] = bin.charCodeAt(c);
  chapStart = new Uint32Array(NCH + 1);
  for (let c = 0; c < NCH; c++) chapStart[c + 1] = chapStart[c] + chapVerses[c];
  TOTAL = chapStart[NCH];
  verseChap = new Uint16Array(TOTAL);
  for (let c = 0; c < NCH; c++) verseChap.fill(c, chapStart[c], chapStart[c + 1]);
  chapBook = new Uint8Array(NCH); chapNum = new Uint8Array(NCH); bookFirst = new Uint16Array(NB + 1);
  let c = 0;
  for (let b = 0; b < NB; b++) {
    bookFirst[b] = c;
    for (let k = 1; k <= BOOKS[b][4]; k++) { chapBook[c] = b; chapNum[c] = k; c++; }
  }
  bookFirst[NB] = c;
  if (c !== NCH) throw new Error('Capítulos inconsistentes');
  NT_CH = bookFirst[NT_FIRST];
}
/* Las conexiones (data/refs.b64.txt; las de un mismo capítulo y la clase de cada una, en archivos aparte) se bajan cuando
   hacen falta: al estudiar un pasaje o al abrir la hoja de un versículo; y, sin ahorro de datos, en segundo plano después
   del texto. refsState: 'idle', 'loading', 'ready' o 'error' (se reintenta al volver a pedirlas). */
let refsState = 'idle', refsP = null;
const RF_HI = { priority: 'high' }, RF_LO = { priority: 'low' };   /* lo que se espera, primero; lo de segundo plano, después */
function loadRefs(hi) {
  if (!refsP) {
    refsState = 'loading';
    const o = hi ? RF_HI : RF_LO, get = (u) => fetch(u, o).then((r) => (r.ok ? r.text() : null)).catch(() => null);
    const capText = get('data/refs-cap.b64.txt'), tipText = get('data/refs-clase.b64.txt');
    refsP = fetch('data/refs.b64.txt', o)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then(async (t) => {
        parseRefs(t);
        parseSameChapter(await capText);
        parseClase(await tipText);
        refsState = 'ready';
        if (ready) renderLegend();                      /* el filtro por clase (cita, paralelo, eco) ya se puede usar */
      })
      .catch((e) => { refsState = 'error'; refsP = null; throw e; });
  }
  return refsP;
}
function parseRefs(text) {
  const bin = atob(text.trim());                        /* binario compacto en base64 */
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const buf = bytes.buffer;
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== 0x46455258) throw new Error('Formato inesperado');
  const n = dv.getUint32(8, true);
  for (let c = 0; c < NCH; c++) if (bytes[12 + c] !== chapVerses[c]) throw new Error('Capítulos inconsistentes');
  let off = 12 + NCH; off += (4 - off % 4) % 4;
  rf = new Uint16Array(buf, off, n); off += 2 * n;
  rt = new Uint16Array(buf, off, n); off += 2 * n;
  rv = new Uint16Array(buf, off, n); off += 2 * n;
  rr = new Uint8Array(buf, off, n);
  cf = new Uint16Array(n); ct = new Uint16Array(n); tk = new Uint8Array(n);
  for (let i = 0; i < n; i++) { cf[i] = verseChap[rf[i]]; ct[i] = verseChap[rt[i]]; }
  nrefs = n;
}
/* Referencias dentro de un mismo capítulo: archivo aparte y pequeño (el mapa no las usa).
   Si no llega, «Pasajes» y «Capítulo» siguen funcionando con las demás y lo avisan. */
function parseSameChapter(text) {
  try {
    if (text == null) throw new Error('sin datos');
    const bin = atob(text.trim()), bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    if (bytes.length < 12 || dv.getUint32(0, true) !== 0x43535258) throw new Error('formato');   /* "XRSC" */
    const n = dv.getUint32(8, true);
    if (bytes.length !== 12 + 7 * n) throw new Error('tamaño');
    let off = 12;
    const f = new Uint16Array(bytes.buffer, off, n); off += 2 * n;
    const t = new Uint16Array(bytes.buffer, off, n); off += 2 * n;
    const v = new Uint16Array(bytes.buffer, off, n); off += 2 * n;
    const r = new Uint8Array(bytes.buffer, off, n);
    for (let i = 0; i < n; i++) if (f[i] >= TOTAL || t[i] >= TOTAL || verseChap[f[i]] !== verseChap[t[i]]) throw new Error('datos');
    qf = f; qt = t; qv = v; qr = r; qN = n; qk = new Uint8Array(n); capState = 'ready';
  } catch (_) { qN = 0; capState = 'error'; }
}

/* Clase de cada conexión (archivo aparte y pequeño: 2 bits por conexión, primero las de capítulos distintos y luego las del
   mismo capítulo, en el orden de refs y refs-cap). Si no llega, la lista funciona sin etiquetas y lo avisa. */
function parseClase(text) {
  try {
    if (text == null) throw new Error('sin datos');
    const bin = atob(text.trim()), n = bin.length, bytes = new Uint8Array(n);
    for (let i = 0; i < n; i++) bytes[i] = bin.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    if (n < 16 || dv.getUint32(0, true) !== 0x534c4358 || dv.getUint16(4, true) !== 1) throw new Error('formato');   /* "XCLS" v1 */
    const n1 = dv.getUint32(8, true), n2 = dv.getUint32(12, true);
    if (n1 !== nrefs || n !== 16 + Math.ceil((n1 + n2) / 4) || (capState === 'ready' && n2 !== qN)) throw new Error('tamaño');
    const get = (j) => (bytes[16 + (j >> 2)] >> (2 * (j & 3))) & 3;
    for (let i = 0; i < n1; i++) tk[i] = get(i);
    if (capState === 'ready') for (let i = 0; i < n2; i++) qk[i] = get(n1 + i);
    tipState = 'ready';
  } catch (_) { tk.fill(0); qk.fill(0); tipState = 'error'; }
}

const typeOf = (a, b) => { const ta = a < NT_CH ? 0 : 1, tb = b < NT_CH ? 0 : 1; return ta !== tb ? 0 : (ta === 0 ? 1 : 2); };

/* ---------- estado ---------- */
const state = { sel: -1, hover: -1, minIdx: DEFAULTS.minIdx, types: [true, true, true], kinds: [true, true, true, true], mode: DEFAULTS.mode, view: DEFAULTS.view };
const minVotes = () => STEPS[state.minIdx];

/* ---------- utilidades de pasajes ---------- */
const chapLabel = (c) => BOOKS[chapBook[c]][0] + ' ' + chapNum[c];
const verseNo = (v) => v - chapStart[verseChap[v]] + 1;
function refText(v, extra) {
  const c = verseChap[v]; let s = chapLabel(c) + ':' + verseNo(v);
  if (extra > 0) {
    const e = Math.min(TOTAL - 1, v + extra), c2 = verseChap[e];
    s += c2 === c ? '-' + verseNo(e) : '-' + chapNum[c2] + ':' + verseNo(e);
  }
  return s;
}
function bgUrl(c, v, extra) {
  const b = chapBook[c]; let q = BOOKS[b][2] + ' ' + chapNum[c];
  if (v != null) {
    q += ':' + verseNo(v);
    if (extra > 0) {
      const e = Math.min(TOTAL - 1, v + extra), c2 = verseChap[e];
      q += c2 === c ? '-' + verseNo(e) : '-' + chapNum[c2] + ':' + verseNo(e);
    }
  }
  return 'https://www.biblegateway.com/passage/?search=' + encodeURIComponent(q) + '&version=RVR1960';
}
const strip = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
const bookKeys = BOOKS.map((b, i) => ({ i, name: strip(b[0]).replace(/ /g, ''), abbr: strip(b[1]).replace(/ /g, '') }));
function findBook(q) {
  let h = bookKeys.find((k) => k.abbr === q || k.name === q);
  if (!h) h = bookKeys.find((k) => k.name.startsWith(q));
  if (!h) h = bookKeys.find((k) => k.abbr.startsWith(q));
  return h ? h.i : -1;
}
const slug = (c) => strip(BOOKS[chapBook[c]][0]).replace(/ /g, '-') + '-' + chapNum[c];

/* ---------- consulta de pasajes: «Juan 1:1-5, Hechos 5:14 y Ap. 21:10» ----------
   Cada trozo (separado por coma, punto y coma, «y» o «e») puede traer libro o heredar el anterior:
   «Juan 3:16-18, 36» = Juan 3:16-18 y Juan 3:36; «Mt 5:3-12; 6:9-13» = dos pasajes de Mateo; «Judas 3» = Judas 1:3. */
const PAS_MAX = 300;
const BOOK_ALIAS = { mc: 'Marcos', mrc: 'Marcos', flp: 'Filipenses', jc: 'Jueces', sl: 'Salmos', jr: 'Jeremías', jb: 'Job', rm: 'Romanos', gl: 'Gálatas', hb: 'Hebreos', stgo: 'Santiago' };
const PAS_SPLIT = /\s*(?:[;,]|\by\b|\be\b)\s*/i;
const SEG_RE = /^(?:((?:[1-3]\s*(?:ra|era|a|o|ro|er)?|i{1,3}\s)\s*[a-z]+|[a-z]+)\s*)?(.*)$/;
const NUM_RE = /^(\d{1,3})(?::(\d{1,3}))?(?:-(\d{1,3})(?::(\d{1,3}))?)?$/;
function normQuery(t) {
  return t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/cantar de los cantares/g, 'cantares').replace(/\b(?:san|s)\.?\s+(juan|mateo|marcos|lucas)\b/g, '$1')
    .replace(/[–—−]/g, '-').replace(/(\d)\s*\.\s*(\d)/g, '$1:$2')
    .replace(/[^a-z0-9:\-\s]/g, ' ').replace(/\s+/g, ' ').trim();
}
function resolveBook(t) {
  if (BOOK_ALIAS[t]) return BOOKS.findIndex((b) => b[0] === BOOK_ALIAS[t]);
  if (t.replace(/^\d/, '').length < 2 && !bookKeys.some((k) => k.abbr === t)) return -1;
  return findBook(t);
}
function parsePassages(text) {
  const out = { blocks: [], errors: [], notes: [] };
  let ctx = null;
  for (const raw of String(text || '').split(PAS_SPLIT)) {
    const seg = raw.trim(), q = normQuery(seg);
    if (!q) continue;
    const m = SEG_RE.exec(q);
    let b = -1;
    if (m[1]) {
      const t = m[1].replace(/^(i{1,3})\s+/, (_, r) => String(r.length)).replace(/^([1-3])\s*(?:ra|era|a|o|ro|er)?\s*/, '$1').replace(/\s+/g, '');
      b = resolveBook(t);
      if (b < 0) { out.errors.push('No reconozco el libro en «' + seg + '».'); ctx = null; continue; }
    } else if (!ctx) { out.errors.push('Falta el libro en «' + seg + '».'); continue; }
    else b = ctx.b;
    /* dos números separados por espacio = capítulo y versículo («Juan 3 16» = Juan 3:16); «3 - 4» sigue siendo un rango de capítulos */
    const spec = (m[2] || '').trim().replace(/^(\d{1,3})\s+(\d{1,3})/, '$1:$2').replace(/\s+/g, ''), nCh = BOOKS[b][4], name = BOOKS[b][0];
    let c1, c2, v1 = 0, v2 = 0, verse = false;
    if (!spec) {
      if (nCh !== 1) { out.errors.push('Falta el capítulo en «' + seg + '» (por ejemplo, «' + name + ' 1»).'); continue; }
      c1 = c2 = 1;                                                     /* Abdías, Filemón, 2 y 3 Juan, Judas */
    } else {
      const k = NUM_RE.exec(spec);
      if (!k) { out.errors.push('No entendí «' + seg + '».'); continue; }
      const n1 = +k[1], n3 = k[3] ? +k[3] : 0;
      if (k[2]) { c1 = n1; v1 = +k[2]; verse = true; if (k[4]) { c2 = n3; v2 = +k[4]; } else if (k[3]) { c2 = c1; v2 = n3; } else { c2 = c1; v2 = v1; } }
      else if (k[4]) { c1 = n1; v1 = 1; c2 = n3; v2 = +k[4]; verse = true; }
      else if (!m[1] && ctx && ctx.verse) { c1 = c2 = ctx.c; v1 = n1; v2 = k[3] ? n3 : n1; verse = true; }   /* «…3:16, 18» */
      else if (nCh === 1) { c1 = c2 = 1; v1 = n1; v2 = k[3] ? n3 : n1; verse = true; }                   /* «Judas 3» */
      else { c1 = n1; c2 = k[3] ? n3 : n1; }                                                              /* capítulos */
    }
    if (c2 < c1 || (c2 === c1 && v2 < v1)) { [c1, c2] = [c2, c1]; [v1, v2] = [v2, v1]; }
    if (c1 < 1 || c1 > nCh) { out.errors.push('«' + seg + '» no existe: ' + name + ' tiene ' + plural(nCh, 'capítulo', 'capítulos') + '.'); continue; }
    if (c2 > nCh) { out.notes.push(name + ' tiene ' + plural(nCh, 'capítulo', 'capítulos') + '; se tomó hasta el ' + nCh + '.'); c2 = nCh; if (verse) v2 = chapVerses[bookFirst[b] + nCh - 1]; }
    const h1 = bookFirst[b] + c1 - 1, h2 = bookFirst[b] + c2 - 1;
    let a, z;
    if (verse) {
      if (v1 < 1 || v1 > chapVerses[h1]) { out.errors.push('«' + seg + '» no existe: ' + chapLabel(h1) + ' tiene ' + plural(chapVerses[h1], 'versículo', 'versículos') + '.'); continue; }
      if (v2 > chapVerses[h2]) { out.notes.push(chapLabel(h2) + ' tiene ' + plural(chapVerses[h2], 'versículo', 'versículos') + '; se tomó hasta el ' + chapVerses[h2] + '.'); v2 = chapVerses[h2]; }
      a = chapStart[h1] + v1 - 1; z = chapStart[h2] + v2 - 1;
    } else { a = chapStart[h1]; z = chapStart[h2] + chapVerses[h2] - 1; }
    const label = verse ? refText(a, z - a) : nCh === 1 ? name : c1 === c2 ? chapLabel(h1) : name + ' ' + c1 + '-' + c2;
    if (!out.blocks.some((x) => x.v0 === a && x.v1 === z)) out.blocks.push({ v0: a, v1: z, label, whole: !verse });
    ctx = { b, c: c2, verse };
  }
  let total = 0; const kept = [];
  for (const blk of out.blocks) {
    const n = blk.v1 - blk.v0 + 1;
    if (total + n > PAS_MAX) {
      const left = PAS_MAX - total;
      if (left > 0) kept.push({ v0: blk.v0, v1: blk.v0 + left - 1, label: refText(blk.v0, left - 1), whole: false });
      out.notes.push('La consulta es muy larga: se analizan los primeros ' + PAS_MAX + ' versículos.');
      break;
    }
    kept.push(blk); total += n;
  }
  out.blocks = kept;
  return out;
}
const pasLabel = (blocks) => blocks.map((b) => b.label).join('; ');
/* enlace: #juan-1:1-5,hechos-5:14 o #isaias-53 (también se entienden #pasajes/… y #isaias-53/lista de enlaces anteriores) */
function pasHash(blocks) {
  return blocks.map((b) => {
    const name = BOOKS[chapBook[verseChap[b.v0]]][0], spec = b.label.length > name.length ? b.label.slice(name.length + 1) : '';
    return strip(name).replace(/ /g, '-') + (spec ? '-' + spec : '');
  }).join(',');
}
function pasHashText() {
  let t = (location.hash || '').replace(/^#/, '');
  if (!t || t === 'fuentes' || /^(estudio|memorizar|e|m)=/.test(t)) return null;   /* #estudio=… y #memorizar=… los abre su propio código */
  try { t = decodeURIComponent(t); } catch (_) { /* se usa tal cual */ }
  if (/^buscar=/.test(t)) { const q = t.slice(7).trim(); return q ? '«' + q + '»' : null; }   /* búsqueda de palabras */
  if (/^palabra=/.test(t)) return wordQuery(t.slice(8));                                    /* concordancia: #palabra=H1121 */
  t = t.replace(/^pasajes\/?/, '').replace(/\/[a-z]+$/, '');
  if (!t) return null;
  return t.split(',').map((p) => { const k = /^([a-z0-9-]+?)(?:-(\d[\d:-]*))?$/.exec(p.trim()); return k ? k[1].replace(/-/g, ' ') + (k[2] ? ' ' + k[2] : '') : p.trim(); }).filter(Boolean).join('; ');
}

/* ---------- tokens de color (desde el CSS) ---------- */
let tokens = null;
function readTokens() {
  const cs = getComputedStyle(document.documentElement);
  const g = (n) => cs.getPropertyValue(n).trim();
  tokens = { dark: g('--dark') === '1' };
  tokens.ramp = tokens.dark ? RAMP.slice().reverse() : RAMP.slice();
}
const cssColorFor = (type, maxVotes) => state.mode === 'tipo' ? 'var(--series-' + (type + 1) + ')' : tokens.ramp[binOf(maxVotes)];

/* ---------- textos y leyenda ---------- */
let viewCounts = [0, 0, 0];                              /* referencias de la consulta actual por tipo (con los votos mínimos; los tipos ocultos también cuentan) */
function renderPlotHead() {        /* número de votos mínimos junto al control */
  const v = minVotes();
  $('votesOut').textContent = v;
  $('votes').setAttribute('aria-valuetext', v === 1 ? '1 voto o más' : v + ' votos o más');
}
function updateLegendCounts() {
  document.querySelectorAll('#kinds .chip').forEach((b) => { const n = b.querySelector('.n'); if (n) n.textContent = fmt(kindCounts[+b.dataset.k]); });
}
/* Relación entre los dos textos: se calcula fuera de la página (ver «Fuentes y método») y aquí solo se muestra y se filtra */
const KINDS = [
  { id: 3, name: 'Cita', tag: 'cita', plural: 'citas', txt: 'el Nuevo Testamento reproduce palabras de este texto del Antiguo.' },
  { id: 2, name: 'Paralelo', tag: 'paralelo', plural: 'paralelos', txt: 'los dos textos dicen casi lo mismo: relato paralelo, texto repetido o fórmula.' },
  { id: 1, name: 'Eco verbal', tag: 'eco', plural: 'ecos verbales', txt: 'comparten palabras o una expresión poco común. Puede ser una alusión o solo vocabulario parecido.' },
  { id: 0, name: 'Temática', tag: '', plural: 'temáticas', txt: 'no comparten palabras suficientes; la relación es de tema o de contexto.' }
];
const KBY = []; for (const k of KINDS) KBY[k.id] = k;
let kindCounts = [0, 0, 0, 0];
const joinY = (a) => (a.length > 1 ? a.slice(0, -1).join(', ') + ' y ' + a[a.length - 1] : a.join(''));
const kindsFilterText = () => (tipState === 'ready' && !state.kinds.every(Boolean) ? 'solo ' + joinY(KINDS.filter((k) => state.kinds[k.id]).map((k) => k.plural)) : '');
function renderKinds() {
  const box = $('kinds'), hadFocus = box.contains(document.activeElement) ? document.activeElement.dataset.k : null;
  box.textContent = '';
  box.hidden = tipState !== 'ready';
  if (box.hidden) return;
  box.append(el('span', 'lg-t', 'Relación'));
  for (const k of KINDS) {
    const b = el('button', 'chip'); b.type = 'button'; b.dataset.k = String(k.id);
    b.setAttribute('aria-pressed', String(state.kinds[k.id]));
    b.title = k.name + ': ' + k.txt + (state.kinds[k.id] ? ' Clic para ocultar.' : ' Clic para mostrar.');
    if (k.tag) b.append(el('span', 'km k' + k.id));
    b.append(el('span', null, k.name), el('span', 'n', fmt(kindCounts[k.id])));
    b.addEventListener('click', () => {
      state.kinds[k.id] = !state.kinds[k.id];
      if (!state.kinds.some(Boolean)) state.kinds[k.id] = true;
      renderKinds(); refreshView();
      const nb = box.querySelector('.chip[data-k="' + k.id + '"]'); if (nb) nb.focus();
    });
    box.append(b);
  }
  const q = el('button', 'linkbtn', '¿Qué significa?'); q.type = 'button'; q.addEventListener('click', openSources);
  box.append(q);
  if (hadFocus != null) { const nb = box.querySelector('.chip[data-k="' + hadFocus + '"]'); if (nb) nb.focus(); }
}
function renderLegend() { renderKinds(); }   /* «Testamentos» se cambió por el filtro «Libros» */

/* ---------- texto de las citas: Reina-Valera 1909 o Biblia en Español Sencillo (las dos de dominio público) ----------
   Las dos tienen una línea por versículo con la numeración de la King James. vtext es el texto que se ve: el de la versión
   elegida en el botón de la versión (la BES, si no se ha elegido); con «Las dos», la RV1909, y bajo el versículo que se estudia también la BES. Cada versión se baja una vez. */
const VERS = { rv: { dir: 'data/rv1909/', name: 'Reina-Valera 1909', short: 'RV1909' }, bes: { dir: 'data/bes/', name: 'Biblia en Español Sencillo', short: 'BES' } };
const VER_KEY = 'conexiones-biblia-traduccion';
function savedVer() {                                 /* si todavía no se ha elegido una versión, la BES */
  try { const v = localStorage.getItem(VER_KEY); return v === 'rv' || v === 'ambas' ? v : 'bes'; } catch (_) { return 'bes'; }
}
let verPref = savedVer();
const mainVer = () => (verPref === 'bes' ? 'bes' : 'rv');
const verShort = () => VERS[mainVer()].short, verName = () => VERS[mainVer()].name;
/* Cada versión se baja por libros (data/bes/01.txt … 66.txt): primero lo que se va a leer y después, en segundo plano y
   de cuatro en cuatro, los demás. VB: lo que ya llegó (cada versículo en su lugar); VT, cuando ya llegaron todos. Leer un
   pasaje, memorizarlo o ver la hoja de un versículo solo esperan a sus libros; buscar y lo demás, al texto completo. */
const VT = { rv: null, bes: null }, VP = { rv: null, bes: null }, VB = { rv: null, bes: null }, BK = { rv: null, bes: null }, BP = { rv: [], bes: [] };
const bookOfV = (v) => chapBook[verseChap[Math.max(0, Math.min(TOTAL - 1, v))]];
/* los libros de los versículos v0…v1 y, si el pasaje termina un libro, también el siguiente (para saber dónde termina el
   último renglón: la RV1909 a veces junta dos versículos en uno; ningún libro empieza con uno vacío) */
function booksOf(v0, v1) { const a = []; for (let b = bookOfV(v0); b <= bookOfV(v1 + 1); b++) a.push(b); return a; }
const hasBooks = (k, bs) => !!VT[k] || (!!BK[k] && bs.every((b) => BK[k][b] === 1));
const txOf = (k) => VT[k] || VB[k];
function loadBook(k, b, hi) {
  if (!BP[k][b]) {
    if (!VB[k]) { VB[k] = new Array(TOTAL); BK[k] = new Uint8Array(NB); }
    BP[k][b] = fetch(VERS[k].dir + String(b + 1).padStart(2, '0') + '.txt', hi ? RF_HI : RF_LO)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => {
        const a = t.split('\n'), v0 = chapStart[bookFirst[b]], n = chapStart[bookFirst[b + 1]] - v0;
        if (a.length !== n) throw new Error('texto incompleto');
        const T = VB[k]; for (let i = 0; i < n; i++) T[v0 + i] = a[i];
        BK[k][b] = 1;
      }, (e) => { BP[k][b] = null; throw e; });
  }
  return BP[k][b];
}
const loadBooks = (k, bs, hi) => Promise.all(bs.map((b) => loadBook(k, b, hi)));
function loadText(k, first) {                           /* toda la versión; first: los libros que van primero */
  if (!VP[k]) {
    VP[k] = new Promise((ok, ko) => {
      const order = [...new Set([...(first || []), ...BOOKS.map((_, b) => b)])];
      let i = 0, busy = 0, bad = false;
      const next = () => {
        if (bad) return;
        if (i >= order.length) { if (!busy) { VT[k] = VB[k]; ok(VT[k]); } return; }
        const b = order[i++]; busy++;
        loadBook(k, b, false).then(() => { busy--; next(); }, (e) => { busy--; if (!bad) { bad = true; VP[k] = null; ko(e); } });
      };
      for (let j = 0; j < 4; j++) next();
    });
  }
  return VP[k];
}
/* Palabras de Dios, del Ángel de Jehová y de Jesús en rojo. data/rojo.txt: un renglón por versión («rv:…», «bes:…»);
   cada entrada, separada por «;», es el salto desde el versículo anterior (base 36) y, si no es el versículo entero,
   «:inicio-fin,…» (posiciones de letras en base 36, fin exclusivo). Lo armó un programa con Glyssen (SIL y Faith Comes
   By Hearing, MIT) y MACULA Quotation and Speaker Data (Clear Bible, CC BY 4.0): en los diálogos es aproximado.
   El rojo se pinta siempre (si llegaron los datos) y se apaga con una clase en <html>: así el cambio es inmediato. */
const WJ_KEY = 'conexiones-biblia-letra-roja';
const WJ = { rv: null, bes: null };
let wjP = null, wjSettled = false, wjOn = (() => { try { return localStorage.getItem(WJ_KEY) !== '0'; } catch (_) { return true; } })();
function wjLoad() {
  if (!wjP) {
    wjP = fetch('data/rojo.txt')
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => {
        for (const line of t.split('\n')) {
          const c = line.indexOf(':'), k = line.slice(0, c);
          if (c < 0 || !(k in WJ)) continue;
          const m = new Map(); let v = 0;
          for (const e of line.slice(c + 1).split(';')) {
            if (!e) continue;
            const j = e.indexOf(':');
            v += parseInt(j < 0 ? e : e.slice(0, j), 36);
            m.set(v, j < 0 ? 1 : e.slice(j + 1).split(',').map((x) => x.split('-').map((y) => parseInt(y, 36))));
          }
          WJ[k] = m;
        }
      }, (e) => { wjP = null; throw e; });
    wjP.then(() => { wjSettled = true; }, () => { wjSettled = true; });   /* llegó (o no): lo que espera al texto ya no lo espera */
  }
  return wjP;
}
/* el texto del versículo v (versión k) en nodos, con lo que dice Dios en <span class="wj">. nodes: el texto tal cual o
   ya con sus marcas (<mark>), desde la letra off del versículo */
function wjNodes(k, v, nodes, off = 0) {
  const f = document.createDocumentFragment();
  f.append(...nodes);
  const m = WJ[k], sp = m && m.get(v);
  if (!sp) return f;
  const tw = document.createTreeWalker(f, NodeFilter.SHOW_TEXT), ns = [];
  for (let n = tw.nextNode(); n; n = tw.nextNode()) ns.push(n);
  let pos = off;
  for (const n of ns) {
    const s = n.nodeValue, a0 = pos, b0 = pos + s.length;
    pos = b0;
    const cuts = sp === 1 ? [[a0, b0]] : sp.map(([a, b]) => [Math.max(a, a0), Math.min(b, b0)]).filter(([a, b]) => b > a);
    if (!cuts.length) continue;
    const g = document.createDocumentFragment(); let last = a0;
    for (const [a, b] of cuts) {
      if (a > last) g.append(s.slice(last - a0, a - a0));
      g.append(el('span', 'wj', s.slice(a - a0, b - a0)));
      last = b;
    }
    if (last < b0) g.append(s.slice(last - a0));
    n.replaceWith(g);
  }
  return f;
}
function applyWj(on, save) {
  wjOn = on;
  document.documentElement.classList.toggle('wj-off', !on);
  if (save) { try { localStorage.setItem(WJ_KEY, on ? '1' : '0'); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  document.querySelectorAll('[data-wj]').forEach((b) => b.setAttribute('aria-checked', String(on)));
}
applyWj(wjOn, false);
/* Con un menú abierto (⋮, «Aa», la versión, la velocidad o la voz de la lectura en voz alta), tocar fuera de él solo
   lo cierra: ese toque no hace nada más (no abre un versículo, no sigue un enlace, no copia ni pone el cursor).
   Se atiende antes que todo lo demás (en la ventana, al capturar) y se ignora el resto de ese mismo toque.
   Si el dedo se desliza, la página se desplaza como siempre. */
const MENUS = [['lsMenu', () => setMenu(false)], ['sizeMenu', () => setSizeMenu(false)], ['verMenu', () => setVerMenu(false)],
  ['ttsRates', () => setRateMenu(false)], ['ttsVoices', () => setVoiceMenu(false)]];
let menuEat = 0;                                        /* desde cuándo se ignora el toque que cerró un menú */
window.addEventListener('pointerdown', (e) => {
  menuEat = 0;
  const open = MENUS.filter(([id]) => { const m = document.getElementById(id); return m && !m.hidden; });
  if (!open.length || open.some(([id]) => document.getElementById(id).contains(e.target))) return;
  for (const [, close] of open) close();
  menuEat = performance.now();
  e.stopImmediatePropagation();
  if (e.pointerType === 'mouse') e.preventDefault();     /* con ratón: tampoco mueve el foco ni empieza a seleccionar */
}, true);
for (const t of ['touchstart', 'touchend', 'pointerup', 'mousedown', 'mouseup', 'click', 'auxclick', 'dblclick', 'contextmenu']) {
  window.addEventListener(t, (e) => {
    if (!menuEat) return;
    if (performance.now() - menuEat > 1500) { menuEat = 0; return; }
    e.stopImmediatePropagation();
    if (t !== 'touchstart' && t !== 'pointerup' && e.cancelable) e.preventDefault();   /* sin clic, sin enlace, sin teclado */
    if (t === 'click' || t === 'contextmenu') menuEat = 0;
  }, { capture: true, passive: t === 'touchstart' });
}
window.addEventListener('pointercancel', () => { menuEat = 0; }, true);   /* se deslizó: era desplazamiento */
let vtext = null, vstate = 'idle', vprom = null;
function loadVerseText() {
  if (!vprom) {
    vstate = 'loading';
    const k = mainVer();
    if (verPref === 'ambas') loadText('bes').then(() => { if (vstate === 'ready') fillOwnAll(); }, () => {});   /* la segunda versión no detiene a la primera */
    vprom = Promise.all([loadText(k, rdBooks()), wjLoad().catch(() => null)]).then(([a]) => { vtext = a; vstate = 'ready'; textReady(); }).catch(() => { vstate = 'error'; });   /* el rojo llega junto con el texto (si falla, el texto va sin él) */
  }
  return vprom;
}
/* llegó toda la Biblia: lo que solo esperaba por eso (Copiar el texto en Lectura; en Memorizar, «+» al final de un libro) */
function textReady() {
  if (!ready) return;
  if (rd.on) { syncCopy(); syncMenuItems(); }
  if ($('mzDlg').open && mz.it) mzOptsSync();
}
/* los libros del pasaje que se ve (para bajarlos primero) */
function rdBooks() {
  const a = [];
  for (const b of pas.blocks) for (const k of booksOf(b.v0, b.v1)) if (!a.includes(k)) a.push(k);
  return a;
}
/* cambiar de versión: se baja si hace falta y se redibuja la lista en el mismo lugar */
function applyVer(k, save) {
  if (save) { try { localStorage.setItem(VER_KEY, k); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  document.querySelectorAll('#verMenu [data-ver], #lsMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));
  if (k === verPref) return;
  verPref = k;
  syncVerBtn();
  const m = mainVer();
  hideVtip();
  const done = () => {
    if (verPref !== k || mainVer() !== m) return;
    const same = vtext === VT[m];
    vtext = VT[m]; vstate = 'ready'; vprom = Promise.resolve();
    if (!same) { vnorm = null; vflat = null; }          /* la búsqueda se hace en la versión que se ve */
    if (!ready || !(pas.text || ls.cur)) return;
    const y = window.scrollY;
    renderLista();
    window.scrollTo(0, y);
    sr.textContent = 'Texto: ' + (k === 'ambas' ? 'Reina-Valera 1909 y Biblia en Español Sencillo' : verName()) + '.';
  };
  if (k === 'ambas') loadText('bes').then(() => { if (verPref === 'ambas' && vstate === 'ready') fillOwnAll(); }, () => toast('No se pudo cargar la Biblia en Español Sencillo. Revisa la conexión.'));
  if (VT[m]) done();
  else {
    toast('Cargando la ' + VERS[m].name + '…');
    loadText(m).then(done, () => toast('No se pudo cargar la ' + VERS[m].name + '. Revisa la conexión.'));
  }
}
/* texto de la BES de un pasaje (para «Las dos» al compartir) */
function besText(v, x) {
  const e = Math.min(TOTAL - 1, v + x), parts = [];
  let used = 0;
  for (let i = v; i <= e; i++) {
    const t = VT.bes && VT.bes[i];
    if (!t) continue;
    if (parts.length && (parts.length >= 8 || used + t.length > 700)) { parts.push('[…]'); break; }
    parts.push((e > v ? '[' + rowLabel(i, i, verseChap[v]) + '] ' : '') + t);
    used += t.length;
  }
  return parts.join(' ');
}
/* etiqueta de un grupo de versículos KJV que la RV1909 trae en una sola fila (a..b, índices globales) */
function rowLabel(a, b, prevCh) {
  const ca = verseChap[a], cb = verseChap[b];
  let s = (ca !== prevCh ? chapNum[ca] + ':' : '') + verseNo(a);
  if (b > a) s += '–' + (cb !== ca ? chapNum[cb] + ':' : '') + verseNo(b);
  return s;
}
function buildVerses(v, x, maxRows = 8, maxChars = 700) {
  const e = Math.min(TOTAL - 1, v + x);
  let s = v;
  while (s > 0 && !vtext[s] && v - s < 14) s--;          /* si la RV1909 lo junta con el anterior, se parte de esa fila */
  const frag = document.createDocumentFragment();
  let prevCh = verseChap[v], used = 0, shown = 0, i = s, cut = -1;
  while (i <= e) {
    let j = i + 1;
    while (j < TOTAL && !vtext[j]) j++;
    const txt = vtext[i];
    if (!txt) { i = j; continue; }
    if (shown > 0 && (shown >= maxRows || used + txt.length > maxChars)) { cut = i; break; }
    const p = el('p', 'vs');
    p.append(el('sup', null, rowLabel(i, j - 1, prevCh)), wjNodes(mainVer(), i, [txt]));
    frag.append(p);
    prevCh = verseChap[j - 1]; used += txt.length; shown++; i = j;
  }
  if (!shown) frag.append(el('p', 'vmsg', 'La ' + verShort() + ' no tiene texto propio para este versículo.'));
  if (cut >= 0) frag.append(el('p', 'vmsg', '… y ' + plural(e - cut + 1, 'versículo más', 'versículos más') + '.'));
  return frag;
}
const vtip = el('div', 'vtip'); vtip.id = 'vtip'; vtip.setAttribute('role', 'tooltip'); vtip.hidden = true;
document.body.append(vtip);
let vFor = null, vTimer = 0, vShow = 0, vShownAt = 0;   /* vTimer: cerrar con retraso; vShow: abrir con retraso (al pasar el cursor) */
/* La ventana muestra juntos los dos extremos de la conexión para compararlos: arriba el versículo del capítulo
   (el que se analiza) y abajo el pasaje conectado. Si el lado del capítulo es un rango largo, se muestra solo su inicio. */
function fillVtip(a) {
  vtip.textContent = '';
  /* barra: ‹ anterior · posición · siguiente › (entre las citas de la misma lista) y cerrar */
  const seq = navSeq(a), k = seq ? seq.indexOf(a) : -1, bar = el('div', 'vnav');
  if (seq && seq.length > 1 && k >= 0) {
    const pb = el('button', 'vnb', '‹'), nb = el('button', 'vnb', '›');
    pb.type = nb.type = 'button'; pb.dataset.d = '-1'; nb.dataset.d = '1';
    pb.setAttribute('aria-label', 'Cita anterior'); nb.setAttribute('aria-label', 'Cita siguiente');
    pb.disabled = k === 0; nb.disabled = k === seq.length - 1;
    bar.append(pb, el('span', 'vpos', fmt(k + 1) + ' de ' + fmt(seq.length)), nb);
  }
  const xb = el('button', 'vx'); xb.innerHTML = XI_SVG; xb.type = 'button'; xb.setAttribute('aria-label', 'Cerrar');
  bar.append(xb); vtip.append(bar);
  const coin = vstate === 'ready' && tipState === 'ready' && a.dataset.k !== undefined ? el('p', 'vcoin') : null;   /* clase de la conexión, siempre a la vista */
  if (coin) vtip.append(coin);
  const me = { v: +a.dataset.v, x: +a.dataset.x, t: a.dataset.t || a.textContent, cls: 'vblk me', own: !!a.dataset.mine };
  const parts = [me];
  if (a.dataset.pv !== undefined) {
    const pv = +a.dataset.pv, px = +a.dataset.px;
    const pair = { v: pv, x: px, t: refText(pv, px), cls: 'vblk pair', own: !a.dataset.mine };
    if (a.dataset.gv !== undefined) {           /* en «Pasajes»: se compara con el versículo consultado, aunque la conexión abarque más */
      const gv = +a.dataset.gv;
      Object.assign(pair, { v: gv, x: 0, t: refText(gv, 0), note: 'La conexión abarca ' + refText(pv, px) + '.' });
    }
    if (pair.own) parts.unshift(pair); else parts.push(pair);
  }
  const ready = vstate === 'ready', blks = [];
  parts.forEach((q, i) => {
    if (i) { const sep = el('div', 'vsep', '↔'); sep.setAttribute('aria-hidden', 'true'); vtip.append(sep); }
    const d = el('div', q.cls);
    d.append(el('div', 'vt', q.t));
    if (q.note) d.append(el('p', 'vmsg vnote', q.note));
    if (ready) d.append(q.own && q.x > 0 ? buildVerses(q.v, q.x, 3, 360) : buildVerses(q.v, q.x));
    vtip.append(d); blks.push(d);
  });
  if (coin) {
    const k = KBY[+a.dataset.k] || KBY[0], nh = ready && blks.length === 2 ? markShared(blks[0], blks[1]) : 0;
    coin.append(el('b', null, k.name), document.createTextNode(' · ' + k.txt + (nh ? ' Palabras en común resaltadas.' : '')));
  }
  if (!ready) vtip.append(el('p', 'vmsg', vstate === 'error' ? 'No se pudo cargar el texto. Usa el enlace para leer el pasaje en la RVR1960.' : 'Cargando el texto…'));
  const go = el('button', 'vgo', 'Ir a ' + me.t); go.type = 'button'; go.dataset.go = me.t;   /* abre ese pasaje con sus propias referencias */
  vtip.append(go);
  const src = el('div', 'vsrc');
  const link = el('a', null, 'Leer en la RVR1960 ↗'); link.href = a.href; link.target = '_blank'; link.rel = 'noopener noreferrer';
  src.append(el('span', null, verName() + ' · dominio público'), link);
  vtip.append(src);
}
/* Con el panel a la derecha, la ventana va a su izquierda (sobre la lista) para no tapar las demás citas.
   En una sola columna va arriba de la cita, porque la lista se recorre hacia abajo; si arriba no cabe, abajo. */
function placeVtip(a) {
  const r = a.getBoundingClientRect();
  const panel = a.closest('.panel'), pr = panel ? panel.getBoundingClientRect() : null;
  const vw = document.documentElement.clientWidth, vh = window.innerHeight, GAP = 12;
  vtip.hidden = false; vtip.style.left = '0px'; vtip.style.top = '0px'; vtip.style.maxWidth = ''; vtip.style.maxHeight = '';
  const room = pr ? pr.left - GAP - 8 : 0;
  if (room >= 260) {
    vtip.style.maxWidth = Math.min(420, room) + 'px';
    const w = vtip.offsetWidth, h = vtip.offsetHeight;
    vtip.style.left = Math.max(8, pr.left - GAP - w) + 'px';
    vtip.style.top = Math.min(Math.max(8, r.top - 12), Math.max(8, vh - h - 8)) + 'px';
    return;
  }
  const w = vtip.offsetWidth; let h = vtip.offsetHeight;
  const left = Math.min(Math.max(8, r.left), Math.max(8, vw - w - 8));
  const above = r.top - 16, below = vh - r.bottom - 16;          /* espacio libre arriba y abajo de la cita */
  const up = h <= above || (h > below && above >= below);        /* arriba si cabe; si no cabe en ningún lado, donde haya más espacio */
  const space = up ? above : below;
  if (h > space) { vtip.style.maxHeight = Math.max(120, space) + 'px'; h = vtip.offsetHeight; }   /* nunca tapa su propia cita: se acorta y se desplaza por dentro */
  vtip.style.left = left + 'px'; vtip.style.top = Math.max(8, up ? r.top - 8 - h : r.bottom + 8) + 'px';
}
/* keep: al pasar a la cita anterior o siguiente, la ventana se queda donde está (los botones no se mueven bajo el dedo) */
function showVtip(a, keep) {
  clearTimeout(vTimer); clearTimeout(vShow);
  if (!a.isConnected) return;                           /* la cita ya no existe (p. ej., la lista se volvió a dibujar) */
  if (vFor && vFor !== a) vFor.removeAttribute('aria-describedby');
  vFor = a; vShownAt = performance.now(); a.setAttribute('aria-describedby', 'vtip');
  if (vstate === 'error') vprom = null;                 /* si falló la descarga, se reintenta con la siguiente interacción */
  const p = loadVerseText();
  const put = () => { fillVtip(a); if (keep) keepVtip(keep); else placeVtip(a); };
  put();
  if (vstate !== 'ready') p.then(() => { if (vFor === a && !vtip.hidden) put(); });
}
function keepVtip(keep) {
  const vw = document.documentElement.clientWidth, vh = window.innerHeight;
  vtip.hidden = false; vtip.style.maxHeight = ''; vtip.style.left = keep.left; vtip.style.top = keep.top;
  const w = vtip.offsetWidth, h = vtip.offsetHeight;
  let left = parseFloat(keep.left) || 8, top = parseFloat(keep.top) || 8;
  if (left + w > vw - 8) left = Math.max(8, vw - 8 - w);
  if (top + h > vh - 8) {                               /* más alta que el espacio de abajo: se acorta; si quedaría muy chica, sube */
    if (vh - 8 - top >= 220) vtip.style.maxHeight = (vh - 8 - top) + 'px';
    else { top = Math.max(8, vh - 8 - h); vtip.style.maxHeight = (vh - 16) + 'px'; }
  }
  vtip.style.left = left + 'px'; vtip.style.top = top + 'px';
}
/* citas visibles de la misma lista, en orden; en el panel, solo las del mismo lado (capítulo o conectadas) */
function navSeq(a) {
  const host = a && a.closest ? a.closest('#listBody') : null;
  if (!host) return null;
  const mine = !!a.dataset.mine;
  return [...host.querySelectorAll('a.cite')].filter((x) => !!x.dataset.mine === mine && !x.closest('.ls-grp.closed'));   /* sin las de versículos contraídos */
}
function navVtip(d) {
  if (!vFor || vtip.hidden) return;
  const seq = navSeq(vFor); if (!seq) return;
  const k = seq.indexOf(vFor), n = k + d;
  if (k < 0 || n < 0 || n >= seq.length) return;
  const a = seq[n], kb = document.activeElement === vFor;
  const keep = { left: vtip.style.left, top: vtip.style.top };
  a.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  showVtip(a, keep);
  if (kb) a.focus({ preventScroll: true });            /* con teclado, el foco acompaña a la ventana */
}
function hideVtip() {
  clearTimeout(vTimer);
  if (vFor) { vFor.removeAttribute('aria-describedby'); vFor = null; }
  vtip.hidden = true;
}
const scheduleHide = () => { clearTimeout(vShow); clearTimeout(vTimer); vTimer = setTimeout(hideVtip, 160); };
/* une las dos citas de una conexión; own = la del capítulo seleccionado (el versículo que se analiza) */
function pairCites(own, other) {
  own.dataset.mine = '1';
  own.dataset.pv = other.dataset.v; own.dataset.px = other.dataset.x;
  other.dataset.pv = own.dataset.v; other.dataset.px = own.dataset.x;
}
function citeLink(c, v, x) {
  const a = el('a', 'cite', refText(v, x));
  a.href = bgUrl(c, v, x); a.target = '_blank'; a.rel = 'noopener noreferrer';
  a.dataset.v = String(v); a.dataset.x = String(x || 0); a.dataset.t = a.textContent;
  return a;
}
/* Ratón: pasar el cursor abre la ventana y el clic abre el enlace. Pantalla táctil: tocar una cita solo abre o cierra
   la ventana, y el enlace al sitio externo va dentro de ella. Se decide en cada gesto según lo que lo produjo, no por el
   tipo de aparato: hay celulares que dicen tener «mouse» (p. ej. los que traen lápiz) y computadoras con pantalla táctil. */
const PE = 'PointerEvent' in window;
let lastTouch = -1e9;                                    /* hora del último contacto con la pantalla */
const byMouse = (e) => (e.pointerType ? e.pointerType === 'mouse' : performance.now() - lastTouch > 1000);
const byTouch = (e) => (e.pointerType ? e.pointerType !== 'mouse' : performance.now() - lastTouch < 1000);
const citeAt = (t) => { const a = t && t.closest ? t.closest('a.cite') : null; return a && a.closest('#listBody') ? a : null; };
const toggleVtip = (a) => { if (vFor === a && !vtip.hidden) hideVtip(); else showVtip(a); };
function wireCiteList(list) {
  list.addEventListener(PE ? 'pointerover' : 'mouseover', (e) => {
    if (!byMouse(e)) return;
    const a = e.target.closest && e.target.closest('a.cite'); if (!a) return;
    clearTimeout(vTimer); clearTimeout(vShow); vShow = setTimeout(() => showVtip(a), vFor ? 0 : 140);
  });
  list.addEventListener(PE ? 'pointerout' : 'mouseout', (e) => {
    if (!byMouse(e)) return;
    const a = e.target.closest && e.target.closest('a.cite'); if (!a) return;
    if (e.relatedTarget && (vtip.contains(e.relatedTarget) || a.contains(e.relatedTarget))) return;
    scheduleHide();
  });
  /* solo el foco de teclado abre la ventana: al hacer clic el navegador también da foco al enlace y duplicaría el gesto */
  const kbFocus = (a) => { try { return a.matches(':focus-visible'); } catch (_) { return true; } };
  list.addEventListener('focusin', (e) => { const a = e.target.closest && e.target.closest('a.cite'); if (a && kbFocus(a)) { if (vFor === a && !vtip.hidden) clearTimeout(vTimer); else showVtip(a); } });
  list.addEventListener('focusout', (e) => { if (e.target.closest && e.target.closest('a.cite')) scheduleHide(); });
}
/* Toques y pulsación larga.
   - Tocar una ficha (vista compacta) abre o cierra su ventana. Tocar una referencia con texto, o un versículo, lleva a ese
     pasaje: son enlaces y eso lo hace el clic normal.
   - Mantener pulsado medio segundo copia el pasaje con su texto. Se copia al soltar, porque los navegadores solo dejan
     escribir en el portapapeles durante un gesto (soltar el dedo cuenta como gesto; el temporizador no). */
let press = null, suppressUntil = 0, suppressEl = null;
const pressAt = (t) => { const a = t && t.closest ? t.closest('a.lv-go, a.ls-go, .lv-vt, a.cite') : null; return a && a.closest('#listBody') ? a : null; };
const isChip = (a) => a.classList.contains('cite');
function pressCancel() { if (press) { clearTimeout(press.timer); press.a.classList.remove('pressed'); press = null; } }
function pressTake() { const p = press; if (p) { clearTimeout(p.timer); p.a.classList.remove('pressed'); press = null; } return p; }
function pressStart(a, x, y, id, touch) {
  pressCancel();
  const p = { a, x, y, id, touch, long: false, timer: 0 };
  p.timer = setTimeout(() => {
    if (press !== p) return;
    p.long = true; a.classList.add('pressed');
    try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ }
  }, PRESS_MS);
  press = p;
}
function wireTouch() {
  let seq = 0, doneSeq = -1;
  const passive = { capture: true, passive: true };
  document.addEventListener('touchstart', (e) => {
    lastTouch = performance.now(); seq++;
    const a = e.touches.length === 1 ? pressAt(e.target) : null;
    if (!a) { pressCancel(); return; }
    const p = e.touches[0]; pressStart(a, p.clientX, p.clientY, p.identifier, true);
  }, passive);
  document.addEventListener('touchmove', (e) => {          /* si el dedo se mueve, es desplazamiento y no un toque */
    if (!press || !press.touch) return;
    for (const p of e.changedTouches) if (p.identifier === press.id && Math.hypot(p.clientX - press.x, p.clientY - press.y) > 10) { pressCancel(); return; }
  }, passive);
  document.addEventListener('touchcancel', () => { if (press && press.touch) pressCancel(); }, passive);
  document.addEventListener('touchend', (e) => {
    lastTouch = performance.now();
    if (!press || !press.touch) return;
    if (e.touches.length) { pressCancel(); return; }
    const t = pressTake();
    if (t.long) {
      if (e.cancelable) e.preventDefault();                 /* sin clic: no navega ni abre la ventana */
      doneSeq = seq; suppressUntil = performance.now() + 800; suppressEl = t.a;
      copyPassage(t.a);
      return;
    }
    if (isChip(t.a) && e.cancelable) { e.preventDefault(); doneSeq = seq; citeSheet(t.a); }   /* sin clic: no se abre el enlace externo */
  }, { capture: true, passive: false });
  /* mantener pulsado: en lugar del menú del enlace o de seleccionar texto, se copia al soltar */
  document.addEventListener('contextmenu', (e) => {
    const a = pressAt(e.target);
    if (!a || !byTouch(e)) return;                        /* clic derecho con ratón: menú normal */
    e.preventDefault();
    if (press && press.a === a && !press.long) { press.long = true; a.classList.add('pressed'); }
  }, true);
  /* ratón: mantener presionado el botón sobre una referencia con texto o un versículo también copia */
  document.addEventListener('pointerdown', (e) => {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    const a = pressAt(e.target);
    if (!a || isChip(a)) return;
    pressStart(a, e.clientX, e.clientY, e.pointerId, false);
  }, true);
  document.addEventListener('pointermove', (e) => { if (press && !press.touch && Math.hypot(e.clientX - press.x, e.clientY - press.y) > 6) pressCancel(); }, true);
  document.addEventListener('pointerup', (e) => {
    if (!press || press.touch || e.pointerType !== 'mouse') return;
    const t = pressTake();
    if (t.long) { suppressUntil = performance.now() + 800; suppressEl = t.a; copyPassage(t.a); }
  }, true);
  document.addEventListener('pointercancel', () => { if (press && !press.touch) pressCancel(); }, true);
  document.addEventListener('dragstart', () => { if (press && !press.touch) pressCancel(); }, true);
  /* respaldo: el clic que llega después de una pulsación larga no navega; un clic producido por un toque en una ficha tampoco abre el enlace */
  window.addEventListener('click', (e) => {
    if (performance.now() < suppressUntil && pressAt(e.target) === suppressEl) { suppressUntil = 0; e.preventDefault(); e.stopImmediatePropagation(); return; }
    const a = citeAt(e.target);
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd: el sitio externo, en otra pestaña */
    e.preventDefault(); e.stopImmediatePropagation();
    if (doneSeq === seq) { doneSeq = -1; if (performance.now() - lastTouch < 1000) return; }   /* ese toque ya se atendió al levantar el dedo */
    citeSheet(a);
  }, true);
}
/* Palabras en común entre los dos textos de la ventana: misma normalización que el cálculo de las clases
   (minúsculas, sin acentos, sin la «s» final en palabras de más de 4 letras y solo las primeras 5 letras); no se resaltan las 54 raíces más frecuentes. */
const OVW = /[\p{L}\p{N}]+/gu;
const COMMON = new Set('a al asi casa como con de del delan dijo dios el ello en enton es esta ha habia he hijo hombr israe jehov la las le lo los mano mas me mi no para por porqu puebl que rey se sera si sobre su sus te tierr toda todo tu un y yo'.split(' '));
const NOHL = new Set([...COMMON, ...'fue tambi vosot cual pues esto aqui ni cuand entre os hasta aquel tus contr vuest ella este ti estab una les son e nuest mis ahora era eran quien fuero uno otro nosot oh despu desde o alli cada cuale aun estan tanto has algun sino ante donde han sea nos mucho tiene hay otra seran sin luego mismo segun soy cuant ningu ser tenia siemp junto hubie sido habei asimi hoy fuera senor dicie dice dicho dijer esa ese esos esas pero usted eso'.split(' ')]);   /* no se resaltan (solo afecta lo que se ve) */
const normW = (w) => w.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const stemW = (w) => { if (w.length > 4 && w.charCodeAt(w.length - 1) === 115) w = w.slice(0, -1); return w.length > 5 ? w.slice(0, 5) : w; };
const vsTexts = (d) => Array.from(d.querySelectorAll('p.vs'), (p) => p.lastChild).filter((t) => t && t.nodeType === 3);
function stemsIn(d) { const out = new Set(); for (const t of vsTexts(d)) for (const m of t.nodeValue.matchAll(OVW)) { const k = stemW(normW(m[0])); if (!NOHL.has(k)) out.add(k); } return out; }
function markIn(d, shared) {
  let n = 0;
  for (const t of vsTexts(d)) {
    const s = t.nodeValue, frag = document.createDocumentFragment(); let last = 0;
    for (const m of s.matchAll(OVW)) if (shared.has(stemW(normW(m[0])))) { frag.append(s.slice(last, m.index), el('mark', 'hl', m[0])); last = m.index + m[0].length; n++; }
    if (last) { frag.append(s.slice(last)); t.replaceWith(frag); }
  }
  return n;
}
function markShared(d1, d2) {
  const a = stemsIn(d1), b = stemsIn(d2), sh = new Set();
  for (const k of a) if (b.has(k)) sh.add(k);
  return sh.size ? markIn(d1, sh) + markIn(d2, sh) : 0;
}
function tagFor(k) {
  const c = KBY[k], t = el('span', 'ls-k k' + k, c.tag);
  t.title = c.name + ': ' + c.txt;
  return t;
}
function wireCites() {
  wireCiteList($('listBody')); wireTouch();
  vtip.addEventListener(PE ? 'pointerenter' : 'mouseenter', (e) => { if (byMouse(e)) clearTimeout(vTimer); });
  vtip.addEventListener(PE ? 'pointerleave' : 'mouseleave', (e) => { if (byMouse(e)) scheduleHide(); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { clearTimeout(vShow); if (vFor) hideVtip(); return; }
    if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && vFor && !vtip.hidden && !e.defaultPrevented && !e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey) {
      if (e.target && e.target.closest && e.target.closest('input, select, textarea, [contenteditable]')) return;
      e.preventDefault(); navVtip(e.key === 'ArrowRight' ? 1 : -1);
    }
  });
  /* botones de la ventana; stopPropagation: el contenido se rehace y el clic ya no estaría «dentro» */
  vtip.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button'); if (!b) return;
    e.stopPropagation();
    if (b.classList.contains('vx')) hideVtip(); else if (b.classList.contains('vgo')) { const t = b.dataset.go; hideVtip(); goTo(t); } else if (b.dataset.d) navVtip(+b.dataset.d);
  });
  document.addEventListener('click', (e) => { if (vFor && !(e.target.closest && e.target.closest('a.cite')) && !vtip.contains(e.target)) hideVtip(); });
  window.addEventListener('scroll', (e) => { if (vFor && performance.now() - vShownAt > 300 && !(e.target instanceof Node && vtip.contains(e.target))) hideVtip(); }, true);
  window.addEventListener('resize', hideVtip);
}

/* ---------- lista de conexiones del capítulo, agrupada por versículo ---------- */
const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: null, mode: 'txt', showAll: new Set(), full: false };
/* open: «Expandir/Contraer todo» se conserva al reordenar o filtrar; book: 'all', 'g:<sección>' o 'b:<libro>';
   mode: la vista de las búsquedas nuevas, 'txt' (con textos) al abrir la página o la última elegida en el menú ⋮;
   view: la vista elegida para el resultado actual (la conservan las flechas y «Volver»), o null para seguir a mode; showAll: versículos con «Ver las N» abierto */
const nav = { stack: [], fwd: [] };                    /* stack: de dónde se vino, para «←»; fwd: lo que se dejó al volver, para «→» */
const pas = { blocks: [], text: '', search: null, word: null, label: null };   /* consulta actual de «Pasajes»; search: palabras buscadas (o null);
                                                         word: concordancia de un número Strong ({ s: 'H1121' }); label: cómo se nombra en «← volver» */
let lsQueued = false;
function scheduleLista() { if (lsQueued) return; lsQueued = true; requestAnimationFrame(() => { lsQueued = false; renderLista(); }); }
const refreshView = () => scheduleLista();

/* referencias de los versículos consultados. g = versículo consultado bajo el que se muestra; si el lado propio es un
   rango (mx), va bajo el primer versículo consultado que cae dentro. Una conexión entre dos versículos consultados sale en ambos. */
function pasItems(blocks) {
  if (refsState !== 'ready') return [];                 /* (quien la llama espera a loadRefs) */
  const minV = minVotes(), mask = new Uint8Array(TOTAL);
  for (const b of blocks) mask.fill(1, b.v0, b.v1 + 1);
  const pre = new Int32Array(TOTAL + 1), nxt = new Int32Array(TOTAL + 1);
  for (let i = 0; i < TOTAL; i++) pre[i + 1] = pre[i] + mask[i];
  nxt[TOTAL] = -1; for (let i = TOTAL - 1; i >= 0; i--) nxt[i] = mask[i] ? i : nxt[i + 1];
  const out = [];
  for (let i = 0; i < nrefs; i++) {
    if (rv[i] < minV) continue;
    const a = rf[i], b0 = rt[i], e = Math.min(TOTAL - 1, b0 + rr[i]);
    const fromHit = mask[a] === 1, toHit = pre[e + 1] - pre[b0] > 0;
    if (!fromHit && !toHit) continue;
    const ty = typeOf(cf[i], ct[i]);
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: rr[i], oc: ct[i], votes: rv[i], type: ty, k: tk[i] });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: rr[i], ov: a, ox: 0, oc: cf[i], votes: rv[i], type: ty, k: tk[i] });
  }
  for (let i = 0; i < qN; i++) {                        /* dentro de un mismo capítulo */
    if (qv[i] < minV) continue;
    const a = qf[i], b0 = qt[i], e = Math.min(TOTAL - 1, b0 + qr[i]);
    const fromHit = mask[a] === 1, toHit = pre[e + 1] - pre[b0] > 0;
    if (!fromHit && !toHit) continue;
    const ch = verseChap[a], ty = typeOf(ch, ch);
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: qr[i], oc: ch, votes: qv[i], type: ty, same: true, k: qk[i] });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: qr[i], ov: a, ox: 0, oc: ch, votes: qv[i], type: ty, same: true, k: qk[i] });
  }
  return out;
}
/* ¿palabras del texto en vez de una cita? Entre comillas, siempre; sin números, si no es el nombre de un libro
   («Romanos», «Judas», «San Juan» siguen siendo citas). Devuelve las palabras o null. */
const QUOTED = /^\s*["“«']\s*(.*?)\s*["”»']\s*$/;
function textQuery(raw) {
  const t = String(raw || '').trim(), m = QUOTED.exec(t);
  if (m) return m[1].trim() || null;
  if (!t || /\d/.test(t)) return null;
  const q = normQuery(t);
  if (!q || (q.indexOf(' ') < 0 && resolveBook(q) >= 0)) return null;
  if (parsePassages(t).blocks.length) return null;
  return t.replace(/\s+/g, ' ');
}
function runPassages(text, opts) {
  const wq = wordQuery(text);
  if (wq) return runWord(wq, opts || {});
  const sq = textQuery(text);
  if (sq) return runSearch(sq, opts || {});
  const o = opts || {}, r = parsePassages(text), msg = $('jumpMsg');
  if (!r.blocks.length) {
    msg.textContent = r.errors.length ? r.errors.join(' ') : 'Escribe al menos un pasaje; por ejemplo, «Juan 3» o «Juan 3:16».';
    if (r.errors.length && !/\d/.test(text)) msg.textContent += ' Si buscabas esa palabra en el texto, escríbela entre comillas: "' + String(text).trim() + '".';
    msg.classList.add('err');
    return false;
  }
  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks); pas.search = null; pas.word = null; pas.label = null;
  msg.textContent = r.errors.concat(r.notes).join(' '); msg.classList.toggle('err', r.errors.length > 0);
  if (!r.errors.length) $('jump').value = pas.text;     /* el texto buscado, ya corregido; si hubo un error, queda el original */
  syncClear();
  if (ls.book.startsWith('b:')) ls.book = 'all';        /* un libro suelto se quita con cada pasaje nuevo; las secciones se conservan */
  if (o.restore) { ls.showAll = new Set(o.restore.showAll); ls.view = o.restore.view; ls.open = o.restore.open; }
  else { ls.showAll = new Set(); ls.open = true; if (!o.keepView) ls.view = null; }   /* una búsqueda nueva sigue la vista elegida (mode) */
  if (o.clearNav) { nav.stack = []; nav.fwd = []; }
  state.sel = verseChap[r.blocks[0].v0];
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
/* un capítulo completo (en libros de un solo capítulo, solo el nombre: «Judas 1» sería el versículo 1) */
function goChapter(c) {
  c = Math.max(0, Math.min(NCH - 1, c | 0));
  const b = chapBook[c];
  runPassages(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapLabel(c), { keepView: true });
}
function goVerse(v) { runPassages(refText(Math.max(0, Math.min(TOTAL - 1, v | 0)), 0), { keepView: true }); }
/* flechas: con un solo versículo van al anterior o al siguiente; si no, al capítulo anterior o al siguiente */
function step(d) { const cur = ls.cur; if (cur && cur.step === 'verse') goVerse(pas.blocks[0].v0 + d); else goChapter(state.sel + d); }

/* ---------- ir a un pasaje y volver ----------
   «Ir» agrega una entrada al historial del navegador (así también funciona su botón de atrás) y guarda dónde estabas. */
const navSnap = () => ({ text: pas.text, label: pas.label, y: window.scrollY, showAll: [...ls.showAll], view: ls.view, open: ls.open });
function setHash(h, push) {
  try {
    if (push) history.pushState({ cdb: 1 }, '', h); else history.replaceState(history.state, '', h);
  } catch (_) {
    try { if (push) location.hash = h; else location.replace(h); } catch (e) { /* sin enlace */ }
  }
}
function scrollToResults() {
  const r = $('resCard').getBoundingClientRect();
  if (r.top < 0 || r.top > window.innerHeight * 0.6) window.scrollTo(0, Math.max(0, window.scrollY + r.top - 8));
}
function syncBack() {
  const b = $('lsBack'), f = $('lsFwd'), top = nav.stack[nav.stack.length - 1], nx = nav.fwd[nav.fwd.length - 1];
  const on = pas.blocks.length > 0 || pas.search != null || !!pas.word;
  b.hidden = !top || !on; f.hidden = !nx || !on;
  if (top) { const n = top.label || top.text; b.textContent = '← ' + n; b.title = 'Volver a ' + n; b.setAttribute('aria-label', 'Volver a ' + n); }
  if (nx) { const n = nx.label || nx.text; f.textContent = n + ' →'; f.title = 'Avanzar a ' + n; f.setAttribute('aria-label', 'Avanzar a ' + n); }
  b.parentNode.classList.toggle('two', !b.hidden && !f.hidden);
}
function goTo(text) {
  if (!ready || !text) return;
  const r = parsePassages(text);
  if (!r.blocks.length) return;
  const canon = pasLabel(r.blocks);
  if (canon === pas.text) { scrollToResults(); return; }
  const had = !!pas.text;
  if (had) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }
  if (!runPassages(canon, { noHash: true })) { if (had) nav.stack.pop(); syncBack(); return; }
  nav.fwd = [];                                         /* un camino nuevo: lo que había adelante ya no sigue */
  setHash('#' + pasHash(pas.blocks), true);
  scrollToResults();
  syncBack();
}
/* concordancia de un número Strong, como «ir» a un pasaje (agrega una entrada al historial) */
function goWord(s, id) {
  if (!ready || !s) return;
  if (pas.word && pas.word.s === s) { scrollToResults(); return; }
  const had = !!pas.text;
  if (had) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }
  runWord(s, { noHash: true, id });
  nav.fwd = [];
  setHash('#palabra=' + s, true);
  scrollToResults();
  syncBack();
}
function restoreFrom(top) {
  runPassages(top.text, { restore: top });
  window.scrollTo(0, top.y);
  requestAnimationFrame(() => window.scrollTo(0, top.y));
  syncBack();
}
/* volver: lo que se deja queda para «→» */
function backTo(top) {
  nav.fwd.push(navSnap()); if (nav.fwd.length > 60) nav.fwd.shift();
  nav.stack.pop(); restoreFrom(top);
}
function goBack() {
  const top = nav.stack[nav.stack.length - 1];
  if (!top) return;
  let st = null; try { st = history.state; } catch (_) { /* sin historial */ }
  if (st && st.cdb) {                                   /* la entrada actual la agregó «ir»: atrás vuelve al pasaje anterior */
    history.back();
    setTimeout(() => { if (nav.stack[nav.stack.length - 1] === top) backTo(top); }, 700);
  } else backTo(top);
}
/* avanzar a lo que se dejó al volver, en el mismo lugar de la lista */
function goForward() {
  const nx = nav.fwd.pop();
  if (!nx) return;
  nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift();
  runPassages(nx.text, { restore: nx, noHash: true });
  setHash(curHash(), true);
  window.scrollTo(0, nx.y);
  requestAnimationFrame(() => window.scrollTo(0, nx.y));
  syncBack();
}
function onHashChange() {
  if (location.hash === '#fuentes') { openSources(); return; }
  if (/^#estudio=/.test(location.hash)) { stFromHash(); return; }
  if (/^#memorizar=/.test(location.hash)) { mzFromHash(); return; }
  if (/^#[me]=/.test(location.hash)) { linkOpen(); return; }
  const pt = pasHashText(); if (!pt) return;
  const wq = wordQuery(pt), sq = wq ? null : textQuery(pt), r = sq || wq ? null : parsePassages(pt);
  const canon = wq || (sq ? '«' + sq + '»' : r.blocks.length ? pasLabel(r.blocks) : '');
  if (!canon || canon === pas.text) return;
  const top = nav.stack[nav.stack.length - 1], nx = nav.fwd[nav.fwd.length - 1];
  if (top && top.text === canon) { backTo(top); return; }                                /* atrás */
  if (nx && nx.text === canon) {                                                           /* adelante, con el botón del navegador */
    nav.fwd.pop(); nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift();
    restoreFrom(nx); return;
  }
  nav.fwd = [];
  if (pas.text) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }   /* enlace nuevo o cambiado a mano */
  runPassages(canon);
  scrollToResults();
  syncBack();
}
/* fila de la RV1909 que contiene al versículo v (a veces junta varios versículos de la King James) */
function rowAt(v) {                                    /* (antes de que llegue todo, con lo que hay: la hoja de un versículo) */
  const T = vtext || txOf(mainVer()) || [];
  let s = v; while (s > 0 && !T[s] && v - s < 14) s--;
  let j = s + 1; while (j < TOTAL && !T[j]) j++;
  return { s, e: j - 1, text: T[s] || '' };
}
function ownTag(mv, mx) {
  const e = Math.min(TOTAL - 1, mv + mx), c1 = verseChap[mv], c2 = verseChap[e];
  return verseNo(mv) + '–' + (c2 === c1 ? '' : chapNum[c2] + ':') + verseNo(e);
}
function fillOwn(span) {
  const v = +span.dataset.v, r = rowAt(v), two = verPref === 'ambas' && span.classList.contains('lv-vt');
  span.textContent = '';
  const nx = span.nextElementSibling;
  if (nx && nx.classList.contains('lv-vt2')) nx.remove();
  if (!r.text) return;
  if (two) span.append(el('span', 'vt-lb', 'RV1909'));
  if (r.s !== v || r.e !== v) span.append(el('em', null, rowLabel(r.s, r.e, verseChap[v])));
  span.append(wjNodes(mainVer(), r.s, [r.text]));
  if (two && VT.bes) {                                  /* «Las dos»: la BES debajo, con los mismos versículos */
    const p = el('p', 'lv-vt2');
    p.append(el('span', 'vt-lb', 'BES'));
    for (let i = r.s; i <= r.e; i++) {
      if (r.e > r.s) p.append(el('sup', null, rowLabel(i, i, verseChap[v])));
      p.append(wjNodes('bes', i, [VT.bes[i]]), i < r.e ? ' ' : '');
    }
    span.after(p);
  }
}
const fillOwnAll = () => document.querySelectorAll('#listBody .ls-vt').forEach(fillOwn);
function listRef(it) {
  const li = el('li');
  if (it.mx > 0) {
    const tg = ownTag(it.mv, it.mx), o = el('span', 'ls-own');
    o.title = 'Esta conexión abarca los versículos ' + tg + ' de ' + chapLabel(verseChap[it.mv]) + '.';
    const vis = el('span', null, tg + ' ↔'); vis.setAttribute('aria-hidden', 'true');
    o.append(vis, el('span', 'sr', 'Versículos ' + tg + ' de este capítulo, conectados con '));
    li.append(o);
  }
  const a = citeLink(it.oc, it.ov, it.ox);
  a.dataset.pv = String(it.mv); a.dataset.px = String(it.mx);       /* para comparar con el versículo del capítulo */
  if (it.g !== undefined && it.mx > 0 && it.g !== it.mv) a.dataset.gv = String(it.g);
  a.classList.add('ls-ref');
  a.dataset.k = String(it.k || 0);     /* clase de la conexión (cita, paralelo, eco verbal o temática) */
  a.append(el('small', null, fmt(it.votes)), el('span', 'sr', it.votes === 1 ? ' voto' : ' votos'));
  if (tipState === 'ready' && it.k) a.append(tagFor(it.k));
  li.append(a);
  return li;
}
const activeFilters = () => (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (ls.book !== 'all' ? 1 : 0) + (state.minIdx !== DEFAULTS.minIdx ? 1 : 0);
/* «Quitar filtros»: votos mínimos, relación y libros como al abrir la página */
function resetFilters() {
  const fromPanel = document.activeElement === $('fltReset');
  state.minIdx = DEFAULTS.minIdx; $('votes').value = String(DEFAULTS.minIdx); renderPlotHead();
  state.kinds.fill(true); ls.book = 'all';
  renderKinds(); renderLista();
  if (fromPanel) $('fltBtn').focus();
  sr.textContent = 'Filtros quitados.';
}
function syncFlt() {
  const n = activeFilters();
  $('fltFoot').hidden = !n;
  const fb = $('fltBtn');
  fb.textContent = 'Filtros';
  if (n) { const c = el('span', 'flt-n', '(' + n + ')'); c.setAttribute('aria-hidden', 'true'); fb.append(c, el('span', 'sr', n === 1 ? ' (1 activo)' : ' (' + n + ' activos)')); }
  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Votos mínimos, relación y libros';
}
/* la × del buscador solo aparece cuando hay texto */
function syncClear() { $('jumpClear').hidden = !$('jump').value; }
function syncCopy() {
  if (rd.on) {
    const b = $('lsCopy'), ok = vstate === 'ready' && !!$('listBody').querySelector('.rd-v');
    b.disabled = !ok; b.title = ok ? 'Copiar el texto de la lectura, con la cita y los números de versículo' : 'Se activa cuando termina de cargar el texto.';
    return;
  }
  const b = $('lsCopy'), ok = !!(ls.cur && ls.cur.items.length) && vstate === 'ready';
  b.disabled = !ok;
  b.title = ok ? 'Copiar lista: todas las referencias según los filtros, con el texto de cada pasaje'
    : (vstate === 'error' ? 'No se pudo cargar el texto de los versículos.' : 'Se activa cuando termina de cargar el texto.');
}
const VIEW_ICONS = {
  txt: '<path d="M4 6h16M4 10h16M4 14h16M4 18h10"/>',
  chips: '<rect x="3.5" y="5" width="7" height="5" rx="1.5"/><rect x="13.5" y="5" width="7" height="5" rx="1.5"/><rect x="3.5" y="14" width="7" height="5" rx="1.5"/><rect x="13.5" y="14" width="7" height="5" rx="1.5"/>'
};
function syncViewItem() {
  const b = $('lsView'), cur = ls.cur, next = cur && cur.view === 'txt' ? 'chips' : 'txt';
  b.disabled = !cur;
  b.querySelector('span').textContent = next === 'txt' ? 'Ver con textos' : 'Ver compacto';
  b.querySelector('svg').innerHTML = VIEW_ICONS[next];
  syncFullItem();
}
/* «Contraer/Expandir todo» y la flecha de cada versículo */
function setGroup(g, open) { g.classList.toggle('closed', !open); for (const t of g.querySelectorAll('.ls-tog')) if (t.closest('.ls-grp') === g) t.setAttribute('aria-expanded', String(open)); }   /* también la de su copia fija */
function setAllGroups(open) {
  ls.open = open; hideVtip();
  document.querySelectorAll('#listBody .ls-grp').forEach((g) => setGroup(g, open));
  if (open) requestAnimationFrame(remeasure);
}
function toggleGroup(g) {
  hideVtip();
  const open = g.classList.contains('closed');
  setGroup(g, open);
  if (open) { if (g.classList.contains('lv')) requestAnimationFrame(() => measureRows(g)); }
  else if (g.getBoundingClientRect().top < RUNH) window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - RUNH));
}

/* ---------- vista con textos o compacta ---------- */
/* con textos, salvo que se haya elegido la vista compacta; aun así, un versículo o un pasaje corto se ve con textos */
function effView() {
  if (ls.view) return ls.view;
  if (ls.mode !== 'chips') return 'txt';
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  return nv <= TXT_MAX ? 'txt' : 'chips';
}
function bookFilter(key) {
  if (key.startsWith('b:')) { const b = +key.slice(2); return (k) => k === b; }
  const g = BGROUPS.find((x) => 'g:' + x.id === key);
  return g ? (k) => k >= g.a && k <= g.z : null;
}
function bookLabel(key, withArticle) {
  if (key.startsWith('b:')) return BOOKS[+key.slice(2)][0];
  const g = BGROUPS.find((x) => 'g:' + x.id === key);
  return g ? (withArticle ? g.en : g.name) : '';
}
function fillBookSelect(sb, perBook, total) {
  sb.textContent = '';
  if (ls.book.startsWith('b:') && !perBook[+ls.book.slice(2)]) ls.book = 'all';
  sb.append(new Option('Toda la Biblia (' + fmt(total) + ')', 'all'));
  const sum = (g) => { let n = 0; for (let b = g.a; b <= g.z; b++) n += perBook[b]; return n; };
  for (const [label, list] of [['Testamentos', BGROUPS.slice(0, 2)], ['Secciones', BGROUPS.slice(2)]]) {
    const og = document.createElement('optgroup'); og.label = label;
    for (const g of list) { const n = sum(g), key = 'g:' + g.id; if (n || ls.book === key) og.append(new Option(g.name + ' (' + fmt(n) + ')', key)); }
    if (og.children.length) sb.append(og);
  }
  const og = document.createElement('optgroup'); og.label = 'Libros';
  for (let b = 0; b < NB; b++) if (perBook[b]) og.append(new Option(BOOKS[b][0] + ' (' + fmt(perBook[b]) + ')', 'b:' + b));
  if (og.children.length) sb.append(og);
  sb.value = ls.book;
  if (sb.value !== ls.book) { ls.book = 'all'; sb.value = 'all'; }
}
const byVotes = (x, y) => y.votes - x.votes || x.ov - y.ov;
function sortCmp() {
  return ls.sort === 'orden' ? (x, y) => x.ov - y.ov || y.votes - x.votes
    : ls.sort === 'relacion' ? (x, y) => (y.k || 0) - (x.k || 0) || y.votes - x.votes || x.ov - y.ov
    : byVotes;
}
/* las 20 primeras según el orden elegido; en «Orden bíblico», las 20 más votadas puestas en orden bíblico */
function shownItems(arr, v) {
  if (arr.length <= LIMIT || ls.showAll.has(v)) return arr;
  if (ls.sort !== 'orden') return arr.slice(0, LIMIT);
  const top = new Set(arr.slice().sort(byVotes).slice(0, LIMIT));
  return arr.filter((it) => top.has(it));
}
const hashFor = (v, x) => '#' + pasHash([{ v0: v, v1: Math.min(TOTAL - 1, v + x), label: refText(v, x) }]);
const CHEV = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>';
function groupToggle(n, boxId) {
  const t = el('button', 'ls-vc ls-tog'); t.type = 'button';
  t.setAttribute('aria-expanded', String(ls.open)); t.setAttribute('aria-controls', boxId);
  t.title = 'Mostrar u ocultar sus referencias';
  t.append(document.createTextNode(fmt(n)), el('span', 'sr', n === 1 ? ' referencia' : ' referencias'), el('i', 'ls-chev'));
  return t;
}
/* una referencia con su texto: a la izquierda la cita, los votos y la clase; a la derecha el texto (3 líneas y ⌄) */
function rowFor(it) {
  const li = el('li', 'lv-row'), a = el('a', 'lv-go'), full = refText(it.ov, it.ox), bk = chapBook[it.oc];
  li.dataset.want = ls.full ? '1' : '';                /* con «Ver textos completos» nace expandida */
  a.href = hashFor(it.ov, it.ox); a.dataset.go = full;
  a.dataset.v = String(it.ov); a.dataset.x = String(it.ox); a.dataset.mv = String(it.mv); a.dataset.mx = String(it.mx);
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  rv.title = full;
  ref.append(el('span', 'sr', full + '. '), rv);
  const meta = el('span', 'lv-meta');
  meta.append(el('small', null, it.votes === 1 ? '1 voto' : fmt(it.votes) + ' votos'));
  if (tipState === 'ready' && it.k) meta.append(tagFor(it.k));
  ref.append(meta);
  if (it.mx > 0) {
    const tg = ownTag(it.mv, it.mx), o = el('small', 'lv-own', '↔ ' + tg);
    o.title = 'Esta conexión abarca los versículos ' + tg + ' de ' + chapLabel(verseChap[it.mv]) + '.';
    ref.append(o);
  }
  const ok = vstate === 'ready', t = el('span', 'lv-txt' + (ok ? '' : ' wait'), ok ? '' : 'Cargando texto…');
  a.append(ref, el('span', 'sr', ': '), t);
  const ex = el('button', 'lv-exp'); ex.type = 'button'; ex.hidden = true;
  ex.setAttribute('aria-expanded', 'false'); ex.setAttribute('aria-label', 'Ver todo el texto de ' + full); ex.innerHTML = CHEV;
  li.append(a, ex);
  return li;
}
function txtGroup(v, arr, full = true) {           /* full: con la cita completa (si no, solo el número; la cita queda para los lectores de pantalla) */
  const sec = el('section', 'ls-grp lv' + (ls.open ? '' : ' closed')), boxId = 'lsb' + v;
  sec.dataset.v = String(v);
  const head = el('div', 'lv-head'), h1 = el('div', 'lv-h1'), hl = el('span', 'lv-hl');
  const ob = el('button', 'og-btn', ogLang(v)); ob.type = 'button'; ob.dataset.v = String(v);
  ob.setAttribute('aria-expanded', String(ogOpen.has(v))); ob.title = 'Ver las palabras de ' + refText(v, 0) + ' en ' + ogLang(v).toLowerCase();
  const mk = el('button', 'lv-mk'); mk.type = 'button'; mk.dataset.v = String(v); mk.innerHTML = MK_ICON;
  mk.setAttribute('aria-label', 'Agregar color, nota o estudio a ' + refText(v, 0)); mk.title = 'Agregar color, nota o estudio';
  const sb = el('button', 'lv-tg lv-sb'); sb.type = 'button'; sb.dataset.v = String(v); sb.innerHTML = LV_ST_ICON; sb.hidden = true;
  sb.setAttribute('aria-expanded', 'false'); sb.setAttribute('aria-label', 'En qué estudios está ' + refText(v, 0)); sb.title = 'En qué estudios está';
  const nb = el('button', 'lv-tg lv-nb'); nb.type = 'button'; nb.dataset.v = String(v); nb.innerHTML = LV_NT_ICON; nb.hidden = true;
  nb.setAttribute('aria-expanded', 'false'); nb.setAttribute('aria-label', 'Tu nota en ' + refText(v, 0)); nb.title = 'Tu nota';
  const ic = el('span', 'lv-ic'); ic.append(mk, sb, nb);
  const hr = el('span', 'lv-hr' + (full ? '' : ' vn'));
  if (full) hr.textContent = refText(v, 0);
  else { const r = refText(v, 0), n = String(verseNo(v)); hr.append(el('span', 'sr', r.slice(0, r.length - n.length)), n); hr.title = r; }
  hl.append(hr, ob);
  h1.append(hl, ic, groupToggle(arr.length, boxId));
  const vt = el('p', 'ls-vt lv-vt'); vt.dataset.v = String(v);
  head.append(h1, vt);
  const box = el('div', 'ls-box'); box.id = boxId;
  if (!arr.length) box.append(el('p', 'ls-none', 'Sin conexiones con estos filtros.'));
  else {
    const all = ls.showAll.has(v), ul = el('ul', 'lv-refs');
    for (const it of shownItems(arr, v)) ul.append(rowFor(it));
    box.append(ul);
    if (arr.length > LIMIT) {
      const mb = el('button', 'btn lv-more', all ? 'Ver menos' : 'Ver las ' + fmt(arr.length)); mb.type = 'button';
      mb.dataset.v = String(v); mb.setAttribute('aria-expanded', String(all));
      box.append(mb);
    }
  }
  sec.append(head);
  if (ogOpen.has(v)) sec.append(ogPanel(v));
  sec.append(box);
  return sec;
}
/* vista compacta: el versículo (tocarlo lo abre con textos), la flecha para contraer y las fichas */
function chipsGroup(v, arr, vn, wide) {
  const n = arr.length, d = el('div', 'ls-grp' + (ls.open ? '' : ' closed')), boxId = 'lsb' + v;
  d.dataset.v = String(v);
  const sm = el('div', 'ls-sum'), go = el('a', 'ls-go'), vt = el('span', 'ls-vt');
  go.href = hashFor(v, 0); go.dataset.go = refText(v, 0); go.dataset.v = String(v);
  go.title = 'Ver ' + refText(v, 0) + ' con el texto de sus referencias';
  vt.dataset.v = String(v);
  go.append(el('span', 'ls-vn' + (wide ? ' wide' : ''), vn), vt);
  sm.append(go, groupToggle(n, boxId));
  const box = el('div', 'ls-box'); box.id = boxId;
  if (n) { const ul = el('ul', 'ls-refs'); for (const it of arr) ul.append(listRef(it)); box.append(ul); }
  else box.append(el('p', 'ls-none', 'Sin conexiones con estos filtros.'));
  d.append(sm, box);
  return d;
}
/* texto de las filas (hasta 8 versículos o 700 caracteres, como la ventana) y palabras en común con el versículo estudiado */
function stemsOfRange(v, x) {
  const out = new Set(), e = Math.min(TOTAL - 1, v + Math.min(x, 30));
  for (let i = rowAt(v).s; i <= e; i++) { const s = vtext[i]; if (s) for (const m of s.matchAll(OVW)) { const k = stemW(normW(m[0])); if (!NOHL.has(k)) out.add(k); } }
  return out;
}
function markNodes(t, shared) {
  if (!shared.size) return;
  const tw = document.createTreeWalker(t, NodeFilter.SHOW_TEXT), ns = [];
  for (let n = tw.nextNode(); n; n = tw.nextNode()) if (n.parentNode.nodeName !== 'SUP') ns.push(n);
  for (const n of ns) {
    const s = n.nodeValue, frag = document.createDocumentFragment(); let last = 0;
    for (const m of s.matchAll(OVW)) if (shared.has(stemW(normW(m[0])))) { frag.append(s.slice(last, m.index), el('mark', 'hl', m[0])); last = m.index + m[0].length; }
    if (last) { frag.append(s.slice(last)); n.replaceWith(frag); }
  }
}
function fillRows(root) {
  const cache = new Map();
  for (const a of root.querySelectorAll('a.lv-go')) {
    const t = a.querySelector('.lv-txt');
    if (t.dataset.done) continue;
    const v = +a.dataset.v, x = +a.dataset.x, e = Math.min(TOTAL - 1, v + x);
    t.textContent = ''; t.classList.remove('wait');
    let i = rowAt(v).s, prevCh = verseChap[v], shown = 0, used = 0;
    while (i <= e) {
      let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
      const txt = vtext[i];
      if (txt) {
        if (shown && (shown >= 8 || used + txt.length > 700)) { t.append(document.createTextNode('[…]')); break; }
        if (x > 0 || i !== v || j - 1 !== v) t.append(el('sup', null, rowLabel(i, j - 1, prevCh)));
        t.append(wjNodes(mainVer(), i, [txt]), ' ');
        prevCh = verseChap[j - 1]; used += txt.length; shown++;
      }
      i = j;
    }
    if (!shown) t.textContent = 'La ' + verShort() + ' no tiene texto propio para este versículo.';
    else {
      const key = a.dataset.mv + ':' + a.dataset.mx;
      let own = cache.get(key);
      if (!own) { own = stemsOfRange(+a.dataset.mv, +a.dataset.mx); cache.set(key, own); }
      markNodes(t, own);
    }
    t.dataset.done = '1';
  }
  requestAnimationFrame(() => { measureRows(root); checkSticky(root); });
}
/* ⌄ solo donde el texto no cabe en 3 líneas (se mide todo junto: un solo cálculo de diseño).
   Cada fila se mide tal como está, sin cambiarla: contraída, si el texto se corta; expandida, si pasa de 3 líneas.
   Las 3 primeras líneas tienen el mismo ancho en los dos casos, así que la respuesta es la misma. */
function measureRows(root) {
  const rows = [...root.querySelectorAll('.lv-row')];
  for (const li of rows) li.classList.remove('trunc');
  const over = rows.map((li) => {
    const t = li.querySelector('.lv-txt');
    if (!li.classList.contains('open')) return t.scrollHeight > t.clientHeight + 2;
    return t.offsetHeight > parseFloat(getComputedStyle(t).lineHeight) * 3 + 2;
  });
  rows.forEach((li, k) => {
    const open = over[k] && li.dataset.want === '1';
    li.classList.toggle('trunc', over[k]); li.classList.toggle('open', open);
    li.querySelector('.lv-exp').hidden = !over[k]; setExp(li, open);
  });
}
function setExp(li, open) {
  const ex = li.querySelector('.lv-exp'), full = li.querySelector('a.lv-go').dataset.go;
  ex.setAttribute('aria-expanded', String(open));
  ex.setAttribute('aria-label', (open ? 'Ver menos texto de ' : 'Ver todo el texto de ') + full);
}
/* «Ver textos completos» (menú ⋮): todas las filas expandidas, cada una con su ⌃ para contraerla.
   Al abrir la página se empieza con 3 líneas; la elección vale mientras la página esté abierta. */
function setFull(on) {
  ls.full = on;
  syncFullItem();
  const body = $('listBody');
  for (const li of body.querySelectorAll('.lv-row')) li.dataset.want = on ? '1' : '';
  measureRows(body);
  sr.textContent = on ? 'Textos completos.' : 'Textos en 3 líneas.';
}
const FULL_ICONS = {
  on: '<path d="M4 6h16M4 11h16M4 16h9"/><path d="M15 15.5l2.5 2.5 2.5-2.5"/>',
  off: '<path d="M4 6h16M4 11h16M4 16h9"/><path d="M15 18l2.5-2.5 2.5 2.5"/>'
};
function syncFullItem() {
  const b = $('lsFull'), cur = ls.cur;
  b.hidden = !(cur && cur.view === 'txt');            /* solo en la vista con textos */
  b.querySelector('span').textContent = ls.full ? 'Ver textos en 3 líneas' : 'Ver textos completos';
  b.querySelector('svg').innerHTML = ls.full ? FULL_ICONS.off : FULL_ICONS.on;
}
/* el versículo estudiado se queda arriba al bajar, salvo que sea tan largo que tape media pantalla */
function checkSticky(root) {
  const hs = [...root.querySelectorAll('.lv-head')];
  hs.forEach((x) => x.classList.remove('nostick'));
  const hh = hs.map((x) => x.offsetHeight), lim = (window.innerHeight - RUNH) * 0.55;
  hs.forEach((x, k) => {                                /* el que no cabe fijo completo: una copia recortada, fija desde que llega a la barra */
    const tall = hh[k] > lim, g = x.parentElement;
    x.classList.toggle('nostick', tall);
    let pin = g.querySelector(':scope > .lv-pin');
    if (!tall) { if (pin) { pin.remove(); x.style.marginTop = ''; } return; }
    if (!pin) { pin = el('div', 'lv-pin'); pin.setAttribute('aria-hidden', 'true'); pin.title = 'Toca el texto para ver el versículo completo'; }
    if (pin.nextElementSibling !== x) g.insertBefore(pin, x);   /* antes del encabezado: se fija justo cuando él llega a la barra */
    if (x.dataset.mk) pin.dataset.mk = x.dataset.mk; else delete pin.dataset.mk;   /* con el color del marcador */
    pin.classList.toggle('mk-has', x.classList.contains('mk-has'));
    const h1 = x.querySelector('.lv-h1'), vt = x.querySelector('.lv-vt'), v2 = x.querySelector('.lv-vt2');
    const key = [Math.round(lim), hh[k], h1 ? h1.innerHTML : '', vt ? vt.innerHTML : '', v2 ? v2.innerHTML : ''].join('|');
    if (pin.dataset.k === key) return;
    pin.dataset.k = key; pin.textContent = '';
    if (h1) {                                           /* el renglón de arriba, igual (sus botones pasan el toque al encabezado de verdad) */
      const c = h1.cloneNode(true);
      for (const e of c.querySelectorAll('[id], [data-v], [aria-controls]')) { e.removeAttribute('id'); e.removeAttribute('data-v'); e.removeAttribute('aria-controls'); }
      for (const b of c.querySelectorAll('button')) b.tabIndex = -1;
      pin.append(c);
    }
    const copy = (src, cls) => { const q = el('p', cls); if (src) q.append(...[...src.childNodes].map((n) => n.cloneNode(true))); pin.append(q); return q; };
    const pt = copy(vt, 'lv-pt'), pt2 = v2 ? copy(v2, 'lv-pt lv-pt2') : null;   /* con «Las dos», también la BES */
    pin.style.height = '';
    const lh = parseFloat(getComputedStyle(pt).lineHeight) || 24, lh2 = pt2 ? parseFloat(getComputedStyle(pt2).lineHeight) || lh : lh;
    const l1 = Math.round(pt.offsetHeight / lh), l2 = pt2 ? Math.round(pt2.offsetHeight / lh2) : 0;
    const rest = pin.offsetHeight - pt.offsetHeight - (pt2 ? pt2.offsetHeight : 0), n = Math.max(pt2 ? 4 : 3, Math.floor((lim - rest) / lh));   /* los renglones que caben */
    let a = n;
    if (pt2) { a = Math.min(l1, Math.max(2, Math.ceil(n / 2))); if (l2 < n - a) a = Math.min(l1, n - l2); pt2.style.webkitLineClamp = String(Math.max(2, n - a)); }
    pt.style.webkitLineClamp = String(a);
    const h = pin.offsetHeight; pin.style.height = h + 'px';
    x.style.marginTop = -h + 'px';                      /* el encabezado sube debajo de ella; así, al llegar el siguiente, ella sale igual que cualquier encabezado */
  });
  pinSync();
}
/* la copia se ve desde que el encabezado empieza a pasar debajo de la barra, hasta que llega el versículo siguiente */
function pinSync() {
  if (rd.on) return;
  const bar = !$('rdRun').hidden;
  for (const p of $('listBody').querySelectorAll('.lv-pin')) {
    const hd = p.nextElementSibling, ht = hd ? hd.getBoundingClientRect().top : 1e9;
    p.classList.toggle('on', bar && ht < RUNH - 1 && p.getBoundingClientRect().bottom > RUNH + 1);
    p.classList.toggle('tts-cur', !!hd && hd.classList.contains('tts-cur'));   /* si la voz lee este versículo, también se marca */
  }
}
const lvCover = (g) => {                                /* lo que tapa arriba dentro de un versículo: su encabezado fijo o el corto */
  const hd = g.querySelector(':scope > .lv-head'), pin = g.querySelector(':scope > .lv-pin');
  return hd && !hd.classList.contains('nostick') ? hd.offsetHeight : pin ? pin.offsetHeight : 0;
};
function remeasure() { if (ls.cur && ls.cur.view === 'txt') { const b = $('listBody'); measureRows(b); checkSticky(b); } }
function toggleRow(li) {
  const open = !li.classList.contains('open');
  li.dataset.want = open ? '1' : '';
  li.classList.toggle('open', open);
  setExp(li, open);
  if (!open) {                                          /* al contraer, la fila puede quedar arriba de la pantalla: se deja a la vista */
    const off = RUNH + lvCover(li.closest('.ls-grp')), r = li.getBoundingClientRect();
    if (r.top < off) window.scrollBy(0, r.top - off - 6);
  }
}
/* «Ver las N» / «Ver menos»: se agregan o se quitan solo las filas que cambian (las demás se quedan como estaban,
   abiertas o cerradas) y la pantalla no se mueve: al abrir, lo que estabas leyendo se queda en su lugar y las filas
   nuevas aparecen hacia abajo; al cerrar, el botón se queda bajo el dedo. */
const rowKey = (a) => a.dataset.v + ':' + a.dataset.x + ':' + a.dataset.mv + ':' + a.dataset.mx;
function toggleShowAll(v) {
  const cur = ls.cur; if (!cur) return;
  const g = $('listBody').querySelector('.ls-grp.lv[data-v="' + v + '"]');
  const ul = g && g.querySelector('ul.lv-refs'), mb = g && g.querySelector('.lv-more');
  if (!ul || !mb) return;
  const on = !ls.showAll.has(v), arr = cur.groups.get(v) || [];
  if (on) ls.showAll.add(v); else ls.showAll.delete(v);
  const rows = [...ul.children];
  let anchor = mb;
  if (on) {                                             /* la primera fila que se ve debajo del versículo fijo */
    const hb = Math.max(0, g.querySelector('.lv-head').getBoundingClientRect().bottom);
    anchor = rows.find((li) => li.getBoundingClientRect().bottom > hb + 8) || mb;
  }
  const y0 = anchor.getBoundingClientRect().top;
  const have = new Map(rows.map((li) => [rowKey(li.querySelector('a.lv-go')), li]));
  const frag = document.createDocumentFragment();
  for (const it of shownItems(arr, v)) frag.append(have.get(it.ov + ':' + it.ox + ':' + it.mv + ':' + it.mx) || rowFor(it));
  ul.textContent = ''; ul.append(frag);
  mb.textContent = on ? 'Ver menos' : 'Ver las ' + fmt(arr.length);
  mb.setAttribute('aria-expanded', String(on));
  if (vstate === 'ready') fillRows(g);
  measureRows(ul);                                      /* ya, para acomodar la pantalla con las alturas finales */
  const dy = anchor.getBoundingClientRect().top - y0;
  if (Math.abs(dy) > 0.5) window.scrollBy(0, dy);
  mb.focus({ preventScroll: true });
}
function onListClick(e) {
  const t = e.target; if (!t || !t.closest || t.closest('.lv-pin')) return;   /* la copia fija del encabezado tiene su propio manejo */
  const mk = t.closest('.lv-mk, .lv-note'); if (mk) { mkSheetOpen(+mk.dataset.v, mk.classList.contains('lv-note'), true); return; }   /* el «+» y la nota: solo lo tuyo */
  const lt = t.closest('.lv-sb, .lv-nb');
  if (lt) { lvToggle(lt); const g = lt.closest('.ls-grp'); if (g && lt.getAttribute('aria-expanded') === 'true') lvSee(g, g.querySelector(':scope > ' + (lt.classList.contains('lv-sb') ? '.lv-stp' : '.lv-ntp'))); return; }
  const px = t.closest('.lv-px');
  if (px) {                                             /* la × de la nota o de «En tu estudio»: la oculta (como su botón de arriba) */
    const v = +px.dataset.v, st = !!px.closest('.lv-stp');
    (st ? lvStOpen : lvNtOpen).delete(v); mkPaintV(v);
    const hb = $('listBody').querySelector('.ls-grp[data-v="' + v + '"] > .lv-head ' + (st ? '.lv-sb' : '.lv-nb')); if (hb) hb.focus({ preventScroll: true });
    return;
  }
  const si = t.closest('.lv-sti, .lv-stn');
  if (si) { const x = stGet(si.dataset.id); if (x) { stOpen(x, false); if (si.classList.contains('lv-stn')) stEditFocus(+si.dataset.k); } return; }
  const ob = t.closest('.og-btn');
  if (ob) { ogToggle(ob); const g = ob.closest('.ls-grp'); if (g && ob.getAttribute('aria-expanded') === 'true') lvSee(g, g.querySelector(':scope > .og')); return; }
  const ow = t.closest('.og-w'); if (ow) { ogShow(+ow.dataset.v, +ow.dataset.i); return; }
  const hv = t.closest('.lv-head .lv-vt, .lv-head .lv-vt2, .lv-head .lv-hr');   /* el versículo que se estudia: su texto o su cita */
  if (hv && !e.defaultPrevented) { const g = hv.closest('.ls-grp[data-v]'); if (g) { mkSheetOpen(+g.dataset.v, false); return; } }
  const go = t.closest('a.lv-go, a.ls-go');
  if (go) {                                             /* una cita: su hoja («Ver sus conexiones» lleva a ella) */
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd se abre en otra pestaña */
    e.preventDefault();
    const v = +go.dataset.v, x = +go.dataset.x || 0, g = go.closest('.ls-grp[data-v]'), vt = go.querySelector('.lv-meta small');
    const conn = go.classList.contains('lv-go') && g && !go.closest('.sr-row');
    rdSheetOpen(v, v + x, null, false, { ctx: 'row', tts: go.classList.contains('ls-go') ? go.querySelector('.ls-vt[data-v]') : go,
      meta: conn ? 'Conexión de ' + refText(+g.dataset.v, 0) + (vt ? ' · ' + vt.textContent : '') : '' });
    return;
  }
  const ex = t.closest('.lv-exp'); if (ex) { toggleRow(ex.closest('.lv-row')); return; }
  const mb = t.closest('.lv-more'); if (mb) { toggleShowAll(+mb.dataset.v); return; }
  const tg = t.closest('.ls-tog'); if (tg) toggleGroup(tg.closest('.ls-grp'));
}

/* ---------- notas y marcadores ----------
   Cada versículo (por su número de la King James) puede llevar un color y una nota: { c, n, t } en el dispositivo. El color
   tiñe el texto (Lectura y el versículo que se estudia) y es un punto en las referencias; la nota se ve en Estudio debajo
   del versículo y en Lectura con ✎. «Mis notas y marcadores» los reúne, con copia de seguridad en un archivo. */
const MK_KEY = 'conexiones-biblia-notas';
const MK_COLORS = [['amarillo', 'Amarillo'], ['verde', 'Verde'], ['azul', 'Azul'], ['rosa', 'Rosa'], ['morado', 'Morado']];
const MK_ICON = '<svg class="mk-pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5.5v13M5.5 12h13"/></svg>';
const LV_ST_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 7.5V18a1.5 1.5 0 0 0 1.5 1.5h15A1.5 1.5 0 0 0 21 18v-8a1.5 1.5 0 0 0-1.5-1.5h-7.2L10.4 6h-5.9A1.5 1.5 0 0 0 3 7.5z"/><path d="M3 11h18"/></svg>', LV_NT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 4.5h14v9.5l-5.5 5.5H5z"/><path d="M13.5 19.5V14H19"/><path d="M8.5 8.5h7M8.5 11.5h4"/></svg>';
const NOTE_SVG = LV_NT_ICON;                             /* la nota: el mismo ícono en Lectura y en Estudio (antes, «✎») */
const lvNi = () => { const s = el('span', 'lv-ni'); s.innerHTML = NOTE_SVG; return s; };
const lvStOpen = new Set(), lvNtOpen = new Set();       /* versículos con sus estudios o su nota a la vista (se conservan al redibujar) */
const rdNtOpen = new Set();                             /* en Lectura: versículos con su nota a la vista */
const XI_SVG = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
const ST_UP = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 19V5.5M6.5 11L12 5.5l5.5 5.5"/></svg>';
const ST_DN = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v13.5M6.5 13l5.5 5.5 5.5-5.5"/></svg>';
let MK = null, mkCur = -1, mkNoteT = 0;
const mkUI = { f: 'todos', q: '', sort: 'biblia' };
function mkLoad() {
  if (MK) return MK;
  try { const x = JSON.parse(localStorage.getItem(MK_KEY) || '{}'); MK = x && typeof x === 'object' && !Array.isArray(x) ? x : {}; } catch (_) { MK = {}; }
  return MK;
}
const mkGet = (v) => mkLoad()[v] || null;
const mkCount = () => Object.keys(mkLoad()).length;
const mkTag = (x) => (!x ? '' : x.c || (x.n && x.n.trim() ? 'nota' : ''));
const mkName = (c) => { const k = MK_COLORS.find((x) => x[0] === c); return k ? k[1] : ''; };
const mkFold = (t) => String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function mkSave() {
  try { localStorage.setItem(MK_KEY, JSON.stringify(MK)); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}
function mkSet(v, patch) {
  const m = mkLoad(), cur = m[v] || {}, nx = { c: cur.c || '', n: cur.n || '', t: Date.now() };
  if (patch.c != null) nx.c = patch.c;
  if (patch.n != null) nx.n = String(patch.n).slice(0, 5000);
  if (patch.n != null && nx.n.trim() && !String(cur.n || '').trim()) lvNtOpen.add(v);   /* una nota nueva se ve debajo del versículo */
  if (!nx.c && !nx.n.trim()) delete m[v]; else m[v] = nx;
  mkSave(); mkPaintV(v);
  if ($('mkList').open) mkListRender();
}
function mkPaintEl(e, x, v) {
  const tag = mkTag(x), n = x && x.n && x.n.trim() ? x.n : '';
  if ((e.dataset.mk || '') !== tag) { if (tag) e.dataset.mk = tag; else delete e.dataset.mk; }
  e.classList.toggle('mk-on', !!tag);
  if (e.classList.contains('lv-head')) {
    const inSt = stCovers(v), has = !!n || inSt;       /* con nota o en un estudio: sus botones junto al «+» */
    e.classList.toggle('mk-has', has);
    const p = e.previousElementSibling, pin = p && p.classList.contains('lv-pin') ? p : null, g = e.parentElement;
    if (pin) { if (tag) pin.dataset.mk = tag; else delete pin.dataset.mk; pin.classList.toggle('mk-has', has); }
    const mb = e.querySelector('.lv-mk');
    if (mb) mb.setAttribute('aria-label', 'Agregar color, nota o estudio a ' + refText(v, 0) + (x && x.c ? ' (marcado en ' + mkName(x.c).toLowerCase() + ')' : ''));
    const stOn = inSt && lvStOpen.has(v), ntOn = !!n && lvNtOpen.has(v);
    for (const [cls, show, on] of [['lv-sb', inSt, stOn], ['lv-nb', !!n, ntOn]]) {   /* también en la copia fija del encabezado */
      for (const b of [e.querySelector('.' + cls), pin ? pin.querySelector('.' + cls) : null]) {
        if (!b) continue;
        b.hidden = !show; b.setAttribute('aria-expanded', String(on));
      }
    }
    const sp = g ? g.querySelector(':scope > .lv-stp') : null;   /* en qué estudios está, debajo del versículo */
    if (stOn && g) { const q = lvStudyPanel(v); if (sp) sp.replaceWith(q); else lvPlace(g, q); }
    else if (sp) sp.remove();
    let np = g ? g.querySelector(':scope > .lv-ntp') : null;    /* la nota, debajo del versículo */
    if (ntOn && g) {
      if (!np) { np = lvNotePanel(v); lvPlace(g, np); }
      if (tag) np.dataset.mk = tag; else delete np.dataset.mk;
      const nt = np.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      np.querySelector('.lv-note').setAttribute('aria-label', 'Tu nota en ' + refText(v, 0) + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();
    let cl = g ? g.querySelector(':scope > .lv-clab') : null;   /* dónde empiezan sus conexiones, si arriba se ve su nota o sus estudios */
    if ((ntOn || stOn) && g) {
      if (!cl) { cl = el('p', 'lv-clab', 'Conexiones de ' + refText(v, 0)); const bx = g.querySelector(':scope > .ls-box'); if (bx) bx.before(cl); else g.append(cl); }
    } else if (cl) cl.remove();
  } else if (e.classList.contains('rd-v')) {
    let w = e.querySelector(':scope > .rd-ntw');
    const first = e.dataset.ver === (rdTwo() ? 'rv' : mainVer()), ref = refText(+e.dataset.v, +e.dataset.e - +e.dataset.v);
    if (!n) rdNtOpen.delete(v);
    if (n && first) {                                   /* el ✎, solo en la primera columna */
      if (!w) {
        w = el('span', 'rd-ntw'); const a = el('a', 'rd-nt'); a.innerHTML = NOTE_SVG;
        a.href = '#'; a.setAttribute('role', 'button'); a.dataset.v = e.dataset.v; a.dataset.e = e.dataset.e;
        a.setAttribute('aria-label', 'Tu nota en ' + ref);
        w.append('\u00a0', a); e.append(w);
      }
      w.querySelector('.rd-nt').setAttribute('aria-expanded', String(rdNtOpen.has(v)));
    } else if (w) w.remove();
    let np = e.nextElementSibling;                      /* su nota, debajo del versículo, si se pidió verla */
    if (np && !np.classList.contains('rd-ntp')) np = null;
    if (n && first && rdNtOpen.has(v)) {
      if (!np) { np = rdNotePanel(v, +e.dataset.e); e.after(np); }
      if (tag) np.dataset.mk = tag; else delete np.dataset.mk;
      const nt = np.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      np.querySelector('.rd-note').setAttribute('aria-label', 'Tu nota en ' + ref + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();
  }
}
/* debajo del versículo que se estudia: su nota, sus estudios y después las palabras originales (que son largas) */
function lvPlace(g, p) {
  let at = g.querySelector(':scope > .lv-head');
  if (p.classList.contains('lv-stp')) { const q = g.querySelector(':scope > .lv-ntp'); if (q) at = q; }
  at.after(p);
}
function lvHideBtn(v, label) {                         /* la × que oculta la nota o «En tu estudio» */
  const x = el('button', 'lv-px'); x.type = 'button'; x.dataset.v = String(v); x.innerHTML = XI_SVG; x.setAttribute('aria-label', label); x.title = label;
  return x;
}
function rdNotePanel(v, e) {                            /* Lectura: la nota debajo del versículo, como en Estudio (tocarla la cambia; × la oculta) */
  const p = el('span', 'rd-ntp'), bx = el('span', 'rd-nbx'), b = el('button', 'rd-note'), x = el('button', 'rd-npx');
  p.dataset.v = String(v);
  b.type = 'button'; b.dataset.v = String(v); b.dataset.e = String(e); b.title = 'Toca para cambiar la nota';
  b.append(lvNi(), el('span', 'lv-nt'));
  x.type = 'button'; x.dataset.v = String(v); x.innerHTML = XI_SVG; x.setAttribute('aria-label', 'Ocultar la nota'); x.title = 'Ocultar la nota';
  bx.append(b, x); p.append(bx);
  return p;
}
function lvNotePanel(v) {
  const p = el('div', 'lv-ntp'), bx = el('div', 'lv-nbox'), b = el('button', 'lv-note'); b.type = 'button'; b.dataset.v = String(v);
  b.append(lvNi(), el('span', 'lv-nt'));
  bx.append(b, lvHideBtn(v, 'Ocultar la nota'));
  p.append(bx);
  return p;
}
function lvStudyPanel(v) {                              /* cada estudio: su título (lo abre), qué pasaje es y su nota (tocarla la cambia) */
  const p = el('div', 'lv-stp'), sts = stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)), ul = el('ul');
  const hd = el('div', 'lv-phd'); hd.append(el('p', 'lv-plab', sts.length === 1 ? 'En tu estudio' : 'En tus estudios'), lvHideBtn(v, 'Ocultar en qué estudios está'));
  p.append(hd);
  for (const x of sts) {
    const k = x.it.findIndex((q) => v >= q.v && v <= q.v + q.x), q = x.it[k], li = el('li'), b = el('button', 'lv-sti');
    b.type = 'button'; b.dataset.id = x.id; b.title = 'Abrir el estudio';
    b.append(el('b', null, stTitle(x)), el('span', null, 'Pasaje ' + fmt(k + 1) + ' de ' + fmt(x.it.length) + (q.v !== v || q.x ? ' · ' + stLabel(q.v, q.x) : '')));
    li.append(b);
    if (q.n && q.n.trim()) { const nb = el('button', 'lv-stn', q.n); nb.type = 'button'; nb.dataset.id = x.id; nb.dataset.k = String(k); nb.title = 'Toca para cambiar la nota'; li.append(nb); }
    ul.append(li);
  }
  p.append(ul);
  return p;
}
/* lo que se acaba de abrir de un versículo (sus palabras en el original, sus estudios o su nota) va justo debajo de su encabezado;
   si se leía más abajo, el encabezado está fijo arriba y eso queda oculto: la página va a verlo */
function lvSee(g, q) {
  if (!g || !q) return;
  const lim = RUNH + lvCover(g), top = q.getBoundingClientRect().top;
  if (top >= lim - 1 && top < innerHeight - 120) return;
  window.scrollTo({ top: Math.max(0, top + window.scrollY - lim), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
function lvToggle(b) {                                  /* estudios o nota: mostrar u ocultar ahí mismo */
  const v = +b.dataset.v, set = b.classList.contains('lv-sb') ? lvStOpen : lvNtOpen;
  if (set.has(v)) set.delete(v); else set.add(v);
  mkPaintV(v);
}
function mkPaintV(v) {
  const b = $('listBody'); if (!b) return;
  const x = mkGet(v);
  for (const h of b.querySelectorAll('.ls-grp[data-v="' + v + '"] > .lv-head')) mkPaintEl(h, x, v);
  for (const e of b.querySelectorAll('.rd-v[data-v="' + v + '"], a.lv-go[data-v="' + v + '"]')) mkPaintEl(e, x, v);
}
/* todo lo que se ve: después de dibujar la lista y cuando cambia su tamaño (cuando llega el texto, por ejemplo) */
function mkPaintAll() {
  const b = $('listBody'); if (!b || !ready) return;
  const m = mkLoad(), anySt = stLoad().length > 0;
  if (!Object.keys(m).length && !anySt && !b.querySelector('.mk-on, .mk-has')) return;
  for (const h of b.querySelectorAll('.ls-grp[data-v] > .lv-head')) {
    const v = +h.parentElement.dataset.v;
    if (m[v] || h.classList.contains('mk-on') || h.classList.contains('mk-has') || (anySt && stCovers(v))) mkPaintEl(h, m[v] || null, v);
  }
  for (const e of b.querySelectorAll('.rd-v[data-v], a.lv-go[data-v]')) { const v = +e.dataset.v; if (m[v] || e.classList.contains('mk-on')) mkPaintEl(e, m[v] || null, v); }
}
/* la hoja: en Lectura es la del versículo; en Estudio, solo el marcador y la nota */
function mkSwatchSync(v) {
  const x = mkGet(v), c = x ? x.c || '' : '';
  for (const b of $('rdsMk').querySelectorAll('[data-mk]:not([data-mk=""])')) b.setAttribute('aria-pressed', String(b.dataset.mk === c));
  $('rdsMkNone').disabled = !c;
  const tx = $('rdsTxt'); if (c) tx.dataset.mk = c; else delete tx.dataset.mk;   /* el texto de la hoja, teñido de ese color */
}
function mkSheetSync(v) {
  mkNoteFlush();
  mkCur = v; mkSwatchSync(v);
  const x = mkGet(v), n = x ? x.n || '' : '', ta = $('rdsNote');
  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteSt').textContent = '';
  mkNoteLabel(n);
  mkInSync(v);
}
function mkInSync(v) {                                  /* en qué estudios está el versículo: tocar uno lo abre */
  const p = $('rdsIn'), sts = v >= 0 ? stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)) : [];
  p.textContent = '';
  if (!sts.length) { p.hidden = true; return; }
  p.append(sts.length === 1 ? 'Está en tu estudio ' : 'Está en tus estudios ');
  sts.forEach((x, i) => {
    if (i) p.append(i === sts.length - 1 ? ' y ' : ', ');
    const b = el('button', null, '«' + stTitle(x) + '»'); b.type = 'button'; b.dataset.id = x.id; p.append(b);
  });
  p.append('.');
  p.hidden = false;
}
function mkSheetOpen(v, note, mk) {                    /* el versículo que se estudia (su «+», su nota, su texto o su cita); mk: solo colores, nota y estudio */
  const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
  rdSheetOpen(v, v, null, note, { ctx: 'head', tts: g ? g.querySelector('.ls-vt[data-v]') : null, mk: !!mk });
}
function mkNoteLabel(n) { const b = $('rdsNoteBtn'); b.hidden = false; b.querySelector('span').textContent = n.trim() ? 'Editar la nota' : 'Escribir una nota'; }
function mkNoteEdit() {                                 /* el cuadro de la nota, listo para escribir (el botón se queda: la fila no cambia) */
  const ta = $('rdsNote'); ta.hidden = false;
  try { ta.focus({ preventScroll: true }); ta.setSelectionRange(ta.value.length, ta.value.length); } catch (_) { ta.focus(); }
}
function mkNoteFlush() {
  clearTimeout(mkNoteT); mkNoteT = 0;
  if (mkCur < 0) return;
  const ta = $('rdsNote'); if (ta.hidden) return;
  const x = mkGet(mkCur), n = ta.value;
  if ((x ? x.n || '' : '') === n) return;
  mkSet(mkCur, { n });
  $('rdsNoteSt').textContent = n.trim() ? 'Nota guardada ✓' : 'Nota borrada';
  mkNoteLabel(n);
}
/* al abrir la página sin un pasaje */
/* ---- la lista ---- */
function mkListOpen() {
  const d = $('mkList');
  mkListRender();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  if (vstate !== 'ready') loadVerseText().then(() => { if (d.open) mkListRender(); });
}
function mkListClose() { const d = $('mkList'); if (d.close) d.close(); else d.removeAttribute('open'); }
function mkListRender() {
  const m = mkLoad(), ul = $('mkUl'), all = Object.keys(m).map(Number).filter((v) => v >= 0 && v < TOTAL);
  let vs = all;
  if (mkUI.f === 'nota') vs = vs.filter((v) => m[v].n && m[v].n.trim());
  else if (mkUI.f !== 'todos') vs = vs.filter((v) => m[v].c === mkUI.f);
  const q = mkFold(mkUI.q.trim());
  const tx = (v) => (vtext && vtext[v]) || '';        /* el texto puede no haber llegado aún (al abrir la página) */
  if (q) vs = vs.filter((v) => mkFold(refText(v, 0) + ' ' + (m[v].n || '') + ' ' + tx(v)).includes(q));
  vs.sort(mkUI.sort === 'fecha' ? (a, b) => (m[b].t || 0) - (m[a].t || 0) || a - b : (a, b) => a - b);
  for (const b of $('mkF').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.f === mkUI.f));
  $('mkN').textContent = !all.length ? '' : vs.length === all.length ? plural(all.length, 'versículo', 'versículos') : vs.length + ' de ' + plural(all.length, 'versículo', 'versículos');
  ul.textContent = '';
  if (!all.length) ul.append(el('li', 'mkl-empty', 'Todavía no tienes notas ni marcadores. En Lectura, toca el número de un versículo; en Estudio, el marcador junto a su cita.'));
  else if (!vs.length) ul.append(el('li', 'mkl-empty', 'Ninguno coincide con lo que elegiste.'));
  for (const v of vs) {
    const x = m[v], li = el('li'), a = el('a', 'mkl-it'), h = el('span', 'mkl-h'), full = refText(v, 0);
    a.href = hashFor(v, 0);
    if (mkTag(x)) a.dataset.mk = mkTag(x);
    if (x.c) h.append(el('span', 'mk-dot'));
    h.append(el('b', null, full));
    if (x.c) h.append(el('span', 'mkl-c', mkName(x.c)));
    a.append(h);
    if (tx(v)) { const st = el('span', 'mkl-t'); st.append(wjNodes(mainVer(), v, [tx(v)])); a.append(st); }
    if (x.n && x.n.trim()) a.append(el('span', 'mkl-nt', x.n));
    a.addEventListener('click', (ev) => {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault();
      if (ev.target.closest && ev.target.closest('.mkl-nt')) { rdSheetOpen(v, v, null, true, { ctx: 'in', mk: true }); return; }   /* tocar la nota la edita */
      mkListClose(); goTo(full);
    });
    li.append(a); ul.append(li);
  }
  $('mkSave').disabled = !all.length && !stLoad().length && !mzLoad().length;
}
/* ---- copia de seguridad: un archivo .json (compartir en el teléfono; si no, descargar) ---- */
async function mkExport() {
  stFlush();
  const m = mkLoad(), vs = Object.keys(m).map(Number).sort((a, b) => a - b), sts = stLoad(), mzs = mzLoad();
  if (!vs.length && !sts.length && !mzs.length) return;
  const data = { app: 'Conexiones de la Biblia', tipo: 'notas, marcadores, estudios y versículos de memoria', version: 3, fecha: new Date().toISOString(),
    notas: vs.map((v) => ({ ref: refText(v, 0), v, color: m[v].c || '', nota: m[v].n || '', t: m[v].t || 0 })),
    estudios: sts.map((x) => ({ titulo: x.ti, id: x.id, t: x.t, ti: x.ti, de: x.de, it: x.it.map((p) => [p.v, p.x, p.n]), ...(x.rec ? { rec: 1 } : {}) })),
    memorizar: mzs.map((it) => ({ ref: mzLabel(it), v: it.v, x: it.x, k: it.k, t: it.t, b: it.b, d: it.d, r: it.r, f: it.f, n: it.n, ...(it.c ? { c: it.c, cv: it.cv || '' } : {}) })) };
  const now = new Date(), p2 = (n) => String(n).padStart(2, '0');
  const name = 'conexiones-copia-' + now.getFullYear() + '-' + p2(now.getMonth() + 1) + '-' + p2(now.getDate()) + '.json';   /* la fecha de aquí */
  const blob = new Blob([JSON.stringify(data, null, 1)], { type: 'application/json' });
  try {
    const f = new File([blob], name, { type: 'application/json' });
    if (navigator.canShare && navigator.share && navigator.canShare({ files: [f] })) { await navigator.share({ files: [f], title: 'Copia de mis notas, estudios y versículos de memoria' }); return; }
  } catch (err) { if (err && err.name === 'AbortError') return; }
  let framed = true; try { framed = window.self !== window.top; } catch (_) { /* dentro de otra página */ }
  if (framed) { toast('En esta vista no se pueden guardar archivos.'); return; }   /* ahí la descarga no llegaría: mejor decirlo */
  try {
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
    toast('Se guardó la copia: ' + name);
  } catch (_) { toast('No se pudo guardar la copia aquí.'); }
}
/* el aviso: en la lista de estudios, si está abierta (un aviso abajo quedaría detrás de ella); si no, abajo */
function mkSay(msg) { if ($('stList').open && !$('mkList').open) $('stLSt').textContent = msg; else toast(msg); }
async function mkImport(file) {
  let d = null;
  try { d = JSON.parse(await file.text()); } catch (_) { d = null; }
  const list = d && Array.isArray(d.notas) ? d.notas : null, sts = d && Array.isArray(d.estudios) ? d.estudios : null, mzs = d && Array.isArray(d.memorizar) ? d.memorizar : null;
  if (!list && !sts && !mzs) { mkSay('Ese archivo no es una copia de tus notas.'); return; }
  const m = mkLoad(); let n = 0;
  for (const x of list || []) {
    const v = Math.floor(+(x && x.v)); if (!(v >= 0 && v < TOTAL)) continue;
    const c = MK_COLORS.some((k) => k[0] === x.color) ? x.color : '', nota = typeof x.nota === 'string' ? x.nota.slice(0, 5000) : '';
    if (!c && !nota.trim()) continue;
    const t = +x.t || 0, cur = m[v];
    if (cur && (cur.t || 0) >= t) continue;              /* lo de este dispositivo es igual o más nuevo */
    m[v] = { c, n: nota, t }; n++;
  }
  if (n) { mkSave(); mkPaintAll(); }
  const ns = sts ? stMerge(sts) : 0;                    /* los estudios: el más reciente de cada uno */
  let nz = 0;                                           /* los versículos de memoria: el que va más adelantado */
  for (const o of mzs || []) {
    const it = mzClean(o); if (!it) continue;
    const cur = mzFind(it.v, it.x, it.k);
    if (!cur) { if (mzLoad().length >= MZ_MAXN) break; mzLoad().push(it); nz++; }
    else if (it.r > cur.r || (it.r === cur.r && it.n > cur.n)) { Object.assign(cur, it); nz++; }
    else if (it.c && !cur.c) { cur.c = it.c; cur.cv = it.cv; nz++; }   /* su propio texto, si aquí no lo tenía */
  }
  if (nz) { mzStore(); if ($('mzList').open) mzListRender(); }
  mkListRender();
  const parts = [];
  if (n) parts.push(n === 1 ? '1 nota o marcador' : n + ' notas y marcadores');
  if (ns) parts.push(ns === 1 ? '1 estudio' : ns + ' estudios');
  if (nz) parts.push(nz === 1 ? '1 versículo de memoria' : nz + ' versículos de memoria');
  mkSay(parts.length ? 'Se recuperaron ' + parts.join(' y ') + '.' : 'No había nada nuevo en la copia.');
}
function wireMk() {
  $('lsMkList').addEventListener('click', mkListOpen);
  $('mkX').addEventListener('click', mkListClose);
  const d = $('mkList');
  d.addEventListener('click', (e) => { if (e.target === d) mkListClose(); });       /* clic en el fondo */
  const f = $('mkF');
  for (const [k, name] of [['todos', 'Todos']].concat(MK_COLORS, [['nota', 'Con nota']])) {
    const b = el('button'); b.type = 'button'; b.dataset.f = k; b.setAttribute('aria-pressed', String(k === 'todos'));
    if (MK_COLORS.some((x) => x[0] === k)) { b.dataset.mk = k; b.append(el('span', 'mk-dot')); }
    b.append(document.createTextNode(name)); f.append(b);
  }
  f.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('button[data-f]'); if (!b) return; mkUI.f = b.dataset.f; mkListRender(); });
  $('mkQ').addEventListener('input', () => { mkUI.q = $('mkQ').value; mkListRender(); });
  $('mkSort').addEventListener('change', () => { mkUI.sort = $('mkSort').value; mkListRender(); });
  $('mkSave').addEventListener('click', mkExport);
  $('mkLoadBtn').addEventListener('click', () => $('mkFile').click());
  $('mkFile').addEventListener('change', (e) => { const fl = e.target.files && e.target.files[0]; if (fl) mkImport(fl); e.target.value = ''; });
  $('rdsMk').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-mk]'); if (!b || b.disabled || mkCur < 0) return;
    const x = mkGet(mkCur), c = x ? x.c || '' : '', k = b.dataset.mk;
    const nc = k === c ? '' : k, last = rdsCur && rdsCur.v === mkCur ? rdsCur.e : mkCur;   /* tocar el color que ya tiene lo quita */
    for (let i = mkCur; i <= last; i++) mkSet(i, { c: nc });
    mkSwatchSync(mkCur);
  });
  $('rdsNoteBtn').addEventListener('click', mkNoteEdit);
  $('rdsIn').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-id]'); if (!b) return;
    const x = stGet(b.dataset.id); if (!x) return;
    rdSheetClose(); stOpen(x, false);
  });
  $('rdsNote').addEventListener('input', () => { clearTimeout(mkNoteT); mkNoteT = setTimeout(mkNoteFlush, 500); $('rdsNoteSt').textContent = ''; });
  $('rdSheet').addEventListener('close', () => { mkNoteFlush(); mkCur = -1; });
  window.addEventListener('pagehide', mkNoteFlush);
  window.addEventListener('storage', (e) => { if (e.key === MK_KEY) { MK = null; mkPaintAll(); if (d.open) mkListRender(); } });   /* otra pestaña */
}

/* ---------- estudios: una lista de pasajes con título y notas ----------
   Para una clase, un sermón o un estudio bíblico: un título, una descripción y los pasajes en orden, cada uno con su nota.
   Se guardan en el dispositivo y se comparten con un enlace que lleva todo el estudio (#estudio=…, en base64): quien lo
   abre lo ve y queda en sus estudios. Si lo cambia, pasa a ser suyo (con otro nombre interno), y un enlace más nuevo de
   quien lo compartió llega como otro estudio. Al recorrer sus pasajes, una barra arriba de la lista dice cuál es
   («2 de 5») y pasa al anterior o al siguiente. */
const ST_KEY = 'conexiones-biblia-estudios', ST_MAXP = 60, ST_MAXN = 2000;
let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null, stCover = null;
function stCovers(v) {                                  /* ¿el versículo está en algún estudio? */
  if (!stCover) { stCover = new Set(); for (const x of stLoad()) for (const p of x.it) for (let i = p.v; i <= p.v + p.x; i++) stCover.add(i); }
  return stCover.has(v);
}
function stClean(x) {                                   /* un estudio bien formado, o null */
  if (!x || typeof x !== 'object' || typeof x.id !== 'string' || !/^[a-z0-9]{4,16}$/.test(x.id)) return null;
  const it = [];
  for (const p of Array.isArray(x.it) ? x.it : []) {
    const a = Array.isArray(p) ? p : [p && p.v, p && p.x, p && p.n];
    const v = Math.floor(+a[0]), w = Math.floor(+a[1] || 0);
    if (!(v >= 0 && w >= 0 && v + w < TOTAL) || it.some((q) => q.v === v && q.x === w)) continue;
    it.push({ v, x: w, n: typeof a[2] === 'string' ? a[2].slice(0, ST_MAXN) : '' });
    if (it.length >= ST_MAXP) break;
  }
  const s = { id: x.id, t: Math.max(0, Math.floor(+x.t) || 0), ti: typeof x.ti === 'string' ? x.ti.slice(0, 120) : '', de: typeof x.de === 'string' ? x.de.slice(0, ST_MAXN) : '', it };
  if (x.rec) s.rec = 1;
  return s;
}
function stLoad() {
  if (ST) return ST;
  if (!TOTAL) return [];
  let a = [];
  try { a = JSON.parse(localStorage.getItem(ST_KEY) || '[]'); } catch (_) { a = []; }
  ST = (Array.isArray(a) ? a : []).map(stClean).filter(Boolean);
  return ST;
}
function stStore() {
  stCover = null; Promise.resolve().then(mkPaintAll);   /* el listón de los versículos que entran o salen */
  try { localStorage.setItem(ST_KEY, JSON.stringify(stLoad())); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}
const stGet = (id) => stLoad().find((x) => x.id === id) || null;
const stNewId = () => (Date.now().toString(36) + Math.random().toString(36).slice(2, 6)).slice(-10);
const stTitle = (x) => x.ti.trim() || 'Estudio sin título';
const stEmpty = (x) => !x.ti.trim() && !x.de.trim() && !x.it.length;
function stDate(t) {
  const d = new Date(t), o = { day: 'numeric', month: 'long' };
  if (d.getFullYear() !== new Date().getFullYear()) o.year = 'numeric';
  try { return d.toLocaleDateString('es-MX', o); } catch (_) { return d.toLocaleDateString(); }
}
/* la cita de un pasaje: capítulos completos por su nombre («Juan 3», «Judas», «Juan 3-4») */
function stLabel(v, x) {
  const e = Math.min(TOTAL - 1, v + x), c1 = verseChap[v], c2 = verseChap[e], b = chapBook[c1];
  if (v === chapStart[c1] && e === chapStart[c2] + chapVerses[c2] - 1 && chapBook[c2] === b) {
    if (BOOKS[b][4] === 1) return BOOKS[b][0];
    return c1 === c2 ? chapLabel(c1) : BOOKS[b][0] + ' ' + chapNum[c1] + '-' + chapNum[c2];
  }
  return refText(v, x);
}
/* el texto de un pasaje con sus números: para verlo (nodos) o para copiarlo (texto) */
function stRows(v, x, max, each) {
  const e = Math.min(TOTAL - 1, v + x);
  const T = vtext || txOf(mainVer()) || [];
  let i = rowAt(v).s, pc = verseChap[v], n = 0;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !T[j]) j++;
    const t = T[i];
    if (t) {
      if (n >= max) { each(null, '[…]'); break; }
      each(x > 0 ? rowLabel(i, j - 1, pc) : '', t, i); n++; pc = verseChap[j - 1];
    }
    i = j;
  }
}
function stLabEl(lab) {                                 /* la cita, con capítulo y versículos juntos */
  const b = el('b'), i = lab.lastIndexOf(' ');
  if (i > 0 && /\d/.test(lab.slice(i))) b.append(lab.slice(0, i + 1), el('span', 'nw', lab.slice(i + 1))); else b.textContent = lab;
  return b;
}
function stTextPlain(v, x, max) { const out = []; stRows(v, x, max, (num, t) => out.push((num ? num + ' ' : '') + t)); return out.join(' '); }
function stTextNodes(v, x, max) {
  const f = document.createDocumentFragment();
  stRows(v, x, max, (num, t, i) => { if (f.childNodes.length) f.append(' '); if (num) f.append(el('span', 'std-vn', num)); f.append(i === undefined ? t : wjNodes(mainVer(), i, [t])); });
  return f;
}
/* el enlace lleva todo el estudio: { v: 1, id, t, ti, de, it: [[v, x, nota]] } en JSON y base64 (para URL) */
function stB64(str) {
  const u = new TextEncoder().encode(str); let b = '';
  for (let i = 0; i < u.length; i += 0x8000) b += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(b).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function stUnB64(t) {
  const b = atob(t.replace(/-/g, '+').replace(/_/g, '/')), u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return new TextDecoder().decode(u);
}
const stHash = (x) => '#estudio=' + stB64(JSON.stringify({ v: 1, id: x.id, t: x.t, ti: x.ti, de: x.de || undefined, it: x.it.map((p) => (p.n ? [p.v, p.x, p.n] : [p.v, p.x])) }));
const stLink = (x) => SITE + stHash(x);
function stDecode(h) {
  try { const x = stClean(JSON.parse(stUnB64(decodeURIComponent(h)))); return x && (x.ti.trim() || x.it.length) ? x : null; } catch (_) { return null; }
}
/* un cambio: la fecha y, si era un estudio recibido, desde ahora es tuyo */
function stTouch(x) {
  x.t = Date.now();
  if (x.rec) { const old = x.id; delete x.rec; x.id = stNewId(); if (stCtx === old) stCtx = x.id; }
  clearTimeout(stSaveT); stSaveT = setTimeout(stFlush, 400);
}
function stFlush() {
  clearTimeout(stSaveT);
  if (!stSaveT) return;
  stSaveT = 0;
  stStore();
  if ($('stList').open) stListRender();
  if (stCur && $('stDlg').open && /^#estudio=/.test(location.hash)) setHash(stHash(stCur), false);   /* el enlace de arriba, al día */
  stBarSync();
}
function stRemove(id) {
  ST = stLoad().filter((x) => x.id !== id); stStore();
  if (stCtx === id) stCtx = '';
  stBarSync();
}
/* juntar estudios de una copia de seguridad: los que faltan y los que vienen más nuevos */
function stMerge(arr) {
  const list = stLoad(); let n = 0;
  for (const raw of arr) {
    const x = stClean(raw); if (!x || stEmpty(x)) continue;
    const cur = list.find((y) => y.id === x.id);
    if (!cur) { list.push(x); n++; } else if (x.t > cur.t) { Object.assign(cur, x); if (!x.rec) delete cur.rec; n++; }
  }
  if (n) { stStore(); if ($('stList').open) stListRender(); }
  return n;
}
function stDlgShow(d) { if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', ''); }
function stDlgHide(d) { if (d.close) { if (d.open) d.close(); } else d.removeAttribute('open'); }
/* ---- al abrir la página ---- */
/* ---- la lista de estudios ---- */
function stListOpen() { $('stLSt').textContent = ''; stListRender(); stDlgShow($('stList')); }
function stListRender() {
  const ul = $('stUl'), list = stLoad().slice().sort((a, b) => b.t - a.t);
  ul.textContent = '';
  if (!list.length) ul.append(el('li', 'stl-empty', 'Todavía no tienes estudios. Toca «Nuevo estudio», ponle un título y agrega los pasajes en el orden en que los vas a ver.'));
  for (const x of list) {
    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', (x.rec ? 'Recibido · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t)));
    li.append(b);
    if (x.it.length) {                                  /* compartirlo (el mensaje con su enlace) sin abrirlo */
      const sh = el('button', 'stl-sh'); sh.type = 'button'; sh.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>';
      sh.setAttribute('aria-label', 'Compartir «' + stTitle(x) + '»'); sh.title = 'Compartir';
      sh.addEventListener('click', () => stShare(x, $('stLSt')));
      li.append(sh);
    }
    ul.append(li);
  }
  $('stLSave').disabled = !list.length && !Object.keys(mkLoad()).length && !mzLoad().length;
}
/* ---- un estudio: verlo o editarlo ---- */
function stOpen(x, edit, msg) {
  stCur = x; stEditing = !!edit; stUndo = null;
  $('stSt').textContent = msg || ''; $('stAddMsg').textContent = ''; $('stAddMsg').classList.remove('err'); $('stAddIn').value = '';
  stDelReset();
  stRender();
  if (acct && x.it.length) linkShort('e', stHash(x).slice(9), 0);   /* su enlace corto, listo para compartir */
  const d = $('stDlg'); stDlgShow(d); d.scrollTop = 0;
  if (edit && !x.ti.trim()) setTimeout(() => { try { $('stTi').focus(); } catch (_) { /* sin foco */ } }, 60);
  if (vstate !== 'ready') loadVerseText().then(() => { if (d.open && stCur === x && !stEditing) stRenderView(); });
}
function stRender() {
  $('stView').hidden = stEditing; $('stEditBox').hidden = !stEditing;
  $('stMenuBtn').hidden = stEditing; if (stEditing) stMenu(false);   /* editando: «Eliminar» y «Listo», abajo */
  if (stEditing) stRenderEdit(); else stRenderView();
}
function stRenderView() {
  const x = stCur, ol = $('stOl');
  $('stTitle').textContent = stTitle(x);
  $('stMeta').textContent = (x.rec ? 'Recibido por enlace · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t);
  const de = $('stDe'); de.textContent = x.de.trim(); de.hidden = !x.de.trim();
  for (const id of ['stShare', 'stRead', 'stCopy', 'stProj']) $(id).disabled = !x.it.length;
  ol.textContent = '';
  if (!x.it.length) ol.append(el('li', 'std-empty', 'Este estudio todavía no tiene pasajes. Toca «Editar» para agregarlos.'));
  x.it.forEach((p, k) => {
    const li = el('li', 'std-it'), a = el('a', 'std-ref'), lab = stLabel(p.v, p.x);
    a.href = hashFor(p.v, p.x); a.dataset.k = String(k);
    a.setAttribute('aria-label', 'Pasaje ' + (k + 1) + ': ' + lab);
    a.append(el('span', 'std-n', String(k + 1)), stLabEl(lab));
    a.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>');
    li.append(a);
    if (vstate === 'ready') { const t = el('p', 'std-tx'); t.append(stTextNodes(p.v, p.x, 12)); if (t.textContent) li.append(t); }
    if (p.n.trim()) { const nt = el('p', 'std-nt', p.n.trim()); nt.dataset.k = String(k); nt.title = 'Toca para editarla'; li.append(nt); }
    ol.append(li);
  });
}
function stGrow(ta) { ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight + 2, 360) + 'px'; }
function stRenderEdit() {
  const x = stCur, ol = $('stEdOl');
  $('stTitle').textContent = x.ti.trim() ? 'Editar el estudio' : 'Nuevo estudio';
  if ($('stTi').value !== x.ti) $('stTi').value = x.ti;
  if ($('stDeIn').value !== x.de) $('stDeIn').value = x.de;
  ol.textContent = '';
  if (!x.it.length) ol.append(el('li', 'std-empty', 'Todavía no hay pasajes. Escríbelos abajo, uno o varios a la vez: «Juan 14:1-3; Hechos 1:9-11».'));
  x.it.forEach((p, k) => {
    const li = el('li', 'std-ei'), h = el('div', 'std-eh'), lab = stLabel(p.v, p.x);
    h.append(el('span', 'std-n', String(k + 1)), stLabEl(lab));
    for (const [a, sym, name, off] of [['up', ST_UP, 'Subir', k === 0], ['dn', ST_DN, 'Bajar', k === x.it.length - 1], ['rm', XI_SVG, 'Quitar', false]]) {
      const b = el('button', 'std-ib'); b.innerHTML = sym; b.type = 'button'; b.dataset.a = a; b.dataset.k = String(k); b.disabled = off;
      b.title = name; b.setAttribute('aria-label', name + ' ' + lab); h.append(b);
    }
    const ta = el('textarea', 'std-nin'); ta.rows = 2; ta.dataset.k = String(k); ta.maxLength = ST_MAXN; ta.value = p.n;
    ta.placeholder = 'Nota (opcional)'; ta.setAttribute('aria-label', 'Nota de ' + lab);
    li.append(h, ta); ol.append(li);
  });
  requestAnimationFrame(() => { for (const ta of ol.querySelectorAll('textarea')) stGrow(ta); stGrow($('stDeIn')); });
}
function stAddItems(x, items) {                         /* sin repetir; devuelve cuántos se agregaron */
  let n = 0;
  for (const q of items) {
    if (x.it.length >= ST_MAXP) break;
    if (x.it.some((p) => p.v === q.v && p.x === q.x)) continue;
    x.it.push({ v: q.v, x: q.x, n: '' }); n++;
  }
  if (n) stTouch(x);
  return n;
}
function stNew(items) {
  const x = { id: stNewId(), t: Date.now(), ti: '', de: '', it: [] };
  for (const q of items || []) if (!x.it.some((p) => p.v === q.v && p.x === q.x)) x.it.push({ v: q.v, x: q.x, n: '' });
  stLoad().unshift(x); stStore();
  stOpen(x, true);
}
function stEditFocus(k) {                               /* editar, con el cursor en esa nota (o en la descripción, k < 0) */
  stEditing = true; stUndo = null; $('stAddMsg').textContent = ''; stRender();
  requestAnimationFrame(() => {
    const f = k < 0 ? $('stDeIn') : $('stEdOl').querySelectorAll('.std-nin')[k];
    if (!f) return;
    try { f.focus({ preventScroll: true }); } catch (_) { f.focus(); }
    try { f.scrollIntoView({ block: 'center' }); f.setSelectionRange(f.value.length, f.value.length); } catch (_) { /* sin desplazar */ }
  });
}
function stDelReset() { clearTimeout(stDelT); const b = $('stDel'); b.classList.remove('sure'); b.textContent = 'Eliminar estudio'; }
/* ---- recorrer el estudio ---- */
function stGo(x, k) {
  const p = x && x.it[k];
  if (!p || !ready) return;
  stCtx = x.id;
  stDlgHide($('stDlg')); stDlgHide($('stList'));
  goTo(stLabel(p.v, p.x));
  stBarSync();
}
function stReadAll(x) {
  if (!x || !x.it.length || !ready) return;
  stCtx = x.id;
  stDlgHide($('stDlg')); stDlgHide($('stList'));
  goTo(x.it.map((p) => stLabel(p.v, p.x)).join('; '));
  stBarSync();
}
function stBarSync() {
  const bar = $('stBar'), x = stCtx ? stGet(stCtx) : null, bl = pas.blocks;
  let k = -2;
  if (x && x.it.length && bl.length && pas.search == null && !pas.word) {
    if (bl.length === 1) k = x.it.findIndex((p) => p.v === bl[0].v0 && p.v + p.x === bl[0].v1);
    if (k < 0) k = bl.length === x.it.length && bl.every((b, i) => b.v0 === x.it[i].v && b.v1 === x.it[i].v + x.it[i].x) ? -1 : -2;
  }
  if (k === -2) { bar.hidden = true; return; }
  const n = x.it.length;
  $('stBarName').textContent = stTitle(x);
  $('stBarPos').textContent = k >= 0 ? 'Pasaje ' + (k + 1) + ' de ' + n : 'Todos: ' + plural(n, 'pasaje', 'pasajes');
  $('stBarT').setAttribute('aria-label', 'Ver el estudio «' + stTitle(x) + '»' + (k >= 0 ? ': pasaje ' + (k + 1) + ' de ' + n : ''));
  $('stBarPrev').hidden = $('stBarNext').hidden = k < 0 || n < 2;
  $('stBarPrev').disabled = k <= 0; $('stBarNext').disabled = k < 0 || k >= n - 1;
  bar.dataset.k = String(k); bar.hidden = false;
}
/* ---- agregar el pasaje que se ve, o un versículo ---- */
function stPick(items, label) {
  if (!items.length) return;
  if (!stLoad().length) { if ($('rdSheet').open) rdSheetClose(); stNew(items); return; }   /* sin estudios: uno nuevo, ya con el pasaje */
  stPickItems = items;
  $('stPWhat').textContent = '¿A qué estudio quieres agregar ' + label + '?';
  const ul = $('stPUl'); ul.textContent = '';
  for (const x of stLoad().slice().sort((a, b) => b.t - a.t)) {
    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    const has = items.every((q) => x.it.some((p) => p.v === q.v && p.x === q.x));
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', plural(x.it.length, 'pasaje', 'pasajes') + (has ? ' · ya lo tiene' : '')));
    li.append(b); ul.append(li);
  }
  stDlgShow($('stPick'));
}
function stPickDone(id) {
  const x = stGet(id); if (!x || !stPickItems) return;
  const n = stAddItems(x, stPickItems);
  stFlush();
  stDlgHide($('stPick'));
  const msg = n ? 'Se agregó a «' + stTitle(x) + '».' : 'Ya estaba en «' + stTitle(x) + '».';
  if ($('rdSheet').open) { $('rdsNoteSt').textContent = msg; mkInSync(mkCur); } else toast(msg);   /* en la hoja, el aviso va en ella */
}
/* ---- compartir y copiar ---- */
function stShareText(x, link) {
  const out = [stTitle(x)];
  if (x.de.trim()) out.push(x.de.trim());
  out.push('');
  x.it.forEach((p, k) => out.push((k + 1) + '. ' + stLabel(p.v, p.x) + (p.n.trim() ? ' — ' + p.n.trim() : '')));
  out.push('', 'Ábrelo en Conexiones de la Biblia:', link || stLink(x));
  return out.join('\n');
}
function stMenu(open, first) {
  const m = $('stMenu'), b = $('stMenuBtn');
  m.hidden = !open; b.setAttribute('aria-expanded', String(!!open));
  if (open && first) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); }
}
async function stShare(x0, msg) {                     /* el que se ve; o, desde la lista, ese (y el aviso, en la lista) */
  const x = x0 && x0.it ? x0 : stCur; if (!x || !x.it.length) return;
  if (x === stCur && $('stDlg').open) stFlush();
  const id = await linkShort('e', stHash(x).slice(9), 1500);   /* con la sesión iniciada, el enlace corto */
  const text = stShareText(x, id ? SITE + '#e=' + id : ''), data = { title: stTitle(x) + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  (msg && msg.nodeType ? msg : $('stSt')).textContent = ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.';
}
async function stCopy() {
  const x = stCur; if (!x || !x.it.length) return;
  if (vstate !== 'ready') { $('stSt').textContent = 'Espera: el texto aún se está cargando.'; return; }
  const out = [stTitle(x)];
  if (x.de.trim()) out.push(x.de.trim());
  x.it.forEach((p, k) => {
    out.push('', (k + 1) + '. ' + stLabel(p.v, p.x) + ' (' + verShort() + ')');
    const t = stTextPlain(p.v, p.x, 80); if (t) out.push(t);
    if (p.n.trim()) out.push('Nota: ' + p.n.trim());
  });
  out.push('', stLink(x));
  const ok = await copyText(out.join('\n'));
  $('stSt').textContent = ok ? 'Se copió el estudio con el texto de cada pasaje.' : 'No se pudo copiar el texto.';
}
/* ---- abrir un enlace #estudio=… ---- */
function stUnhash() { if (/^#(estudio|e)=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function stFromHash(raw) {                              /* raw: lo que va después de «#estudio=» (de un enlace corto) */
  const x = stDecode(raw != null ? raw : location.hash.slice(9));
  if (!x) { stUnhash(); toast('No se pudo abrir el estudio: el enlace está incompleto.'); return; }
  const list = stLoad(), cur = list.find((y) => y.id === x.id);
  let show = cur, msg = '';
  if (!cur) { x.rec = 1; list.unshift(x); stStore(); show = x; msg = 'Te compartieron este estudio y se guardó en «Mis estudios».'; }
  else if (x.t > cur.t) {                               /* el enlace trae una versión más nueva */
    const rec = cur.rec; Object.assign(cur, x); if (rec) cur.rec = 1; else delete cur.rec;
    stStore(); msg = 'Se actualizó con la versión del enlace.';
  }
  stOpen(show, false, msg);
}
function wireSt() {
  const dl = $('stDlg'), li = $('stList'), pk = $('stPick');
  $('lsStList').addEventListener('click', stListOpen);
  $('lsStAdd').addEventListener('click', () => { if (pas.blocks.length && pas.search == null && !pas.word) stPick(pas.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })), pas.text); });
  $('rdsStAdd').addEventListener('click', () => { if (!rdsCur) return; const v = rdsCur.v, w = Math.max(0, (rdsCur.e || v) - v); stPick([{ v, x: w }], refText(v, w)); });
  for (const [d, x] of [[li, 'stLX'], [dl, 'stX'], [pk, 'stPX']]) {
    $(x).addEventListener('click', () => stDlgHide(d));
    d.addEventListener('click', (e) => { if (e.target === d) stDlgHide(d); });     /* clic en el fondo */
  }
  $('stLNew').addEventListener('click', () => stNew());
  $('stUl').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.stl-it'); if (b) { const x = stGet(b.dataset.id); if (x) stOpen(x, false); } });
  $('stLSave').addEventListener('click', mkExport);
  $('stLLoad').addEventListener('click', () => $('mkFile').click());
  $('stPUl').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.stl-it'); if (b) stPickDone(b.dataset.id); });
  $('stPNew').addEventListener('click', () => { const it = stPickItems; stDlgHide(pk); if ($('rdSheet').open) rdSheetClose(); stNew(it); });
  /* ver */
  $('stOl').addEventListener('click', (e) => {
    const nt = e.target.closest && e.target.closest('.std-nt');
    if (nt && stCur) { stEditFocus(+nt.dataset.k); return; }   /* tocar una nota la edita */
    const a = e.target.closest && e.target.closest('.std-ref'); if (!a || !stCur) return;
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd, en otra pestaña */
    e.preventDefault(); stGo(stCur, +a.dataset.k);
  });
  $('stShare').addEventListener('click', stShare);
  const smb = $('stMenuBtn'), sm = $('stMenu');          /* ⋮: Compartir, Proyectar, Copiar el texto y Editar */
  smb.addEventListener('click', (e) => stMenu(sm.hidden, e.detail === 0));   /* con el teclado entra a la primera opción */
  sm.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && !b.disabled) stMenu(false); });
  ttsMenuKeys(sm, () => stMenu(false), smb);
  MENUS.push(['stMenu', () => stMenu(false)]);
  dl.addEventListener('cancel', (e) => { if (!sm.hidden) { e.preventDefault(); stMenu(false); smb.focus({ preventScroll: true }); } });
  dl.addEventListener('close', () => stMenu(false));
  $('stDe').addEventListener('click', () => { if (stCur) stEditFocus(-1); });   /* la descripción, también */
  $('stCopy').addEventListener('click', stCopy);
  $('stRead').addEventListener('click', () => stReadAll(stCur));
  $('stEdit').addEventListener('click', () => { stEditing = true; stUndo = null; $('stAddMsg').textContent = ''; stRender(); dl.scrollTop = 0; });
  /* editar */
  $('stTi').addEventListener('input', () => { if (!stCur) return; stCur.ti = $('stTi').value.slice(0, 120); stTouch(stCur); });
  $('stDeIn').addEventListener('input', () => { if (!stCur) return; stCur.de = $('stDeIn').value.slice(0, ST_MAXN); stTouch(stCur); stGrow($('stDeIn')); });
  $('stEdOl').addEventListener('input', (e) => {
    const ta = e.target; if (!stCur || !ta.classList || !ta.classList.contains('std-nin')) return;
    const p = stCur.it[+ta.dataset.k]; if (!p) return;
    p.n = ta.value.slice(0, ST_MAXN); stTouch(stCur); stGrow(ta);
  });
  $('stEdOl').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('.std-ib'); if (!b || b.disabled || !stCur) return;
    const k = +b.dataset.k, it = stCur.it, a = b.dataset.a, msg = $('stAddMsg');
    if (!it[k]) return;
    let fk = k;
    if (a === 'rm') {
      stUndo = { p: it[k], k }; it.splice(k, 1); fk = Math.min(k, it.length - 1);
      msg.classList.remove('err'); msg.textContent = 'Se quitó ' + stLabel(stUndo.p.v, stUndo.p.x) + '.';
      const u = el('button', 'std-undo', 'Deshacer'); u.type = 'button'; u.id = 'stUndo'; msg.append(u);
    } else {
      const j = a === 'up' ? k - 1 : k + 1; if (j < 0 || j >= it.length) return;
      [it[k], it[j]] = [it[j], it[k]]; fk = j;
    }
    stTouch(stCur); stRenderEdit();
    const nb = $('stEdOl').querySelector('.std-ib[data-a="' + a + '"][data-k="' + fk + '"]:not(:disabled)') || $('stEdOl').querySelector('.std-ib[data-k="' + fk + '"]:not(:disabled)');
    if (nb) nb.focus(); else $('stAddIn').focus();
  });
  $('stAddMsg').addEventListener('click', (e) => {
    if (!e.target.closest || !e.target.closest('#stUndo') || !stUndo || !stCur) return;
    stCur.it.splice(Math.min(stUndo.k, stCur.it.length), 0, stUndo.p); stUndo = null;
    stTouch(stCur); stRenderEdit(); $('stAddMsg').textContent = 'Se volvió a poner.';
  });
  $('stAddF').addEventListener('submit', (e) => {
    e.preventDefault();
    const inp = $('stAddIn'), t = inp.value.trim(), msg = $('stAddMsg'); if (!t || !stCur) return;
    stUndo = null;
    const r = parsePassages(t);
    if (!r.blocks.length) { msg.textContent = r.errors.join(' ') || 'Escribe un pasaje; por ejemplo, «Juan 14:1-3».'; msg.classList.add('err'); return; }
    const before = stCur.it.length, n = stAddItems(stCur, r.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })));
    const full = stCur.it.length >= ST_MAXP && n < r.blocks.length;
    msg.classList.toggle('err', !n || r.errors.length > 0);
    msg.textContent = (n ? 'Se agregó ' + stCur.it.slice(before).map((p) => stLabel(p.v, p.x)).join('; ') + '.' : full ? 'Un estudio puede tener hasta ' + ST_MAXP + ' pasajes.' : 'Ya estaba en el estudio.')
      + (r.errors.length ? ' ' + r.errors.join(' ') : '');
    if (n) { inp.value = ''; stRenderEdit(); }
  });
  $('stDone').addEventListener('click', () => { stFlush(); stEditing = false; stUndo = null; stDelReset(); $('stSt').textContent = ''; stRender(); dl.scrollTop = 0; });
  $('stDel').addEventListener('click', () => {
    const b = $('stDel'); if (!stCur) return;
    if (!b.classList.contains('sure')) {                /* dos toques: el primero pregunta */
      b.classList.add('sure'); b.textContent = '¿Eliminarlo? Toca otra vez';
      clearTimeout(stDelT); stDelT = setTimeout(stDelReset, 4000); return;
    }
    const name = stTitle(stCur); stDelReset();
    clearTimeout(stSaveT); stSaveT = 0; stRemove(stCur.id); stCur = null; stDlgHide(dl);
    if (li.open) { stListRender(); $('stLSt').textContent = 'Se eliminó «' + name + '».'; } else toast('Se eliminó «' + name + '».');
  });
  dl.addEventListener('close', () => {
    stFlush();
    const x = stCur;
    if (x && stEmpty(x)) stRemove(x.id);                /* un estudio nuevo que quedó vacío no se guarda */
    stCur = null; stEditing = false; stUndo = null; stDelReset();
    stUnhash();
    if (li.open) stListRender();
  });
  /* la barra del estudio */
  $('stBarT').addEventListener('click', () => { const x = stGet(stCtx); if (x) stOpen(x, false); });
  $('stBarPrev').addEventListener('click', () => { const x = stGet(stCtx); if (x) stGo(x, +$('stBar').dataset.k - 1); });
  $('stBarNext').addEventListener('click', () => { const x = stGet(stCtx); if (x) stGo(x, +$('stBar').dataset.k + 1); });
  $('stBarX').addEventListener('click', () => { stCtx = ''; stBarSync(); });
  window.addEventListener('pagehide', stFlush);
  window.addEventListener('storage', (e) => { if (e.key === ST_KEY) { ST = null; stCover = null; mkPaintAll(); if (li.open) stListRender(); stBarSync(); } });   /* otra pestaña */
}

/* ---------- el teclado ----------
   Al abrirse, el cuadro donde se escribe (en la hoja de un versículo o en un diálogo) se lleva a la vista dentro de
   su ventana, que ya cabe arriba del teclado. */
function wireKeyboard() {
  const vv = window.visualViewport; if (!vv) return;
  let t = 0;
  vv.addEventListener('resize', () => {
    clearTimeout(t);
    t = setTimeout(() => {
      const a = document.activeElement;
      if (a && (a.tagName === 'TEXTAREA' || a.tagName === 'INPUT') && a.closest('dialog[open]')) { try { a.scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } }
    }, 90);
  });
}

/* ---------- la flecha para ir arriba ----------
   En textos largos (más de tres pantallas), al subir con el dedo, la rueda o el teclado aparece unos segundos una flecha
   abajo a la derecha que lleva hasta arriba de la página. No sale cuando la página se mueve sola (la voz, «Continuar»,
   un enlace) ni en la primera pantalla; se va al bajar o a los 3 segundos. */
const TT = { y: 0, up: 0, down: 0, t: 0, inp: -1e9, q: false, busy: 0 };
function toTopSet(on) {
  const b = $('toTop'); clearTimeout(TT.t);
  if (on) { b.classList.add('on'); TT.t = setTimeout(() => toTopSet(false), 3000); }
  else b.classList.remove('on');
}
function toTopCheck() {
  TT.q = false;
  const y = scrollY, d = y - TT.y, h = innerHeight, on = $('toTop').classList.contains('on');
  TT.y = y;
  if (TT.busy) { if (y <= 2 || performance.now() > TT.busy) TT.busy = 0; else return; }   /* subiendo con la flecha */
  if (y < h || document.documentElement.scrollHeight < h * 3) { TT.up = TT.down = 0; if (on) toTopSet(false); return; }
  if (d < 0) {
    TT.down = 0; TT.up -= d;
    if (TT.up >= 30 && performance.now() - TT.inp < 1200) toTopSet(true);   /* solo si es la persona la que sube */
  } else if (d > 0) {
    TT.up = 0; TT.down += d;
    if (TT.down >= 30 && on) toTopSet(false);
  }
}
function wireToTop() {
  const b = $('toTop'), inp = () => { TT.inp = performance.now(); };
  window.addEventListener('wheel', inp, { passive: true });
  window.addEventListener('touchmove', inp, { passive: true });
  window.addEventListener('keydown', (e) => {          /* las teclas que suben la página (no dentro de un cuadro o un botón) */
    const t = e.target, ctl = t && t.closest && t.closest('input, textarea, select, button, a, [role="button"], [contenteditable]');
    if (!ctl && (e.key === 'ArrowUp' || e.key === 'PageUp' || e.key === ' ')) inp();
  });
  TT.y = scrollY;
  window.addEventListener('scroll', () => { if (!TT.q) { TT.q = true; requestAnimationFrame(toTopCheck); } }, { passive: true });
  b.addEventListener('click', () => {
    toTopSet(false); b.blur(); TT.busy = performance.now() + 2500; TT.up = 0;
    window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  b.addEventListener('pointerenter', () => clearTimeout(TT.t));          /* con el ratón encima no se va */
  b.addEventListener('pointerleave', () => { if (b.classList.contains('on')) toTopSet(true); });
}

/* ---------- buscar por libro, capítulo y versículo ----------
   «Libro ▾» y «Capítulo ▾» (arriba) abren la lista de los libros: tocar uno muestra sus capítulos; tocar un capítulo lo abre
   (o, con «Selección de versículo» activada, sus versículos, y tocar uno lo abre en su lugar). En ⋮: las búsquedas
   recientes, el orden de los libros (tradicional o alfabético) y la selección de versículo. Se recuerdan en el dispositivo. */
const PK_KEY = 'conexiones-biblia-libros';
const pk = { view: 'libros', open: -1, c: -1 };
function pkCfg() {
  let o = null;
  try { o = JSON.parse(localStorage.getItem(PK_KEY) || 'null'); } catch (_) { o = null; }
  return { orden: o && o.orden === 'alfabetico' ? 'alfabetico' : 'tradicional', versiculo: !!(o && o.versiculo) };
}
function pkCfgSet(k, v) { const o = pkCfg(); o[k] = v; try { localStorage.setItem(PK_KEY, JSON.stringify(o)); } catch (_) { /* sin memoria */ } }
const pkHas = () => pas.blocks.length > 0 && pas.search == null && !pas.word;
function pkSync() {                                     /* «Juan ▾» y «Cap. 3 ▾»: los del pasaje que se ve */
  const has = pkHas(), c = has ? verseChap[pas.blocks[0].v0] : -1;
  $('pkBook').setAttribute('aria-label', has ? 'Libro: ' + BOOKS[chapBook[c]][0] + ' (elegir otro)' : 'Elegir el libro');
  $('pkChap').setAttribute('aria-label', has ? 'Capítulo ' + chapNum[c] + ' (elegir otro)' : 'Elegir el capítulo');
  pkFit();
}
function pkFit() {               /* «Juan ▾ Cap. 3 ▾»; si no cabe (pantallas angostas): «Juan ▾ 3 ▾»; si aún no: «Jn ▾ 3 ▾» */
  const t = $('pkBookT'), ct = $('pkChapT');
  if (!pkHas()) { t.textContent = 'Libro'; ct.textContent = 'Capítulo'; return; }
  const c = verseChap[pas.blocks[0].v0], b = BOOKS[chapBook[c]], n = String(chapNum[c]);
  for (const [bn, cn] of [[b[0], 'Cap. ' + n], [b[0], n], [b[1], n]]) {
    t.textContent = bn; ct.textContent = cn;
    if (t.scrollWidth <= t.clientWidth + 0.5) return;
  }
}
const pkKey = (b) => { const m = /^(\d) (.*)$/.exec(BOOKS[b][0]); return m ? m[2] + ' ' + m[1] : BOOKS[b][0]; };   /* «1 Corintios» va con la C */
function pkOpen(view) {
  if (!ready) return;
  const d = $('pkDlg'), has = pkHas(), c = has ? verseChap[pas.blocks[0].v0] : -1;
  qClose(); pkMenu(false);                              /* desde el buscador flotante: se cierra */
  if (view === 'recientes') pkRecent(); else pkBooks(view === 'cap' && has ? chapBook[c] : -1, has ? chapBook[c] : -1);
  stDlgShow(d);
}
function pkClose() { pkMenu(false); stDlgHide($('pkDlg')); }
function pkHeadSet(title, back) { $('pkTitle').textContent = title; const b = $('pkBack'); b.setAttribute('aria-label', back); b.title = back; }
function pkBooks(open, show) {                          /* la lista; open: el libro con sus capítulos; show: el que se ve */
  pk.view = 'libros'; pk.open = -1; pkHeadSet('Libros', 'Cerrar');
  const body = $('pkBody'), ul = el('ul', 'pk-list'), cfg = pkCfg(), cur = pkHas() ? chapBook[verseChap[pas.blocks[0].v0]] : -1;
  const order = [...BOOKS.keys()];
  if (cfg.orden === 'alfabetico') order.sort((a, b) => pkKey(a).localeCompare(pkKey(b), 'es'));
  let sec = -1;
  for (const b of order) {
    if (cfg.orden !== 'alfabetico' && (b < 39 ? 0 : 1) !== sec) { sec = b < 39 ? 0 : 1; ul.append(el('li', 'pk-sec', sec ? 'Nuevo Testamento' : 'Antiguo Testamento')); }
    const li = el('li'), bt = el('button', 'pk-b' + (b === cur ? ' cur' : ''), BOOKS[b][0]);
    bt.type = 'button'; bt.dataset.b = String(b); bt.setAttribute('aria-expanded', 'false');
    li.append(bt); ul.append(li);
  }
  body.textContent = ''; body.append(ul);
  if (open >= 0) pkExpand(open);
  const t = body.querySelector('.pk-b[data-b="' + (open >= 0 ? open : show) + '"]');
  requestAnimationFrame(() => { const d = $('pkDlg'); if (t && d.open) d.scrollTop = Math.max(0, t.offsetTop - $('pkBody').offsetTop - 8); else d.scrollTop = 0; });
}
function pkExpand(b) {                                  /* sus capítulos, debajo (se cierra el que estaba abierto) */
  const body = $('pkBody'), was = pk.open;
  for (const g of body.querySelectorAll('.pk-grid')) { g.previousElementSibling.setAttribute('aria-expanded', 'false'); g.remove(); }
  pk.open = -1;
  if (was === b) return;
  const bt = body.querySelector('.pk-b[data-b="' + b + '"]'); if (!bt) return;
  const grid = el('div', 'pk-grid'), c0 = bookFirst[b], curC = pkHas() ? verseChap[pas.blocks[0].v0] : -1;
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Capítulos de ' + BOOKS[b][0]);
  for (let i = 0; i < BOOKS[b][4]; i++) {
    const n = el('button', 'pk-n' + (c0 + i === curC ? ' cur' : ''), String(i + 1));
    n.type = 'button'; n.dataset.c = String(c0 + i); n.setAttribute('aria-label', chapterName(c0 + i));
    grid.append(n);
  }
  bt.after(grid); bt.setAttribute('aria-expanded', 'true'); pk.open = b;
  const d = $('pkDlg'), r = grid.getBoundingClientRect();
  if (r.bottom > innerHeight - 8) d.scrollTop += Math.min(r.bottom - innerHeight + 16, bt.getBoundingClientRect().top - 70);   /* que se vean */
}
function pkVerses(c) {                                  /* los versículos del capítulo */
  pk.view = 'versiculos'; pk.c = c; pkHeadSet('Seleccionar versículo', 'Volver a los libros');
  const body = $('pkBody'), grid = el('div', 'pk-grid');
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Versículos de ' + chapterName(c));
  for (let i = 0; i < chapVerses[c]; i++) {
    const n = el('button', 'pk-n', String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);
    n.setAttribute('aria-label', refText(chapStart[c] + i, 0)); grid.append(n);
  }
  body.textContent = ''; body.append(el('h3', 'pk-sub', chapterName(c)), grid);
  $('pkDlg').scrollTop = 0;
}
function pkRecent() {
  pk.view = 'recientes'; pkHeadSet('Recientes', 'Volver a los libros');
  const body = $('pkBody'), list = recentList();
  body.textContent = '';
  if (!list.length) { body.append(el('p', 'pk-empty', 'Todavía no hay búsquedas recientes.')); return; }
  const ul = el('ul', 'pk-list');
  for (const t of list) { const li = el('li'), b = el('button', 'pk-rc', t); b.type = 'button'; b.dataset.t = t; li.append(b); ul.append(li); }
  body.append(ul); $('pkDlg').scrollTop = 0;
}
function pkGo(text, v) {                                /* abrir lo elegido (y, con un versículo en Lectura, ir a él) */
  pkClose();
  $('jump').value = text; syncClear();
  if (!runPassages(text, { clearNav: true })) return;
  addRecent(pas.text); $('jump').blur(); qClose();
  if (v == null || !rd.on) { scrollToResults(); return; }
  let n = 0;
  const seek = () => {
    const sp = [...$('listBody').querySelectorAll('.rd-v[data-v]')].find((t) => +t.dataset.v <= v && v <= +t.dataset.e);
    if (!sp) { if (++n < 240) requestAnimationFrame(seek); return; }
    window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - RUNH - 8));
    sp.classList.add('flash'); setTimeout(() => sp.classList.remove('flash'), 1900);
  };
  requestAnimationFrame(seek);
}
function pkChapGo(c) {
  if (pkCfg().versiculo) { pkVerses(c); return; }
  const b = chapBook[c]; pkGo(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c));
}
function pkVerseGo(v) {                                 /* en Lectura, el capítulo con ese versículo; en Estudio, el versículo */
  const c = verseChap[v], b = chapBook[c];
  if (rd.on) pkGo(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c), v); else pkGo(refText(v, 0));
}
function pkMenu(open) {
  const m = $('pkMenu'), btn = $('pkMenuBtn');
  if (m.hidden === !open) return;
  m.hidden = !open; btn.setAttribute('aria-expanded', String(open));
  if (!open) return;
  const cfg = pkCfg(), ic = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + k + '</svg>';
  m.textContent = '';
  const rc = el('button'); rc.type = 'button'; rc.setAttribute('role', 'menuitem'); rc.dataset.pk = 'rc';
  rc.innerHTML = ic('<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>'); rc.append(el('span', null, 'Recientes'));
  m.append(rc, el('div', 'pk-sep'));
  const group = (title, svg, val, opts, key) => {
    const h = el('div', 'pk-mh'); h.setAttribute('role', 'presentation'); h.innerHTML = ic(svg);
    const tx = el('span', null, title); tx.append(el('small', null, opts.find(([v]) => v === val)[1])); h.append(tx); m.append(h);
    for (const [v, lab] of opts) {
      const b = el('button', 'pk-opt'); b.type = 'button'; b.setAttribute('role', 'menuitemradio'); b.setAttribute('aria-checked', String(v === val));
      b.dataset.pk = key; b.dataset.val = String(v);
      const chk = el('span', 'mn-chk', '✓'); chk.setAttribute('aria-hidden', 'true'); b.append(chk, el('span', null, lab)); m.append(b);
    }
  };
  group('Orden del libro', '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M9 9.5v5.5M7 13l2 2 2-2M15 15V9.5M13 11.5l2-2 2 2"/>', cfg.orden, [['tradicional', 'Tradicional'], ['alfabetico', 'Alfabético']], 'orden');
  m.append(el('div', 'pk-sep'));
  group('Selección de versículo', '<path d="M9 7h11M9 12h11M9 17h11"/><path d="M4.5 5.5v3"/>', cfg.versiculo, [[true, 'Activado'], [false, 'Apagado']], 'versiculo');
  const f = m.querySelector('[aria-checked="true"]') || rc; try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function wirePk() {
  const d = $('pkDlg');
  $('pkBook').addEventListener('click', () => pkOpen());
  let fit = 0;
  addEventListener('resize', () => { if (!fit) fit = requestAnimationFrame(() => { fit = 0; pkFit(); }); });
  $('pkChap').addEventListener('click', () => pkOpen('cap'));
  $('pkBack').addEventListener('click', () => { if (pk.view === 'libros') pkClose(); else pkBooks(pk.view === 'versiculos' ? chapBook[pk.c] : -1, -1); });
  d.addEventListener('cancel', (e) => {                 /* Esc o «atrás»: primero el menú, luego volver a los libros */
    if (!$('pkMenu').hidden) { e.preventDefault(); pkMenu(false); return; }
    if (pk.view !== 'libros') { e.preventDefault(); pkBooks(pk.view === 'versiculos' ? chapBook[pk.c] : -1, -1); }
  });
  d.addEventListener('close', () => pkMenu(false));
  d.addEventListener('click', (e) => { if (e.target === d) pkClose(); });       /* clic en el fondo */
  $('pkBody').addEventListener('click', (e) => {
    const t = e.target.closest && e.target.closest('button'); if (!t) return;
    if (t.classList.contains('pk-b')) pkExpand(+t.dataset.b);
    else if (t.dataset.c != null) pkChapGo(+t.dataset.c);
    else if (t.dataset.v != null) pkVerseGo(+t.dataset.v);
    else if (t.dataset.t != null) pkGo(t.dataset.t);
  });
  $('pkMenuBtn').addEventListener('click', () => pkMenu($('pkMenu').hidden));
  $('pkMenu').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-pk]'); if (!b) return;
    const k = b.dataset.pk;
    pkMenu(false);
    if (k === 'rc') { pkRecent(); return; }
    pkCfgSet(k, k === 'versiculo' ? b.dataset.val === 'true' : b.dataset.val);
    if (pk.view === 'libros') pkBooks(pk.open, -1);
  });
  ttsMenuKeys($('pkMenu'), () => pkMenu(false), $('pkMenuBtn'));
  MENUS.push(['pkMenu', () => pkMenu(false)]);         /* tocar fuera lo cierra (y ese toque no hace nada más) */
}

/* ---------- continuar donde te quedaste ----------
   Se guardan en el dispositivo el último pasaje que se vio (no las búsquedas de palabras) y el versículo donde vas (el de la
   barra de arriba); al abrir la app sin un enlace, se reabre ahí, en Lectura. */
const LAST_KEY = 'conexiones-biblia-ultimo';
let lastT = 0, resuming = false;
function lastSave() {
  clearTimeout(lastT); lastT = 0;
  if (!ready || resuming || !pas.text || $('resCard').hidden) return;
  const cur = $('rdRun').hidden ? null : rdRunCur(), only = pas.search == null && !pas.word;
  if (!only) return;                                    /* una búsqueda de palabras no es un pasaje */
  let v = -1;
  if (cur) { const a = cur.classList.contains('sr-row') ? cur.querySelector('a.lv-go[data-v]') : cur; if (a && a.dataset.v != null) v = +a.dataset.v; }
  const l = v >= 0 && only && rd.runKey ? rd.runKey : pas.label || pas.text;   /* «Ester 9:12»; en una búsqueda, la búsqueda */
  try { localStorage.setItem(LAST_KEY, JSON.stringify({ t: pas.text, v, l })); } catch (_) { /* sin memoria */ }
}
function lastQ() { if (!lastT) lastT = setTimeout(lastSave, 700); }
/* al abrir la app sin un enlace: en Lectura, el último pasaje que se usó, en su lugar (la primera vez, Juan 1) */
function startLast() {
  let x = null;
  try { x = JSON.parse(localStorage.getItem(LAST_KEY) || 'null'); } catch (_) { x = null; }
  if (!rd.on) setMode(true, true);
  if (x && typeof x.t === 'string' && x.t) resumeGo(x);
  else runPassages('Juan 1', { clearNav: true });
}
function resumeGo(x) {
  resuming = true;
  if (!runPassages(x.t, { clearNav: true })) { resuming = false; return; }
  const go = () => {                                    /* (al abrir sola, no cuenta como búsqueda reciente) */
    resuming = false;
    const b = $('listBody'), v = +x.v;
    let e = null;
    if (v >= 0) {
      if (rd.on) e = b.querySelector('.rd-v[data-v="' + v + '"][data-ver="' + (rdTwo() ? 'rv' : mainVer()) + '"]') || b.querySelector('.rd-v[data-v="' + v + '"]');
      else { e = b.querySelector('.ls-grp[data-v="' + v + '"]'); if (!e) { const a = b.querySelector('.sr-row a.lv-go[data-v="' + v + '"]'); e = a && a.closest('.sr-row'); } }
    }
    if (!e) { scrollToResults(); lastQ(); return; }
    const y = e.classList.contains('ls-grp') ? grpTop(e) - RUNH : elTop(e) - RUNH;
    window.scrollTo(0, Math.max(0, Math.round(y)));
    lastQ();
  };
  loadVerseText().then(() => requestAnimationFrame(() => requestAnimationFrame(go)), go);
}
function renderLista() {
  if (!ready) return;
  ls.waitRefs = 0;
  if (pas.text) lastQ();
  pkSync();
  stBarSync();                                          /* la barra del estudio, si el pasaje es uno de sus pasajes */
  Promise.resolve().then(mkPaintAll);                   /* los marcadores, ya con la lista dibujada */
  hideVtip(); setMenu(false); pressCancel(); ttsKick(); rdSheetClose();
  if (rd.on) { renderLectura(); return; }
  if (pas.word) { renderWord(); return; }
  if (pas.search != null) { renderSearch(); return; }
  $('lsMenuBtn').hidden = false;
  const has = pas.blocks.length > 0;
  $('resCard').hidden = !has; document.body.classList.toggle('has-res', has);
  const c = state.sel, minV = minVotes(), vtxt = minV === 1 ? '1 voto' : minV + ' votos';
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  const body = $('listBody'), title = $('lsTitle'), sb = $('lsBook');
  body.textContent = '';
  syncBack();
  if (!has) {
    ls.cur = null; title.textContent = 'Pasajes a estudiar'; title.classList.remove('long'); $('chNav').hidden = true;
    $('lsSub').textContent = 'Escribe arriba uno o varios pasajes, por ejemplo «Juan 3», o palabras que recuerdes de un versículo.';
    sb.textContent = ''; sb.append(new Option('Toda la Biblia', 'all')); sb.value = 'all';
    kindCounts = [0, 0, 0, 0]; updateLegendCounts();
    syncFlt(); syncCopy(); syncViewItem(); return;
  }
  if (refsState !== 'ready') { lsWaitRefs(false); return; }
  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';
  const all = tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw;
  const perBook = new Uint32Array(NB);
  for (const it of all) perBook[chapBook[it.oc]]++;
  fillBookSelect(sb, perBook, all.length);
  const bf = ls.book === 'all' ? null : bookFilter(ls.book);
  kindCounts = [0, 0, 0, 0];                            /* con el libro elegido, para que coincidan con la lista */
  for (const it of raw) if (!bf || bf(chapBook[it.oc])) kindCounts[it.k || 0]++;
  updateLegendCounts();
  const items = bf ? all.filter((it) => bf(chapBook[it.oc])) : all;
  const groups = new Map();
  for (const it of items) { const g = groups.get(it.g); if (g) g.push(it); else groups.set(it.g, [it]); }
  const cmp = sortCmp();
  for (const g of groups.values()) g.sort(cmp);
  const view = effView(), single = pas.blocks.length === 1 && pas.blocks[0].v0 === pas.blocks[0].v1;
  const cur = { mode: 'pasajes', view, c, groups, items, blocks: pas.blocks, step: single ? 'verse' : 'chap' };
  ls.cur = cur;
  const inBook = ls.book !== 'all' ? ' en ' + bookLabel(ls.book, true) : '';
  const coTxt = kindsFilterText() ? ' · ' + kindsFilterText() : '';
  const label = pas.blocks.map((b) => b.label).join(' · ');
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + coTxt + ' · ' + plural(nv, 'versículo', 'versículos');
  if (activeFilters()) { const q = el('button', 'linkbtn', 'Quitar filtros'); q.type = 'button'; q.addEventListener('click', resetFilters); $('lsSub').append(' · ', q); }
  /* flechas: solo si todo lo consultado está en un mismo capítulo; con un solo versículo, van de versículo en versículo */
  const one = pas.blocks.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  $('chNav').hidden = !one;
  if (single) { const v = pas.blocks[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  for (const [id, w] of [['prev', 'anterior'], ['next', 'siguiente']]) {
    const t = (single ? 'Versículo ' : 'Capítulo ') + w;
    $(id).setAttribute('aria-label', t); $(id).title = t;
  }
  sr.textContent = label + ': ' + plural(items.length, 'referencia', 'referencias') + '.';
  const frag = document.createDocumentFragment();
  if (view === 'txt') {
    for (const b of pas.blocks) for (let v = b.v0; v <= b.v1; v++) frag.append(txtGroup(v, groups.get(v) || [], v === b.v0 || verseChap[v] !== verseChap[v - 1]));   /* la cita completa al empezar cada pasaje o capítulo */
  } else {
    for (const b of pas.blocks) {
      const sec = el('section', 'ps-blk'), wide = verseChap[b.v0] !== verseChap[b.v1];
      let n = 0; for (let v = b.v0; v <= b.v1; v++) n += (groups.get(v) || []).length;
      if (pas.blocks.length > 1) { const hd = el('h4', 'ps-h', b.label); hd.append(el('small', null, plural(n, 'referencia', 'referencias'))); sec.append(hd); }
      for (let v = b.v0; v <= b.v1; v++) sec.append(chipsGroup(v, groups.get(v) || [], wide ? chapNum[verseChap[v]] + ':' + verseNo(v) : String(verseNo(v)), wide));
      frag.append(sec);
    }
  }
  body.append(frag);
  syncFlt(); syncViewItem(); syncMenuItems();
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */
  const p = loadVerseText();
  const done = () => {
    if (ls.cur !== cur) return;
    if (vstate === 'ready') { fillOwnAll(); if (view === 'txt') fillRows(body); }   /* sin texto (error de red) la lista funciona igual */
    else body.querySelectorAll('.lv-txt.wait').forEach((t) => { t.textContent = 'No se pudo cargar el texto.'; });
    syncCopy();
    $('lsMsg').textContent = [vstate === 'error' ? 'No se pudo cargar el texto de los versículos; los enlaces siguen funcionando.' : '',
      capState === 'error' ? 'No se pudieron cargar las conexiones dentro de un mismo capítulo; se muestran las demás.' : '',
      tipState === 'error' ? 'No se pudieron cargar las etiquetas de cita, paralelo y eco; la lista funciona sin ellas.' : ''].filter(Boolean).join(' ');
  };
  if (vstate === 'ready') done(); else p.then(done);
  syncCopy();
}

/* Estudio antes de que lleguen las conexiones: el pasaje arriba y «Cargando las conexiones…»; al llegar, la lista.
   failed: no llegaron (con «Reintentar») */
let lsWaitGen = 0;
function lsWaitRefs(failed) {
  const label = pas.blocks.map((b) => b.label).join(' · '), title = $('lsTitle'), sub = $('lsSub'), c = state.sel, bl = pas.blocks;
  const gen = ++lsWaitGen;
  ls.waitRefs = gen;
  const single = bl.length === 1 && bl[0].v0 === bl[0].v1, one = bl.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  ls.cur = { mode: 'pasajes', view: effView(), c, groups: new Map(), items: [], blocks: bl, step: single ? 'verse' : 'chap' };
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  $('chNav').hidden = !one;
  if (single) { const v = bl[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  $('listBody').textContent = '';
  if (failed) {
    sub.textContent = 'No se pudieron cargar las conexiones. Revisa la conexión. ';
    const b = el('button', 'linkbtn', 'Reintentar'); b.type = 'button';
    b.addEventListener('click', () => { if (ls.waitRefs === gen) lsWaitRefs(false); });
    sub.append(b);
  } else {
    sub.textContent = 'Cargando las conexiones…';
    waitFirst(loadRefs(true)).then(() => { if (ls.waitRefs === gen && !rd.on) renderLista(); }, () => { if (ls.waitRefs === gen && !rd.on) lsWaitRefs(true); });
  }
  sr.textContent = label + (failed ? ': no se pudieron cargar las conexiones.' : ': cargando las conexiones.');
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();
}

/* ---------- modo Lectura: los mismos pasajes, búsquedas y números Strong, de corrido ----------
   Como en una Biblia impresa: los versículos seguidos forman párrafos con el número pequeño; al empezar un capítulo,
   su número grande; la poesía (Salmos, Job, Proverbios, Cantares y Eclesiastés 3) en renglones, como la marca la BES,
   y el título de cada salmo aparte. Las búsquedas y los números Strong se ven en el orden de la Biblia, con los
   versículos seguidos juntos. Tocar el número de un versículo abre sus conexiones más votadas y sus palabras
   originales. El modo elegido se recuerda en el dispositivo. */
const RD_KEY = 'conexiones-biblia-modo';
const RD_DATA = {"poesia":"9yj.o,9z8.1b,a0k.1e,a1z.l,a2l.1k,a46.j,a4q.22,a6t.y,a7s.11,a8u.k,a9f.s,aa8.s,ab1.x,abz.t,act.15,adz.5,ae5.d,aej.1e,afy.2n,air.1d,ak5.10,al6.f,alm.1k,an7.1y,ap6.1,ap8.2,apb.1g,aqs.5,ar8.1wd,cnm.js,d7f.4q,dc6.u,de9.7,dj7.38","titulos":"arq.1n.1c,ary.1h.20,as6.1h.20,asi.1t.2f,ass.2a.2c,at9.1g.1l,ati.1k.1p,auk.11.12,aur.1h.1n,auz.11.18,av5.11.12,avc.g.g,avh.j.h,avs.i.i,aw7.57.4h,axl.11.18,axz.11.18,ay8.11.18,ayl.1m.1s,azg.g.g,azm.g.g,azw.g.a,b0i.g.a,b0u.g.a,b18.g.a,b1h.g.g,b1s.1n.1h,b24.11.18,b2s.p.j,b3p.2e.2m,b4b.g.a,b53.1j.1k,b5f.g.a,b6j.v.v,b75.1d.1k,b7i.11.19,b7z.11.18,b8c.1e.1m,b8s.1g.1n,b9i.2h.2h,b9z.1s.1z,baa.1e.1k,baj.11.z,bax.1f.1t,bbh.g.f,bc4.2w.3i,bcn.3p.3m,bcw.1j.1q,bd2.3y.45,bd9.1g.1q,bdw.20.38,be9.2u.31,bek.1n.1r,bev.34.3d,bfc.5o.5c,bfo.1h.1w,bfw.1d.1o,bg8.1c.1j,bgj.11.19,bgt.1a.1g,bh6.11.16,bhq.1e.1y,bhx.1a.1g,biw.1h.1h,bjw.1i.1h,bkp.e.c,bl9.g.g,bm1.i.i,bmo.1u.1w,bmy.1q.1u,bna.1g.1n,bnu.i.i,bpu.g.g,bq7.1n.1s,bqq.1g.1e,br6.g.g,bre.p.n,brw.1u.1y,bs8.1f.1l,bsl.i.j,bt2.11.10,bt9.37.39,btr.r.t,bv7.x.12,bw4.13.t,byb.7.7,byt.j.j,byy.g.h,bz6.2i.27,bzy.g.a,c5b.p.o,c5o.11.19,c6j.g.h,cej.h.i,ceq.h.i,cey.r.s,cf7.h.i,cfb.r.s,cfj.h.i,cfo.h.i,cfu.v.u,cfz.h.i,cg5.h.i,cgd.h.i,cgl.r.s,cgo.h.i,ch6.r.s,ch9.h.i,ciw.g.a,cj4.11.19,cjs.11.19,ck5.g.h,ckf.1q.1i,ckm.g.h,cky.g.h,cld.t.t"};                             /* data/lectura.json: tramos de poesía y largo de cada título de salmo */
const rd = { on: false, gen: 0, id: '', poem: null, titles: null, headSeen: true, runQ: false, runKey: '', tail: 0, vw: 0, vh: 0, layQ: false };
function rdInit() {
  rd.poem = new Uint8Array(TOTAL); rd.titles = new Map();
  for (const x of RD_DATA.poesia.split(',')) { const [a, n] = x.split('.').map((y) => parseInt(y, 36)); rd.poem.fill(1, a, a + n); }
  for (const x of RD_DATA.titulos.split(',')) { const [v, a, b] = x.split('.').map((y) => parseInt(y, 36)); rd.titles.set(v, [a, b]); }
}
function setMode(on, save) {
  rd.on = !!on; document.body.classList.toggle('rd-on', rd.on);
  for (const b of $('modeSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String((b.dataset.mode === 'lectura') === rd.on));
  $('jumpLab').textContent = rd.on ? 'Pasajes a leer' : 'Pasajes a estudiar';
  if (save) { try { localStorage.setItem(RD_KEY, rd.on ? 'lectura' : 'estudio'); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
}
const rdTwo = () => verPref === 'ambas' && !!VT.bes;
const rdVerName = () => (rdTwo() ? 'Reina-Valera 1909 y Español Sencillo' : verName());
/* lo que dice la voz al empezar un pasaje: «Juan, capítulo 3», «Salmo 23», «Romanos 8, versículos 28 al 39» */
function rdSay(v0, v1) {
  const c0 = verseChap[v0], c1 = verseChap[v1], b = chapBook[c0], ps = BOOKS[b][0] === 'Salmos', one = BOOKS[b][4] === 1;
  const whole = v0 === chapStart[c0] && v1 === chapStart[c1] + chapVerses[c1] - 1;
  if (!whole) return ttsRef(v0, v1 - v0);
  if (c0 === c1) return ps ? 'Salmo ' + chapNum[c0] : one ? ttsBook(b) : ttsBook(b) + ', capítulo ' + chapNum[c0];
  return ps ? 'Salmos ' + chapNum[c0] + ' al ' + chapNum[c1] : ttsBook(b) + ', capítulos ' + chapNum[c0] + ' al ' + chapNum[c1];
}
function rdChapSay(v) {                                 /* al empezar otro capítulo (u otro libro) dentro de un mismo pasaje */
  const c = verseChap[v], b = chapBook[c];
  if (chapNum[c] === 1) return ttsBook(b) + (BOOKS[b][4] === 1 ? '' : ', capítulo 1');
  return BOOKS[b][0] === 'Salmos' ? 'Salmo ' + chapNum[c] : 'Capítulo ' + chapNum[c];
}
/* el número del versículo (o el del capítulo, grande) abre su hoja. Es un enlace y no un botón para que no se separe
   del texto al final de un renglón (un botón deja cortar la línea justo después de él) */
function rdNum(v, e, cap) {
  const a = el('a', cap ? 'rd-cn' : 'rd-n', cap ? String(chapNum[verseChap[v]]) : (e > v ? verseNo(v) + '-' + verseNo(e) : String(verseNo(v))));
  a.href = hashFor(v, e - v); a.setAttribute('role', 'button'); a.dataset.v = String(v); a.dataset.e = String(e);
  a.setAttribute('aria-label', refText(v, e - v) + ': conexiones y palabras originales');
  return a;
}
/* un pasaje en una versión. o.plain: sin número grande ni título aparte (búsquedas); o.hl(v, e): el texto resaltado */
function rdCol(v0, v1, k, o, say) {
  if (!rd.poem) rdInit();                               /* cuando ya se sabe cuántos versículos hay */
  const T = txOf(k) || vtext, col = el('div', 'rd-col'), main = k === mainVer();
  col.dataset.ver = k;
  if (rdTwo()) col.append(el('p', 'rd-lab', k === 'rv' ? 'Reina-Valera 1909' : 'Español Sencillo'));
  let para = null, poem = null, first = true, v = v0;
  const multi = verseChap[v0] !== verseChap[v1];
  if (!T[v]) { let a = v; while (a > 0 && !T[a] && v - a < 14) a--; if (T[a]) v = a; }   /* la RV1909 junta este versículo con el anterior */
  for (; v <= v1; v++) {
    const t = T[v]; if (!t) continue;
    let e = v; while (e + 1 < TOTAL && !T[e + 1] && e + 1 - v < 14) e++;
    const c = verseChap[v], start = v === chapStart[c], isPoem = !!rd.poem[v];
    if (start && (!first || multi)) {                   /* otro capítulo: en prosa lo marca su número grande; en poesía, un subtítulo */
      para = null; poem = null;
      if (!first && chapNum[c] === 1) col.append(el('h5', 'rd-book', BOOKS[chapBook[c]][0]));
      if (isPoem) col.append(el('h5', 'rd-ch', BOOKS[chapBook[c]][0] === 'Salmos' ? 'Salmo ' + chapNum[c] : 'Capítulo ' + chapNum[c]));
    }
    let text = t;
    const tl = start && !o.plain ? rd.titles.get(v) : null, tn = tl ? tl[k === 'bes' ? 1 : 0] : 0;
    if (tn) { para = null; poem = null; col.append(el('p', 'rd-tit', t.slice(0, tn).trim())); text = t.slice(tn); }
    const span = el('span', 'rd-v');
    span.dataset.v = String(v); span.dataset.e = String(e); span.dataset.ver = k;
    if (first) { if (say) span.dataset.say = say; } else if (start) span.dataset.say = rdChapSay(v);
    span.append(rdNum(v, e, start && !isPoem && !o.plain));
    if (o.hl && main) span.append(wjNodes(k, v, o.hl(v, e))); else span.append(wjNodes(k, v, [text], t.length - text.length));
    if (isPoem) {
      if (!poem) { poem = el('div', 'rd-poem'); col.append(poem); para = null; }
      const line = el('p', 'rd-q'); line.append(span); poem.append(line);
    } else {
      if (!para) { para = el('p', 'rd-p'); col.append(para); poem = null; } else para.append(' ');
      para.append(span);
    }
    first = false; v = e;
  }
  return col;
}
function rdBlock(v0, v1, o) {
  const sec = el('section', 'rd-blk');
  sec.dataset.v = String(v0); sec.dataset.label = o.label || refText(v0, v1 - v0);
  if (o.head) sec.append(el('h4', 'rd-h', o.head));
  const cols = el('div', 'rd-cols' + (rdTwo() ? ' two' : '')), say = rdSay(v0, v1);
  if (rdTwo()) cols.append(rdCol(v0, v1, 'rv', o, say + '. Reina-Valera'), rdCol(v0, v1, 'bes', o, 'Español Sencillo'));
  else cols.append(rdCol(v0, v1, mainVer(), o, say));
  sec.append(cols);
  return sec;
}
/* versículos sueltos (búsquedas, números Strong) → pasajes: los seguidos van juntos, en el orden de la Biblia */
function rdSegs(list) {
  const starts = [...new Set(list.map((v) => { const r = rowAt(v); return r.text ? r.s : v; }))].sort((a, b) => a - b), out = [];
  for (const a of starts) {
    const r = rowAt(a), e = r.text ? Math.max(a, r.e) : a, last = out[out.length - 1];
    if (last && a <= last.v1 + 1 && verseChap[a] === verseChap[last.v0]) last.v1 = Math.max(last.v1, e); else out.push({ v0: a, v1: e });
  }
  return out;
}
/* «Fin de Eclesiastés 12» y abajo «← Eclesiastés 11» y «Cantares 1 →», siempre en un renglón: si el nombre no cabe,
   se acorta («Eclesiastés» → «Ecl» → «Ec»); se ajusta al dibujar, al cambiar el tamaño de letra y al girar el teléfono */
function rdChapNav(c) {
  const nav = el('nav', 'rd-nav'), row = el('div', 'rd-nav-b');
  nav.setAttribute('aria-label', 'Capítulos');
  nav.append(el('p', 'rd-end', 'Fin de ' + chapterName(c)));
  const go = (n, prev) => {
    const b = el('button', prev ? 'btn' : 'btn rd-next'), ar = el('span', null, prev ? '←' : '→'), nl = el('span', 'rd-nl', chapterName(n));
    b.type = 'button'; ar.setAttribute('aria-hidden', 'true');
    if (prev) b.append(ar, '\u00a0', nl); else b.append(nl, '\u00a0', ar);
    b._v = chapVariants(n); b.title = chapterName(n);
    b.addEventListener('click', () => { goChapter(n); scrollToResults(); });
    row.append(b);
  };
  if (c > 0) go(c - 1, true);
  if (c < NCH - 1) go(c + 1, false);
  nav.append(row);
  return nav;
}
const rdWholeWord = (c) => (BOOKS[chapBook[c]][0] === 'Salmos' ? 'el salmo' : BOOKS[chapBook[c]][4] === 1 ? 'el libro' : 'el capítulo');
function rdHead() {
  const title = $('lsTitle'), bl = pas.blocks, c = state.sel, label = bl.map((b) => b.label).join(' · ');
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  rdSub();
  const single = bl.length === 1 && bl[0].v0 === bl[0].v1, one = bl.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  $('chNav').hidden = !one;
  if (single) { const v = bl[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  for (const [id, w] of [['prev', 'anterior'], ['next', 'siguiente']]) { const t = (single ? 'Versículo ' : 'Capítulo ') + w; $(id).setAttribute('aria-label', t); $(id).title = t; }
  ls.cur = { mode: 'lectura', view: 'lectura', c, blocks: bl, items: [], groups: new Map(), step: single ? 'verse' : 'chap' };
  sr.textContent = label + ', de corrido.';
}
function rdSub() {                                     /* «Reina-Valera 1909 · 36 versículos» (otra vez al llegar la BES, en «Las dos») */
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  $('lsSub').textContent = rdVerName() + ' · ' + plural(nv, 'versículo', 'versículos');
}
function rdPassages() {
  rdSub();
  const body = $('listBody'), bl = pas.blocks, multi = bl.length > 1, box = el('div', 'rd' + (rdTwo() ? ' two' : ''));
  for (const b of bl) box.append(rdBlock(b.v0, b.v1, { head: multi ? b.label : null, label: b.label }));
  const c = state.sel;
  if (bl.length === 1 && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1) box.append(rdChapNav(c));
  else {
    const wc = wholeChapterOf();
    if (wc >= 0) {
      const nav = el('div', 'rd-nav'), row = el('div', 'rd-nav-b one'), b = el('button', 'btn', 'Leer todo ' + rdWholeWord(wc));
      b.setAttribute('aria-label', 'Leer todo ' + rdWholeWord(wc) + ': ' + chapterName(wc)); b.title = chapterName(wc) + ' completo';
      b.type = 'button'; b.addEventListener('click', openWholeChapter); row.append(b); nav.append(row); box.append(nav);
    }
  }
  body.append(box);
  rdFitNav();
}
function rdSearch() {
  const q = pas.search, body = $('listBody'), sub = $('lsSub');
  const r = searchVerses(q), n = r.full.length, m = r.part.length, many = r.len > 1;
  srLast = { q, total: n || m, some: !n, refs: (n ? r.full : r.part).slice(0, 10).map((it) => refText(it.i, rowAt(it.i).e - it.i)) };
  const top = many ? ' · se ven los ' + SR_MAX + ' más parecidos' : ' · se ven los primeros ' + SR_MAX;
  if (n) sub.textContent = plural(n, 'versículo', 'versículos') + ' con esas palabras' + (m ? ' · abajo, otros con algunas' : n > SR_MAX ? top : '');
  else if (m) sub.textContent = (many ? 'Ninguno las tiene todas · ' + plural(m, 'versículo tiene', 'versículos tienen') + ' algunas'
    : plural(m, 'versículo', 'versículos') + ' con palabras parecidas') + (m > SR_MAX ? top : '');
  else sub.textContent = 'Ningún versículo tiene esas palabras.';
  if (r.missing.length && (n || m)) body.append(el('p', 'sr-note', (r.missing.length > 1 ? 'No aparecen' : 'No aparece') + ' en la ' + verName() + ': ' + r.missing.map((w) => '«' + w + '»').join(', ') + '.'));
  const add = (list, relax) => {
    const box = el('div', 'rd' + (rdTwo() ? ' two' : ''));
    for (const g of rdSegs(list.map((it) => it.i))) {
      box.append(rdBlock(g.v0, g.v1, { head: refText(g.v0, g.v1 - g.v0), plain: true, hl: (v) => markWords(vtext[v].normalize('NFC'), vnorm[v], r.words, relax) }));
    }
    body.append(box);
  };
  if (n) add(r.full.slice(0, SR_MAX), false);
  if (m) { if (n) body.append(el('p', 'sr-tier', 'Otros con algunas de las palabras')); add(r.part.slice(0, n ? SR_MORE : SR_MAX), true); }
  const note = !n ? 'Se busca en la ' + verName() + ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras.'
    : !m && n > SR_MAX ? 'Hay ' + fmt(n - SR_MAX) + ' más; agrega otra palabra para precisar.' : '';
  if (note) body.append(el('p', 'sr-note', note));
  sr.textContent = '«' + q + '»: ' + (n ? plural(n, 'versículo', 'versículos') + ' con esas palabras' : m ? plural(m, 'versículo', 'versículos') + ' con algunas' : 'ningún versículo') + ', de corrido.';
}
const RD_PAGE = 40;
function rdWord(gen) {
  const wq = pas.word, s = wq.s, t = s[0], body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  const L = OG.lex[t], bi = L.base.findIndex((x) => x[0] === s);
  if (bi < 0) { sub.textContent = 'Ninguna palabra de ' + (t === 'H' ? 'Antiguo' : 'Nuevo') + ' Testamento tiene el número Strong ' + s + '.'; return; }
  const id = wq.id != null && L.e[wq.id] && L.e[wq.id][4] === bi ? wq.id : L.e.findIndex((x) => x[4] === bi), en = L.e[id], base = L.base[bi];
  title.textContent = '';
  const lm = el('span', 'ls-lemma', en[0]); lm.lang = t === 'G' ? 'grc' : 'he'; lm.dir = t === 'G' ? 'ltr' : 'rtl';
  title.append(lm, ' ', el('span', 'ls-ltr', en[1]));
  pas.label = en[0] + ' · ' + s; syncBack();
  sub.textContent = ogMeaning(en[2]) + ' · Strong ' + s + ' · ' + plural(base[1], 'vez', 'veces') + ' en ' + plural(base[2], 'versículo', 'versículos');
  const all = []; let acc = 0;
  for (const d of (OG.conc[t][bi] || '').split(',')) { if (!d) continue; acc += parseInt(d, 36); all.push(acc); }
  const segs = rdSegs(all);
  wdLast = { s, meaning: en[2].split(':')[0], n: base[1], nv: base[2], nr: segs.length, lang: t === 'H' ? 'hebreo o arameo' : 'griego', refs: segs.slice(0, 10).map((g) => refText(g.v0, g.v1 - g.v0)) };
  body.append(el('p', 'sr-note', 'Pasajes de la ' + verName() + ' donde el texto ' + (t === 'H' ? 'hebreo (o arameo)' : 'griego') + ' usa esta palabra, de corrido cuando van seguidos. Va resaltada la traducción de la ' + verShort() + ': se calculó automáticamente y en algunos versículos puede faltar o no ser exacta.'));
  const box = el('div', 'rd' + (rdTwo() ? ' two' : '')), more = el('button', 'btn wd-more');
  more.type = 'button'; body.append(box, more);
  let shown = 0, hl = null;
  const mark = (v) => { const r = rowAt(v), k = r.text ? r.s : v, js = hl && hl.get(k), tx = vtext[k] || ''; return js && js.size ? [markIdx(tx, js)] : [tx]; };
  const page = () => {
    for (const g of segs.slice(shown, shown + RD_PAGE)) box.append(rdBlock(g.v0, g.v1, { head: refText(g.v0, g.v1 - g.v0), plain: true, hl: mark }));
    shown = Math.min(segs.length, shown + RD_PAGE);
    more.hidden = shown >= segs.length;
    more.textContent = 'Ver ' + fmt(Math.min(RD_PAGE, segs.length - shown)) + ' más (de ' + fmt(segs.length - shown) + ')';
  };
  more.addEventListener('click', page);
  page();
  const mv = mainVer();
  ogAlign(t, mv).then((A) => {                           /* la palabra resaltada llega aparte; si falla, el texto queda igual */
    if (gen !== rd.gen || pas.word !== wq || mainVer() !== mv || !rd.on) return;
    const line = (A[bi] || '').split(',');
    if (line.length !== all.length) return;
    const m = new Map();
    all.forEach((v, n) => {
      if (!line[n]) return;
      const r = rowAt(v), k = r.text ? r.s : v;
      let js = m.get(k); if (!js) m.set(k, (js = new Set()));
      for (const x of line[n].split('.')) js.add(parseInt(x, 36));
    });
    hl = m;
    for (const sp of box.querySelectorAll('.rd-v[data-ver="' + mv + '"]')) {
      const nb = sp.firstChild;
      while (sp.lastChild && sp.lastChild !== nb) sp.lastChild.remove();
      sp.append(wjNodes(mv, +sp.dataset.v, mark(+sp.dataset.v)));
      if (sp.classList.contains('mk-on')) mkPaintEl(sp, mkGet(+sp.dataset.v), +sp.dataset.v);   /* vuelve el ✎ de la nota */
    }
  }).catch(() => {});
}
/* lo que se espera al abrir (el libro que se lee, las conexiones de Estudio o el versículo de memoria): el resto se baja después */
const firstWaits = [];
let bgStarted = false;
function waitFirst(p) { if (!bgStarted) firstWaits.push(p.catch(() => null)); return p; }
function renderLectura() {
  const body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  const has = pas.blocks.length > 0 || pas.search != null || !!pas.word;
  $('resCard').hidden = !has; document.body.classList.toggle('has-res', has);
  $('lsFallback').hidden = true; $('lsMsg').textContent = ''; $('lsMenuBtn').hidden = false;
  /* lo mismo otra vez (otra versión, otro tema): el texto anterior se queda hasta que llega el nuevo, para no perder el lugar */
  const id = pas.word ? 'w' + pas.word.s : pas.search != null ? 's' + pas.search : 'p' + pas.text;
  const same = id === rd.id && !!body.querySelector('.rd-blk');
  rd.id = id;
  ls.cur = null; $('chNav').hidden = true;
  syncBack();
  const gen = ++rd.gen;
  if (!has) {
    body.textContent = '';
    title.textContent = 'Pasajes a leer'; title.classList.remove('long');
    sub.textContent = 'Escribe arriba uno o varios pasajes, por ejemplo «Juan 3», o palabras que recuerdes de un versículo.';
    syncFlt(); syncCopy(); syncViewItem(); syncMenuItems(); rdRunSync(); return;
  }
  if (pas.blocks.length) rdHead();
  else if (pas.search != null) { title.textContent = '«' + pas.search + '»'; title.classList.toggle('long', pas.search.length > 30); sub.textContent = 'Cargando el texto para buscar…'; }
  else { title.textContent = pas.word.s; title.classList.remove('long'); sub.textContent = 'Cargando la concordancia…'; }
  const fill = () => {
    body.textContent = '';
    if (pas.word) rdWord(gen); else if (pas.search != null) rdSearch(); else rdPassages();
    syncCopy(); syncMenuItems(); rdRunSync(); ttsKick();
  };
  const t = pas.word ? pas.word.s[0] : '';
  const k = mainVer(), bks = !t && pas.search == null && verPref !== 'ambas' ? rdBooks() : null;   /* un pasaje en una sola versión: basta con sus libros */
  if (bks ? hasBooks(k, bks) && wjSettled : vstate === 'ready' && (verPref !== 'ambas' || VT.bes) && (!t || (OG.lex[t] && OG.conc[t]))) { syncFlt(); syncViewItem(); fill(); return; }   /* ya está todo: sin esperas */
  if (!same) body.textContent = '';
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems(); rdRunSync();
  if (vstate === 'error') vprom = null;
  const need = bks ? [loadBooks(k, bks, true), wjLoad().catch(() => null)] : [loadVerseText()];
  if (!bks && verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (t) { need.push(ogLex(t), ogConc(t)); if (t === 'H') ogHebFont(); }
  const wait = waitFirst(Promise.all(need));
  wait.then(() => {
    if (gen !== rd.gen || !rd.on) return;
    if (bks ? !hasBooks(k, bks) : vstate !== 'ready') throw new Error('texto');
    fill();
  }).catch(() => {
    if (gen !== rd.gen) return;
    sub.textContent = 'No se pudo cargar el texto. Revisa la conexión y vuelve a intentarlo.'; vprom = null;
  });
}
/* la barra de arriba: aparece al bajar, cuando ya no se ve el título; dice qué pasaje se está leyendo */
function rdRunSync() {
  const run = $('rdRun'), on = !$('resCard').hidden && !rd.headSeen && !!$('listBody').querySelector(rd.on ? '.rd-v' : '.ls-grp[data-v], .sr-row');
  run.hidden = !on;
  if (!on) { rd.runKey = ''; if (menuSrc === 'bar' && !$('lsMenu').hidden) setMenu(false); return; }
  $('rdMenuBox').hidden = $('lsMenuBtn').hidden;
  const nh = $('chNav').hidden;
  for (const [a, b] of [['rdPrev', 'prev'], ['rdNext', 'next']]) {
    const x = $(a), y = $(b);
    x.hidden = nh; x.disabled = y.disabled; x.setAttribute('aria-label', y.getAttribute('aria-label') || ''); x.title = y.title;
  }
  const L = $('lsListen'); $('rdListen').hidden = L.hidden; $('rdListen').setAttribute('aria-pressed', L.getAttribute('aria-pressed') || 'false');
  rdRunLabel();
}
function rdRunLabel() {                                 /* «Ester 9:2»; si no cabe, «Est 9:2» */
  const cur = rdRunCur();
  let vs;
  if (!cur) vs = [$('lsTitle').textContent];
  else if (rd.on) vs = refVariants(+cur.dataset.v, +cur.dataset.e - +cur.dataset.v);
  else if (cur.classList.contains('sr-row')) { const a = cur.querySelector('a.lv-go[data-v]'); vs = a ? refVariants(+a.dataset.v, +a.dataset.x || 0) : [$('lsTitle').textContent]; }
  else { const v = +cur.dataset.v, r = rowAt(v); vs = refVariants(v, r.text && r.e > v ? r.e - v : 0); }
  if (vs[0] === rd.runKey) return;
  rd.runKey = vs[0];
  const t = $('rdRunT'); fitLabel(t, t, vs); t.title = vs[0];
}
/* ---------- la hoja de un versículo ---------- */
let rdsCur = null, rdsStack = [];
const RDS_POS = /^(sustantivo|verbo|adjetivo|nombre|título|gentilicio)/;
function rdSheetClose() { mkNoteFlush(); const d = $('rdSheet'); if (d.open) { if (d.close) d.close(); else d.removeAttribute('open'); } rdsCur = null; rdsStack = []; }
/* La hoja de un versículo: la misma en Estudio y en Lectura. o.ctx dice de dónde se abrió: 'rd' (un versículo de la
   Lectura), 'head' (el versículo que se estudia), 'row' (una cita de la lista: conexión, resultado de búsqueda o ficha)
   o 'in' (una conexión tocada en la misma hoja, o una nota de «Mis notas y marcadores»). o.tts: desde dónde leería la
   voz; o.meta: una línea bajo la cita; o.keep: no olvidar las hojas anteriores (para «‹»). */
function rdSheetOpen(v, e, span, note, o) {
  o = o || {};
  const d = $('rdSheet'), ctx = o.ctx || 'rd', x = e - v;
  if (!o.keep) rdsStack = [];
  rdsCur = { v, e, span, ctx, tts: o.tts || span || null, meta: o.meta || '' };
  d.classList.toggle('mk-only', !!o.mk);
  mkSheetSync(v);
  $('rdsTitle').textContent = refText(v, x);
  $('rdsBack').hidden = !rdsStack.length;
  const mt = $('rdsMeta'); mt.textContent = rdsCur.meta; mt.hidden = !rdsCur.meta;
  $('rdsSt').textContent = '';
  rdsFillText(v, x, true);                              /* siempre: en el teléfono, la hoja tapa el versículo de la página */
  const bl = pas.blocks, plain = pas.search == null && !pas.word && bl.length === 1, c = verseChap[v];
  const hg = ctx === 'head' && !rd.on ? $('listBody').querySelector('.ls-grp[data-v="' + v + '"]') : null;   /* el versículo que se estudia, en la página */
  $('rdsStudy').hidden = ctx === 'head' && !rd.on && ((plain && bl[0].v0 === v && bl[0].v1 === e) || (!!hg && !hg.classList.contains('closed')));   /* sus conexiones ya están a la vista */
  $('rdsWordsSec').hidden = !!hg && !!hg.querySelector(':scope > .og');   /* sus palabras originales ya están abiertas en la página */
  if (hg && !o.mk && !note) {                            /* lo que ya se ve debajo del versículo no se repite en la hoja: */
    if (hg.querySelector(':scope > .lv-ntp')) { $('rdsNote').hidden = true; const nb = $('rdsNoteBtn'); nb.hidden = false; nb.querySelector('span').textContent = 'Editar la nota'; }   /* su nota: solo «Editar la nota» */
    if (hg.querySelector(':scope > .lv-stp')) $('rdsIn').hidden = true;   /* ni en qué estudios está */
  }
  if (ctx === 'rd' && rd.on && !o.mk && !note && $('listBody').querySelector('.rd-ntp[data-v="' + v + '"]')) {   /* en Lectura, su nota ya se ve debajo */
    $('rdsNote').hidden = true; const nb = $('rdsNoteBtn'); nb.hidden = false; nb.querySelector('span').textContent = 'Editar la nota';
  }
  $('rdsChap').hidden = rd.on && plain && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1;   /* ya se lee el capítulo */
  const tt = rdsCur.tts;
  $('rdsListen').hidden = !TTS_OK || !tt || !tt.isConnected || !ttsItems().some((it) => it.e === tt);
  $('rdsRefsSec').hidden = ctx === 'head' && !rd.on;    /* en Estudio, sus conexiones ya están abajo */
  rdsFillRefs(v, e);
  const t = ogTest(v), wb = $('rdsWords'), wa = $('rdsWordsAll'), la = ogLangAttr(v);
  $('rdsWordsH').textContent = ogLang(v);
  wb.textContent = ''; wb.dir = t === 'H' ? 'rtl' : 'ltr'; wa.hidden = true;
  wb.append(el('p', 'rds-wait', 'Cargando…'));
  if (t === 'H') ogHebFont();
  Promise.all([ogLex(t), ogBook(chapBook[verseChap[v]])]).then(() => {
    if (!rdsCur || rdsCur.v !== v) return;
    const L = OG.lex[t], picks = [];
    let total = 0;
    for (let k = v; k <= e; k++) for (const w of ogWords(k)) {
      total++;
      const en = L.e[w.ids[w.mi]], pos = en ? L.pos[en[3]] || '' : '';
      if (picks.length < 8 && RDS_POS.test(pos)) picks.push([k, w]);
    }
    wb.textContent = '';
    for (const [k, w] of picks) {
      const wo = w.o.split('/').join('').replace(/[\s,.;:·\u0387\u037e\u05be\u05c3]+$/u, '');   /* sin la puntuación del final */
      const b = el('button', 'rds-w'), o = el('span', 'rds-wo', wo), g = el('span', 'rds-wg', w.g);
      b.type = 'button'; o.lang = la; o.dir = t === 'H' ? 'rtl' : 'ltr'; g.dir = 'ltr';
      b.append(o, g); b.setAttribute('aria-label', wo + ', ' + w.tr + ': ' + w.g);
      b.addEventListener('click', () => { rdSheetClose(); ogShow(k, w.i); });
      wb.append(b);
    }
    if (!picks.length) wb.append(el('p', 'rds-wait', 'Sin palabras originales para este versículo.'));
    wa.hidden = total <= picks.length; wa.textContent = 'Las ' + total + ' palabras';
  }, () => { if (rdsCur && rdsCur.v === v) { wb.textContent = ''; wb.append(el('p', 'rds-wait', 'No se pudieron cargar las palabras originales. Revisa la conexión.')); } });
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0; d.classList.remove('scrolled');
  if (note) mkNoteEdit();
}
/* sus conexiones más votadas (las tres primeras), con su texto: si todavía no han llegado, «Cargando las conexiones…» y
   se ponen al llegar; el texto de cada una, cuando llega el de toda la Biblia */
function rdsFillRefs(v, e) {
  const ul = $('rdsRefs'), here = () => !!rdsCur && rdsCur.v === v && rdsCur.e === e && $('rdSheet').open;
  ul.textContent = '';
  if (refsState !== 'ready') {
    $('rdsAll').hidden = true;
    const bad = rdsCur.refsBad;
    ul.append(el('li', 'rds-none', bad ? 'No se pudieron cargar las conexiones. Revisa la conexión.' : 'Cargando las conexiones…'));
    if (!bad) loadRefs(true).then(() => { if (here()) rdsFillRefs(v, e); }, () => { if (here()) { rdsCur.refsBad = true; rdsFillRefs(v, e); } });
    return;
  }
  const raw = pasItems([{ v0: v, v1: e }]), tipOn = tipState === 'ready';
  const items = (tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw).sort((a, b) => b.votes - a.votes);
  const seen = new Set(), top = [];
  for (const it of items) { const k = it.ov + ':' + it.ox; if (seen.has(k)) continue; seen.add(k); if (top.length < 3) top.push(it); }
  for (const it of top) {
    const full = refText(it.ov, it.ox), li = el('li'), a = el('a'), h = el('span', 'rds-rh'), kt = KBY[it.k || 0] ? KBY[it.k || 0].tag : '';
    a.href = hashFor(it.ov, it.ox);
    h.append(el('b', null, full), el('span', null, plural(it.votes, 'voto', 'votos') + (kt ? ' · ' + kt : '')));
    a.append(h, el('span', 'rds-rt', vstate === 'ready' ? passageText(it.ov, it.ox) : ''));
    a.addEventListener('click', (ev) => {                 /* tocar una conexión abre la suya en la misma hoja; «‹» regresa */
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault(); mkNoteFlush();
      rdsStack.push(rdsCur);
      rdSheetOpen(it.ov, it.ov + it.ox, null, false, { ctx: 'in', keep: true, meta: 'Conexión de ' + refText(v, e - v) + ' · ' + plural(it.votes, 'voto', 'votos') });
    });
    li.append(a); ul.append(li);
  }
  if (!top.length) ul.append(el('li', 'rds-none', 'No tiene conexiones con ' + plural(minVotes(), 'voto', 'votos') + ' o más.'));
  const all = $('rdsAll'); all.hidden = items.length <= top.length; all.textContent = 'Ver las ' + fmt(items.length);   /* las mismas que en Estudio */
  if (vstate !== 'ready' && top.length) loadVerseText().then(() => { if (here() && vstate === 'ready') rdsFillRefs(v, e); });
}
/* el texto del versículo o del pasaje (con «Las dos», también el de la BES) */
function rdsFillText(v, x, show) {
  const box = $('rdsTxt'); box.textContent = ''; box.hidden = !show;
  if (!show) return;
  const k = mainVer(), bs = verPref !== 'ambas' ? booksOf(v, v + x) : null, here = () => rdsCur && rdsCur.v === v && rdsCur.e === v + x;
  if (bs ? !(hasBooks(k, bs) && wjSettled) : vstate !== 'ready') {   /* en una sola versión, basta con su libro */
    box.append(el('p', 'rds-wait', 'Cargando el texto…'));
    (bs ? Promise.all([loadBooks(k, bs, true), wjLoad().catch(() => null)]) : loadVerseText()).then(() => { if (here()) rdsFillText(v, x, true); },
      () => { if (here()) { box.textContent = ''; box.append(el('p', 'rds-wait', 'No se pudo cargar el texto. Revisa la conexión.')); } });
    return;
  }
  const p = el('p', 'rds-tx'); p.append(stTextNodes(v, x, 14));
  if (rdTwo()) p.prepend(el('span', 'rds-tl', 'RV1909'));
  box.append(p);
  if (rdTwo()) {
    const q = el('p', 'rds-tx'), end = Math.min(TOTAL - 1, v + x);
    q.append(el('span', 'rds-tl', 'BES'));
    let n = 0;
    for (let i = v; i <= end; i++) {
      const t = VT.bes[i]; if (!t) continue;
      if (n >= 14) { q.append(' […]'); break; }
      if (n++) q.append(' ');
      if (x > 0) q.append(el('span', 'std-vn', rowLabel(i, i, verseChap[v])));
      q.append(wjNodes('bes', i, [t]));
    }
    box.append(q);
  }
}
/* la barrita (o el encabezado) de la hoja: deslizarla hacia abajo la cierra; si no se baja lo suficiente, regresa */
function wireSheetDrag() {
  const d = $('rdSheet'), top = d.querySelector('.rds-top');
  let id = null, y0 = 0, dy = 0, pts = [];
  const reset = () => { d.style.transition = ''; d.style.transform = ''; d.style.removeProperty('--rds-drag'); };
  top.addEventListener('pointerdown', (e) => {
    if (id !== null || (e.pointerType === 'mouse' && e.button !== 0) || e.target.closest('button, a, input, textarea')) return;   /* «×» y «‹» siguen siendo botones */
    id = e.pointerId; y0 = e.clientY; dy = 0; pts = [[e.timeStamp, e.clientY]];
    try { top.setPointerCapture(id); } catch (_) { /* sin captura */ }
    d.style.transition = 'none';
  });
  top.addEventListener('pointermove', (e) => {
    if (e.pointerId !== id) return;
    dy = Math.max(0, e.clientY - y0);
    d.style.transform = dy ? 'translateY(' + dy + 'px)' : '';
    d.style.setProperty('--rds-drag', String(Math.min(1, dy / Math.max(1, d.offsetHeight))));
    pts.push([e.timeStamp, e.clientY]); if (pts.length > 5) pts.shift();
  });
  const end = (e) => {
    if (e.pointerId !== id) return;
    id = null;
    const a = pts[0], b = pts[pts.length - 1], vel = b[0] > a[0] ? (b[1] - a[1]) / (b[0] - a[0]) : 0, h = d.offsetHeight;   /* px/ms */
    if (e.type === 'pointerup' && (dy > Math.min(140, h * 0.3) || (vel > 0.5 && dy > 24))) {   /* lo bastante abajo, o un tirón rápido: se cierra */
      d.style.transition = 'transform .18s ease-in'; d.style.transform = 'translateY(' + (h + 24) + 'px)'; d.style.setProperty('--rds-drag', '1');
      setTimeout(() => { rdSheetClose(); reset(); }, 180);
    } else if (dy) {
      d.style.transition = 'transform .2s ease-out'; d.style.transform = ''; d.style.removeProperty('--rds-drag');
      setTimeout(reset, 220);
    } else reset();
  };
  top.addEventListener('pointerup', end);
  top.addEventListener('pointercancel', end);
  d.addEventListener('scroll', () => d.classList.toggle('scrolled', d.scrollTop > 2), { passive: true });   /* una línea bajo el encabezado fijo */
}
function rdsCloseAll() { rdSheetClose(); for (const id of ['mkList', 'stList', 'stDlg', 'stPick']) stDlgHide($(id)); }
/* ---------- proyectar: un versículo a la vez, en pantalla completa y con letra grande (para la iglesia o una clase) ----------
   Desde la hoja de un versículo (su capítulo, desde ese versículo), el menú ⋮ (el pasaje; en Lectura, desde el versículo que
   está arriba) o un estudio (su título y sus pasajes). Se avanza con →, ↓, Av Pág, la barra espaciadora o Intro (lo que envían
   los controles de presentaciones) y se regresa con ←, ↑ o Re Pág; en el teléfono, tocando los lados o deslizando. «B» o «.»
   deja la pantalla en negro, «F» pone o quita la pantalla completa, «C» cambia el fondo, + y − la letra, y Esc sale.
   La letra se ajusta sola para llenar la pantalla; A− y A+ (y el fondo) se recuerdan. La pantalla no se apaga mientras tanto. */
const PJ_KEY = 'conexiones-biblia-proyectar';
const pj = { slides: [], i: 0, z: 1, claro: false, lock: null, fs: false, hideT: 0, x0: null, fitQ: false };
try { const o = JSON.parse(localStorage.getItem(PJ_KEY) || '{}'); if (+o.z > 0) pj.z = Math.min(1.6, Math.max(0.5, +o.z)); pj.claro = !!o.claro; } catch (_) { /* sin memoria: lo de siempre */ }
function pjSave() { try { localStorage.setItem(PJ_KEY, JSON.stringify({ z: pj.z, claro: pj.claro })); } catch (_) { /* sin memoria */ } }
function pjRows(a, b) {                                 /* un renglón por versículo (la RV1909 a veces junta dos) */
  const out = [];
  for (let v = a; v <= b && v < TOTAL; v++) {
    const r = rowAt(v);
    if (r.text && !(out.length && out[out.length - 1].s === r.s)) out.push({ s: r.s, e: r.e });
    if (r.e > v) v = r.e;
  }
  return out;
}
function pjChapter(v) { const c = verseChap[v]; return pjRows(chapStart[c], chapStart[c] + chapVerses[c] - 1); }
function pjText(k, s, e) {                              /* sin el título de los salmos; con sus números si son varios versículos */
  const T = VT[k] || vtext, f = document.createDocumentFragment(), tl = rd.titles && rd.titles.get(s), ns = [];
  for (let i = s; i <= e; i++) if (T[i]) ns.push(i);
  for (const i of ns) {
    const t = T[i]; let off = i === s && tl ? tl[k === 'bes' ? 1 : 0] : 0;
    while (off < t.length && t[off] === ' ') off++;
    if (f.childNodes.length) f.append(' ');
    if (ns.length > 1) f.append(el('sup', null, String(i - chapStart[verseChap[i]] + 1)));
    f.append(wjNodes(k, i, [t.slice(off)], off));
  }
  return f;
}
function pjShow() {
  const s = pj.slides[pj.i], tx = $('pjTx');
  if (!s) return;
  $('pj').classList.remove('negro');
  tx.className = 'pj-tx'; tx.textContent = ''; tx.style.fontSize = '';
  let say;
  if (s.t) {                                            /* la portada de un estudio */
    tx.classList.add('pj-ti'); tx.append(s.t); if (s.sub) tx.append(el('span', 'pj-sub', s.sub));
    say = s.t;
  } else {
    const two = verPref === 'ambas' && !!VT.bes, ref = refText(s.s, s.e - s.s);
    if (two) tx.append(el('span', 'pj-lb', 'Reina-Valera 1909'));
    tx.append(pjText(mainVer(), s.s, s.e));
    if (two) { const b = el('span', 'pj-2'); b.append(el('span', 'pj-lb', 'Español Sencillo'), pjText('bes', s.s, s.e)); tx.append(b); }
    say = ref + '. ' + tx.textContent;
    const ct = el('span', 'pj-cite', two ? ref : ref + ' · ' + verShort()); ct.id = 'pjRef'; tx.append(ct);   /* la cita, debajo del versículo (cuenta al ajustar la letra) */
  }
  $('pjN').textContent = (pj.i + 1) + ' / ' + pj.slides.length;
  $('pjPrev').disabled = pj.i <= 0; $('pjNext').disabled = pj.i >= pj.slides.length - 1;
  $('pjSay').textContent = say;
  pjFit();
}
function pjFit() {                                      /* la letra más grande con la que cabe todo (y no más de lo razonable) */
  const box = $('pjBox'), tx = $('pjTx'), H = box.clientHeight, W = box.clientWidth;
  if (!H || !W || !tx.firstChild) return;
  const fits = (px) => { tx.style.fontSize = px + 'px'; return tx.offsetHeight <= H && tx.scrollWidth <= W; };
  const fit = (max) => {
    if (fits(max)) return max;
    let lo = 12, hi = max;
    for (let n = 0; n < 10; n++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; }
    return lo;
  };
  const cap = Math.max(28, Math.min(H * 0.22, W * 0.12));
  tx.style.fontSize = Math.max(12, Math.floor(pj.z <= 1 ? fit(cap) * pj.z : fit(cap * pj.z))) + 'px';
}
function pjGo(n) { if (n < 0 || n >= pj.slides.length) return; pj.i = n; pjShow(); }
function pjZoom(f) { pj.z = Math.min(1.6, Math.max(0.5, Math.round(pj.z * f * 100) / 100)); pjSave(); pjFit(); pjCtl(true); }
function pjThSync() { const b = $('pjTh'), t = pj.claro ? 'Fondo oscuro' : 'Fondo claro'; b.setAttribute('aria-label', t); b.title = t + ' (C)'; }
function pjCtl(on) {                                    /* la barra: aparece al mover el ratón o al tocar en medio, y se va sola */
  const d = $('pj'), bar = $('pjBar');
  clearTimeout(pj.hideT);
  d.classList.toggle('ctl', !!on);
  if (on) pj.hideT = setTimeout(() => { if (bar.matches(':hover') || bar.contains(document.activeElement)) pjCtl(true); else d.classList.remove('ctl'); }, 3000);
}
async function pjWake(on) {                             /* que la pantalla no se apague mientras se proyecta */
  try {
    if (on) { if (!pj.lock && navigator.wakeLock) { pj.lock = await navigator.wakeLock.request('screen'); pj.lock.addEventListener('release', () => { pj.lock = null; }); } }
    else if (pj.lock) { const l = pj.lock; pj.lock = null; await l.release(); }
  } catch (_) { pj.lock = null; }                       /* sin permiso: se apaga como siempre */
}
function pjFs(on) {                                     /* la del navegador, solo si se pide (botón o F, en la computadora); va el contenido de la proyección */
  const w = $('pjIn');
  if (!document.fullscreenEnabled || !w.requestFullscreen) return;
  if (on && document.fullscreenElement !== w) w.requestFullscreen({ navigationUI: 'hide' }).then(() => { pj.fs = true; }, () => { /* no se pudo: ocupa la ventana */ });
  else if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => { /* ya había salido */ });
}
const pjFsOn = () => document.fullscreenElement === $('pjIn');
/* make: arma las diapositivas cuando ya está el texto; start: el versículo con el que empieza (o null: la primera) */
function pjOpen(make, start) {
  const d = $('pj');
  d.classList.toggle('claro', pj.claro); d.classList.remove('negro', 'ctl');
  pj.slides = []; pj.i = 0;
  $('pjTx').className = 'pj-tx'; $('pjTx').textContent = ''; $('pjN').textContent = '';
  if (!d.open) d.showModal();
  $('pjStage').focus({ preventScroll: true });
  $('pjFs').hidden = !document.fullscreenEnabled || !matchMedia('(hover: hover) and (pointer: fine)').matches;   /* solo en la computadora, si se pide */
  pjThSync(); pjWake(true); pjCtl(true);                /* ocupa la ventana: la del navegador siempre muestra un aviso para salir */
  const go = () => {
    if (!d.open) return;
    if (!rd.poem) rdInit();
    pj.slides = (vstate === 'ready' && make()) || [];
    if (!pj.slides.length) { $('pjTx').textContent = 'No se pudo cargar el texto.'; return; }
    pj.i = start == null ? 0 : Math.max(0, pj.slides.findIndex((x) => !x.t && x.s <= start && start <= x.e));
    pjShow();
  };
  const need = [];
  if (vstate !== 'ready') need.push(loadVerseText());
  if (verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (need.length) { $('pjTx').textContent = 'Cargando…'; Promise.all(need).then(go, go); } else go();
}
function wireProject() {
  const d = $('pj'), stage = $('pjStage');
  $('pjX').addEventListener('click', () => { if (pjFsOn()) document.exitFullscreen().catch(() => { /* ya había salido */ }); d.close(); });
  $('pjPrev').addEventListener('click', () => pjGo(pj.i - 1));
  $('pjNext').addEventListener('click', () => pjGo(pj.i + 1));
  $('pjSm').addEventListener('click', () => pjZoom(1 / 1.15));
  $('pjLg').addEventListener('click', () => pjZoom(1.15));
  $('pjTh').addEventListener('click', () => { pj.claro = !pj.claro; d.classList.toggle('claro', pj.claro); pjThSync(); pjSave(); });
  $('pjFs').addEventListener('click', () => pjFs(!pjFsOn()));
  $('pjBar').addEventListener('click', (e) => { if (e.detail) stage.focus({ preventScroll: true }); pjCtl(true); });   /* con el dedo o el ratón: las teclas siguen funcionando */
  d.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const k = e.key;
    if ((k === ' ' || k === 'Enter') && e.target.closest && e.target.closest('.pj-bar button')) return;   /* un botón de la barra, con el teclado */
    let ok = true;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter', 'n', 'N'].includes(k)) pjGo(pj.i + 1);
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace', 'p', 'P'].includes(k)) pjGo(pj.i - 1);
    else if (k === 'Home') pjGo(0);
    else if (k === 'End') pjGo(pj.slides.length - 1);
    else if (k === 'b' || k === 'B' || k === '.') d.classList.toggle('negro');
    else if (k === 'f' || k === 'F') pjFs(!pjFsOn());
    else if (k === 'F5') pjFs(true);                     /* el botón de «iniciar presentación» de algunos controles: pantalla completa, sin recargar la página */
    else if (k === 'c' || k === 'C') $('pjTh').click();
    else if (k === '+' || k === '=') pjZoom(1.15);
    else if (k === '-' || k === '_') pjZoom(1 / 1.15);
    else if (k === 'Tab') { pjCtl(true); ok = false; }
    else ok = false;
    if (ok) e.preventDefault();
  });
  d.addEventListener('pointerdown', (e) => { pj.x0 = e.target.closest('.pj-bar') ? null : { x: e.clientX, y: e.clientY }; });
  d.addEventListener('pointerup', (e) => {                /* tocar los lados: anterior y siguiente; en medio, la barra; deslizar también cambia */
    const s = pj.x0; pj.x0 = null;
    if (!s || e.target.closest('.pj-bar')) return;
    const dx = e.clientX - s.x, dy = e.clientY - s.y;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) { pjGo(pj.i + (dx < 0 ? 1 : -1)); return; }
    if (Math.abs(dx) > 12 || Math.abs(dy) > 12) return;
    if (d.classList.contains('negro')) { d.classList.remove('negro'); return; }
    const w = window.innerWidth;
    if (e.clientX < w * 0.3) pjGo(pj.i - 1); else if (e.clientX > w * 0.7) pjGo(pj.i + 1); else pjCtl(!d.classList.contains('ctl'));
  });
  d.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' && e.buttons === 0) pjCtl(true); });
  d.addEventListener('close', () => { clearTimeout(pj.hideT); pjWake(false); if (pj.fs) { pj.fs = false; if (document.fullscreenElement) document.exitFullscreen().catch(() => { /* ya había salido */ }); } d.classList.remove('ctl', 'negro'); });
  document.addEventListener('fullscreenchange', () => { if (!pjFsOn()) pj.fs = false; });
  window.addEventListener('resize', () => { if (d.open && !pj.fitQ) { pj.fitQ = true; requestAnimationFrame(() => { pj.fitQ = false; pjFit(); }); } });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && d.open) pjWake(true); });
  /* los botones que lo abren */
  $('rdsProj').addEventListener('click', () => { const c = rdsCur; if (!c) return; const v = c.v; rdsCloseAll(); pjOpen(() => pjChapter(v), v); });
  $('lsProj').addEventListener('click', () => {
    const bl = pas.blocks.slice(); if (!bl.length) return;
    let start = bl[0].v0;
    const cur = rdRunCur(), cv = cur && cur.dataset && cur.dataset.v ? +cur.dataset.v : -1;   /* desde el versículo que va arriba (el de la barra) */
    if (bl.some((b) => b.v0 <= cv && cv <= b.v1)) start = cv;
    pjOpen(() => { let rows = []; for (const b of bl) rows = rows.concat(pjRows(b.v0, b.v1)); return rows.length === 1 ? pjChapter(rows[0].s) : rows; }, start);
  });
  $('stProj').addEventListener('click', () => {
    const x = stCur; if (!x || !x.it.length) return;
    const its = x.it.map((p) => [p.v, p.x]), ti = stTitle(x);
    pjOpen(() => { let rows = [{ t: ti, sub: plural(its.length, 'pasaje', 'pasajes') }]; for (const [v, n] of its) rows = rows.concat(pjRows(v, v + n)); return rows; }, null);
  });
}
/* ---------- memorizar: versículos de memoria con repasos cada vez más espaciados ----------
   Cada versículo (o pasaje de hasta MZ_MAXV versículos) se guarda en el dispositivo con su versión y su «caja» (b): 0 es
   nuevo o por repasar; cada vez que se dice bien de memoria sube una y el repaso siguiente se aleja (MZ_IV días: mañana,
   a los 2, 4, 7, 15, 30, 60 y 120 días); si se dice mal, baja dos y queda para hoy. Solo cuenta el primer acierto del día
   (r) y solo se baja una vez al día (f). d: el día del repaso siguiente (días desde 1970 en la hora de aquí).
   Para practicar: Leer (y escuchar), Ocultar (de una cuarta parte a todas las palabras), Iniciales (solo la primera letra)
   y De memoria (escribir la primera letra de cada palabra; con hasta 1 de cada 20 palabras mal, cuenta como bien). */
const MZ_KEY = 'conexiones-biblia-memorizar', MZ_MAXV = 12, MZ_MAXN = 500, MZ_IV = [0, 1, 2, 4, 7, 15, 30, 60, 120], MZ_SABE = 6;
let MZ = null;
const mz = { it: null, queue: [], p: 'leer', ws: [], perm: [], lv: 1, pos: 0, err: 0, hint: 0, done: false, last: null, val: '', gen: 0, talk: false, plain: '', undo: null };
const mzToday = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 864e5);
const mzFold = (t) => t.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
const mzId = (it) => it.v + ':' + it.x + ':' + it.k;
const mzLabel = (it) => refText(it.v, it.x);
const mzDue = (it, t = mzToday()) => it.d <= t;
const MZ_MAXC = 3000, MZ_CITE = 'conexiones-biblia-memorizar-cita';
const mzVer = (it) => it.c ? (it.cv || 'Texto propio') : VERS[it.k].short;   /* la versión que se memoriza (o la que él escribió) */
function mzCiteGet() { try { return localStorage.getItem(MZ_CITE) !== '0'; } catch (_) { return true; } }   /* marcada, si no la quitó */
function mzClean(o) {                                   /* uno bien formado, o null */
  if (!o || typeof o !== 'object') return null;
  const v = Math.floor(+o.v), x = Math.floor(+o.x || 0), k = o.k === 'bes' || o.k === 'rv' ? o.k : null;
  if (!k || !(v >= 0 && x >= 0 && x < MZ_MAXV && v + x < TOTAL)) return null;
  const t0 = mzToday(), int = (y, lo, hi, dflt) => { const n = Math.floor(+y); return Number.isFinite(n) ? Math.min(hi, Math.max(lo, n)) : dflt; };
  const c = typeof o.c === 'string' ? o.c.replace(/\r\n?/g, '\n').trim().slice(0, MZ_MAXC) : '', cv = c && typeof o.cv === 'string' ? o.cv.replace(/\s+/g, ' ').trim().slice(0, 24) : '';
  return { v, x, k, t: Math.max(0, Math.floor(+o.t) || 0), b: int(o.b, 0, MZ_IV.length - 1, 0), d: int(o.d, 0, t0 + 400, t0),
    r: int(o.r, -1, t0 + 1, -1), f: int(o.f, -1, t0 + 1, -1), n: int(o.n, 0, 1e6, 0), ...(c ? { c, cv } : {}) };   /* c: su propio texto; cv: de qué versión */
}
function mzLoad() {
  if (MZ) return MZ;
  if (!TOTAL) return [];
  let a = [];
  try { a = JSON.parse(localStorage.getItem(MZ_KEY) || '[]'); } catch (_) { a = []; }
  const ids = new Set();
  MZ = (Array.isArray(a) ? a : []).map(mzClean).filter((it) => it && !ids.has(mzId(it)) && ids.add(mzId(it))).slice(0, MZ_MAXN);
  return MZ;
}
function mzStore() {
  try { localStorage.setItem(MZ_KEY, JSON.stringify(mzLoad())); } catch (_) { mzSay('No se pudo guardar en este dispositivo.'); }
  tabSync();
}
const mzFind = (v, x, k) => mzLoad().find((it) => it.v === v && it.x === x && it.k === k) || null;
function mzAdd(v, x, k) {                               /* [el versículo, si es nuevo]; null si ya hay demasiados */
  let it = mzFind(v, x, k);
  if (it) return [it, false];
  const L = mzLoad(); if (L.length >= MZ_MAXN) return [null, false];
  it = { v, x, k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0 };
  L.push(it); mzStore();
  return [it, true];
}
/* el aviso: dentro de la ventana que está abierta (un aviso abajo quedaría detrás de ella) */
function mzSay(msg) { if ($('mzDlg').open) mzMeta(msg); else if ($('mzList').open) { const m = $('mzMsg'); m.classList.add('err'); m.textContent = msg; } else toast(msg); }
function mzWhen(d) {                                    /* «hoy», «mañana», «en 4 días (6 de diciembre)» */
  const n = d - mzToday();
  if (n <= 0) return 'hoy';
  if (n === 1) return 'mañana';
  const dt = new Date(d * 864e5 + new Date().getTimezoneOffset() * 60000 + 12 * 36e5);   /* el mediodía de ese día */
  let f = ''; try { f = dt.toLocaleDateString('es-MX', { day: 'numeric', month: 'long' }); } catch (_) { f = dt.toDateString(); }
  return 'en ' + n + ' días (' + f + ')';
}
function mzStatus(it, t = mzToday()) {
  const sabe = it.b >= MZ_SABE ? 'De memoria ✓ · ' : '';
  if (!mzDue(it, t)) return sabe + 'Próximo repaso: ' + mzWhen(it.d);
  return sabe + (it.n ? 'Para repasar hoy' : 'Nuevo · para practicar hoy');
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
  if (mz.cite && nt) { const ct = el('span', 'mz-ct', '— '); tx.append(ct); put(ct, mzLabel(it), 0, null); }   /* la cita, al final: también se memoriza */
  mz.ws = ws; mz.plain = plain.join(' ');
  mz.perm = mzPerm(ws.length, it.v * 31 + it.x * 7 + (k === 'bes' ? 3 : 0));
  if (!nt) tx.append(el('p', 'mz-msg', 'La ' + VERS[k].short + ' no tiene texto propio para ' + (it.x ? 'este pasaje' : 'este versículo') + '. Puedes escribirlo con «Editar el texto del pasaje».'));
  return nt > 0;
}
const MZ_TIPS = {
  leer: 'Léelo con calma, mejor en voz alta, y fíjate en la cita.',
  ocultar: 'Dilo completo, también lo que está oculto. Toca una raya para ver la palabra.',
  letras: 'Dilo completo viendo solo la primera letra de cada palabra. Toca una para verla.',
  memoria: 'Escribe la primera letra de cada palabra, en orden. Si no te acuerdas, toca «Pista».'
};
const MZ_STEPS = ['leer', 'ocultar', 'letras', 'memoria'];
const MZ_NAME = { leer: ['Leer', 'Leer'], ocultar: ['Ocultar', 'Ocultar palabras'], letras: ['Iniciales', 'Solo las iniciales'], memoria: ['De memoria', 'Decirlo de memoria'] };
function mzStep(p) {
  if (p !== mz.p) mzHush();                             /* otro paso: la voz se calla */
  mz.p = p;
  for (const b of $('mzSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.p === p));
  const ok = mz.ws.length > 0;
  $('mzTip').textContent = ok ? MZ_TIPS[p] : '';
  $('mzFoot').hidden = !ok;
  $('mzOcultar').hidden = p !== 'ocultar'; $('mzMem').hidden = p !== 'memoria';
  $('mzOpts').hidden = p !== 'leer';                   /* cuántos versículos, la cita y el texto: al leerlo */
  $('mzTx').className = 'mz-tx p-' + p;
  for (const w of mz.ws) w.e.className = 'mz-w' + (w.wj ? ' wj' : '');
  if (p === 'ocultar') mzLevel(mz.lv);
  if (p === 'memoria' && ok) mzRound(); else $('mzIn').blur();
  mzFwdSync();
  if (mzFocusOn()) mzWake();
}
/* a la derecha, «Siguiente»; desde el segundo paso, con «Regresar» (al anterior) a su lado; en el último, «Regresar» y «Listo» */
function mzFwdSync() {
  const i = MZ_STEPS.indexOf(mz.p), last = i === MZ_STEPS.length - 1, on = $('mzOn'), bk = $('mzBack');
  on.hidden = last; $('mzOk').hidden = !last; bk.hidden = i < 1;
  if (!last) { const t = 'Siguiente paso: ' + MZ_NAME[MZ_STEPS[i + 1]][1]; on.setAttribute('aria-label', t); on.title = t; }
  if (i > 0) { const t = 'Regresar a «' + MZ_NAME[MZ_STEPS[i - 1]][0] + '»'; bk.setAttribute('aria-label', t); bk.title = t; }
  mzOkSync(); mzCtlFit();
}
function mzOkSync() {                                   /* «Listo» cierra; en «Repasar los de hoy», abre el que sigue */
  const nx = mz.queue && mz.queue[0], b = $('mzOk'), t = nx ? 'Listo; sigue ' + mzLabel(nx) : 'Listo';
  b.setAttribute('aria-label', t); b.title = t;
}
function mzCtlFit() {                                   /* si algún nombre no cabe en su botón, solo los iconos */
  const r = $('mzCtl'); if (!$('mzDlg').open || !r.getClientRects().length) return;
  r.classList.remove('mz-ic');
  r.classList.toggle('mz-ic', [...r.querySelectorAll('.mz-t > span')].some((e) => e.getClientRects().length && e.scrollWidth > e.clientWidth + 0.5));
}
function mzLevel(lv) {                                  /* ocultar una, dos, tres o las cuatro cuartas partes */
  mz.lv = Math.min(4, Math.max(1, lv));
  const n = mz.ws.length, h = Math.ceil(n * mz.lv / 4), hide = new Set(mz.perm.slice(0, h));
  mz.ws.forEach((w, i) => { w.e.classList.toggle('h', hide.has(i)); w.e.classList.remove('v'); });
  $('mzLv').textContent = 'Ocultas: ' + fmt(h) + ' de ' + fmt(n);
  $('mzLess').disabled = mz.lv <= 1; $('mzMore').disabled = mz.lv >= 4;
}
function mzRound() {                                    /* De memoria: otra vez desde la primera palabra */
  Object.assign(mz, { pos: 0, err: 0, hint: 0, done: false, val: '' });
  const inp = $('mzIn'); inp.value = ''; inp.disabled = false;
  $('mzType').hidden = false; $('mzRes').hidden = true;
  for (const w of mz.ws) w.e.classList.remove('v', 'ok', 'mal', 'pista', 'cur');
  if (mz.ws[0]) mz.ws[0].e.classList.add('cur');
  mzProg();
  try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  if (mzFocusOn()) mzWake();
}
function mzProg() {
  const n = mz.ws.length;
  $('mzProg').textContent = 'Palabra ' + fmt(Math.min(mz.pos + 1, n)) + ' de ' + fmt(n)
    + (mz.err ? ' · ' + plural(mz.err, 'error', 'errores') : '') + (mz.hint ? ' · ' + plural(mz.hint, 'pista', 'pistas') : '');
}
function mzSee(e) {                                     /* que se vea la palabra que sigue (arriba de lo fijo de abajo) */
  const r = e.getBoundingClientRect(), d = $('mzDlg').getBoundingClientRect(), f = $('mzMem').getBoundingClientRect();
  if (r.bottom > Math.min(d.bottom, f.top) - 6 || r.top < d.top + 70) { try { e.scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } }
}
function mzReveal(kind) {
  const w = mz.ws[mz.pos]; if (!w) return;
  w.e.classList.remove('cur'); w.e.classList.add('v', kind);
  mz.pos++;
  const nx = mz.ws[mz.pos];
  if (nx) { nx.e.classList.add('cur'); mzSee(nx.e); mzProg(); } else mzFinish();
}
function mzKey(ch) {
  if (mz.p !== 'memoria' || mz.done) return;
  const c = mzFold(ch); if (!/^[a-z0-9]$/.test(c)) return;   /* espacios y signos no cuentan */
  const w = mz.ws[mz.pos]; if (!w) return;
  if (c === w.c) mzReveal('ok'); else { mz.err++; mzReveal('mal'); }
}
const mzBad = () => [mz.err ? plural(mz.err, 'error', 'errores') : '', mz.hint ? plural(mz.hint, 'pista', 'pistas') : ''].filter(Boolean).join(' y ');
/* el repaso siguiente, según cómo le fue (ok); devuelve el aviso */
function mzApply(it, ok) {
  const t = mzToday();
  if (it.r === t) return 'Ya lo repasaste hoy. Próximo repaso: ' + mzWhen(it.d) + '.';
  if (ok) {
    it.b = Math.min(MZ_IV.length - 1, it.b + 1); it.d = t + MZ_IV[it.b]; it.r = t; it.n++; mzStore();
    return (it.b >= MZ_SABE ? '¡Ya lo sabes de memoria! ' : '') + 'Próximo repaso: ' + mzWhen(it.d) + '.';
  }
  if (it.f !== t) { it.b = Math.max(0, it.b - 2); it.f = t; }
  it.d = t; mzStore();
  return 'Practícalo otra vez: sigue en tus repasos de hoy.';
}
function mzFinish() {                                   /* terminó: el resultado y el repaso siguiente */
  mz.done = true;
  const it = mzFind(mz.it.v, mz.it.x, mz.it.k) || mz.it, n = mz.ws.length, bad = mz.err + mz.hint, ok = bad <= Math.floor(n / 20), mine = mzLoad().includes(it);
  mz.it = it; mz.last = ok;
  const of = ' en ' + plural(n, 'palabra', 'palabras') + '.';
  $('mzRt').textContent = !bad ? '¡Perfecto! Lo dijiste completo.' : ok ? '¡Muy bien! ' + mzBad() + of : 'Sigue practicando: ' + mzBad() + of;
  $('mzRn').textContent = mine ? mzApply(it, ok) : 'No está en tus versículos de memoria: agrégalo para repasarlo en los días que siguen.';
  $('mzAddR').hidden = mine;
  mzOkSync();
  $('mzIn').blur(); $('mzType').hidden = true; $('mzRes').hidden = false;
  mzMeta();
  if (mzFocusOn()) mzWake();                            /* el resultado: a la vista (no se esconde) */
  requestAnimationFrame(() => { try { $('mzRes').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } });
}
/* arriba: la versión y el repaso; si no está en la lista (se llegó con ‹ ›), «Agregar» */
function mzToast(msg) {                                 /* sin distracciones no se ve lo de arriba: el aviso, unos segundos */
  let t = $('mzToast');
  if (!t) { t = el('div', 'mz-toast'); t.id = 'mzToast'; t.setAttribute('role', 'status'); $('mzDlg').append(t); }
  t.textContent = msg; t.hidden = false; clearTimeout(mz.toastT);
  mz.toastT = setTimeout(() => { t.hidden = true; }, 4200);
}
function mzMeta(msg) {
  const it = mz.it, m = $('mzMeta'); if (!it) return;
  if (msg) { m.textContent = msg; if (mzFocusOn()) mzToast(msg); return; }
  if (mzLoad().includes(it)) { m.textContent = mzVer(it) + ' · ' + mzStatus(it); return; }
  const b = el('button', 'linkbtn', 'Agregar'); b.type = 'button'; b.addEventListener('click', mzAddCur);
  m.textContent = mzVer(it) + ' · No está en tus versículos de memoria. '; m.append(b);
}
function mzAddCur() {                                   /* agregar el que se está practicando (y, si ya lo dijo de memoria, contarlo) */
  const it = mz.it; if (!it || mzLoad().includes(it)) return;
  const [got] = mzAdd(it.v, it.x, it.k);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mz.it = got;
  if (mz.done && mz.p === 'memoria' && mz.last != null) { $('mzRn').textContent = mzApply(got, mz.last); $('mzAddR').hidden = true; }
  mzMeta('Se agregó a «Mis versículos de memoria».');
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
function mzNavSync() { $('mzPrev').disabled = !mzSide(-1); $('mzNext').disabled = !mzSide(1); }
function mzGoSide(d) {                                  /* abre el de al lado en el mismo paso; si no está en la lista, no se agrega solo */
  const r = mzSide(d); if (!r) return;
  const k = mz.it.k, x = r.e - r.s, it = mzFind(r.s, x, k) || { v: r.s, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 };
  mzOpen(it, { step: mz.p });
}
/* ---- lo que se memoriza ----
   Cuántos versículos: − y + quitan o agregan uno al final (en el mismo libro, hasta MZ_MAXV). Si el pasaje está en la lista
   y nunca se ha practicado ni tiene texto propio, cambia ahí mismo; si no, se abre el otro pasaje (con «Agregar»), sin
   tocar el que ya llevaba su avance. «Memorizar también la cita» la pone al final del texto (vale para todos).
   «Editar el texto del pasaje»: el suyo (por ejemplo, de otra versión), que se guarda con el versículo; «Volver al texto
   de…» lo quita. */
function mzOptsSync() {
  const it = mz.it; if (!it) return;
  const rows = mzHas(it) ? mzRows(it.k, it.v, it.x) : [], nx = mzSide(1);
  $('mzVn').textContent = plural(it.x + 1, 'versículo', 'versículos');
  $('mzFewer').disabled = rows.length < 2;
  $('mzMoreV').disabled = !nx || nx.e - it.v >= MZ_MAXV || chapBook[verseChap[nx.e]] !== chapBook[verseChap[it.v]];
  $('mzCite').checked = mz.cite;
  const o = $('mzOrig'); o.hidden = !it.c; o.textContent = 'Volver al texto de la ' + VERS[it.k].short;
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
  mzOpen({ v, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 }, o);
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
function mzEdClose() { $('mzDlg').classList.remove('mz-editing'); $('mzEd').hidden = true; }
function mzKeep(it) {                                   /* que esté en la lista (para guardarle su texto); null si ya no caben */
  if (mzLoad().includes(it)) return it;
  const [got] = mzAdd(it.v, it.x, it.k); if (!got) return null;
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
  mzMeta(!own ? 'Se usa otra vez el texto de la ' + VERS[it.k].short + '.' : was ? 'Se guardó tu texto.' : 'Se guardó tu texto y se agregó a «Mis versículos de memoria».');
}
function mzOrigBack() {
  const it = mz.it; if (!it || !it.c) return;
  delete it.c; delete it.cv; mzStore(); mzRebuild();
  mzMeta('Se usa otra vez el texto de la ' + VERS[it.k].short + '.');
}
/* ---- la letra del pasaje: lo más grande que quepa ----
   Se busca el tamaño más grande con el que el pasaje, con lo de arriba (la cita, los pasos y el consejo; en pantalla
   completa, solo los pasos y el consejo) y lo de abajo (los controles y lo de cada paso), cabe en la pantalla sin
   desplazarse. Se aparta lo más alto de abajo en los cuatro pasos, y el lugar del consejo más largo, para que la letra y
   el texto no cambien de un paso a otro (las opciones de «Leer» van arriba de los controles: si no caben, se ven al
   bajar). Nunca baja de la letra que se lee en la página (la de «Aa»): si un pasaje largo no cabe ni así, se queda en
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
  const floor = (innerWidth <= 480 ? 17 : 18) * fsv, cap = floor * (focus ? 3.6 : 2.6);   /* la letra de la página (Lectura), y el tope */
  const H = full ? box.clientHeight : mzScreenH() - (focus ? 0 : 22);   /* la ventana: hasta 20 px menos que la pantalla, y su borde */
  const ids = ['mzOcultar', 'mzMem'], keep = [...ids, 'mzFoot', 'mzOpts', 'mzType', 'mzRes'].map((id) => [$(id), $(id).hidden]), top = sc.scrollTop;
  try {
    d.classList.add('mz-meas');                        /* sin estirarse (en pantalla completa, los botones van abajo) */
    tx.style.overflowWrap = 'normal';                  /* para notar una palabra que no quepa a lo ancho */
    $('mzFoot').hidden = false; $('mzOpts').hidden = true; $('mzType').hidden = false; $('mzRes').hidden = true;
    const tip = $('mzTip'), t0 = tip.textContent;      /* el consejo: el lugar del más largo de los cuatro (el texto no se mueve) */
    tip.style.minHeight = '';
    let th = 0;
    for (const k of MZ_STEPS) { tip.textContent = MZ_TIPS[k]; th = Math.max(th, tip.offsetHeight); }
    tip.textContent = t0; tip.style.minHeight = th + 'px';
    const org = sc.getBoundingClientRect().top + sc.clientTop - sc.scrollTop;
    const above = tx.getBoundingClientRect().top - org;
    let below = 0;
    for (const id of ids) {                             /* lo más alto de abajo, en cualquiera de los pasos */
      for (const k of ids) $(k).hidden = k !== id;
      below = Math.max(below, $('mzBody').getBoundingClientRect().bottom - tx.getBoundingClientRect().bottom);
    }
    const room = H - above - below;
    const fits = (f) => { tx.style.fontSize = f + 'px'; return tx.offsetHeight <= room && tx.scrollWidth <= tx.clientWidth + 1; };
    let f = floor;
    if (fits(cap)) f = cap;
    else if (fits(floor)) { let lo = floor, hi = cap; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; } f = lo; }
    tx.style.fontSize = Math.floor(f * 4) / 4 + 'px';
  } finally {
    for (const [e, h] of keep) e.hidden = h;
    tx.style.overflowWrap = ''; d.classList.remove('mz-meas');
    sc.scrollTop = top;                                 /* al medir se oculta lo de «Leer»: que la ventana no suba */
  }
}
/* ---- pantalla completa, sin distracciones ----
   «Iniciar» (al centro, abajo) deja solo los pasos, el consejo, el texto y sus botones, en toda la ventana, con la letra aún
   más grande. No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin
   tocarlos se desvanecen los pasos, el consejo y los botones (el texto se queda); tocar cualquier parte de la pantalla (y
   las rayitas de arriba y de abajo, o Tab) los trae otra vez, y tocarla con los controles a la vista los esconde. Menos lo
   que se toca para responder: una palabra que se puede ver (en «Ocultar», las ocultas; en «Iniciales», todas) y, en «De
   memoria», el texto, que trae el teclado (ya escribiendo, también muestra u oculta). A la vista, los controles hacen lo
   suyo. Con el resultado de «De memoria» a la vista, o el menú de la velocidad abierto, no se esconden solos. Se sale con
   el mismo botón («Salir»), con «atrás» o Esc; al cerrar la ventana, también. Al pasar al siguiente de «Repasar los de
   hoy», sigue así. */
const MZ_CALM_MS = 3000;
function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); }
function mzTapKind(t) {                                 /* un toque sin distracciones: 'ctl' (un control), 'act' (responder) o 'tog' */
  if (!t || !t.closest) return 'ctl';
  if (t.closest('button, input, textarea, select, label, a, .menu-pop, #mzEd, #mzSeg, #mzTip, #mzFoot')) return 'ctl';   /* (escondidos no reciben toques) */
  if (t.closest('#mzTx')) {
    if (mz.p === 'memoria') return !mz.done && document.activeElement !== $('mzIn') ? 'act' : 'tog';   /* el texto trae el teclado */
    const w = t.closest('.mz-w');
    if (w && (mz.p === 'letras' || (mz.p === 'ocultar' && w.classList.contains('h')))) return 'act';   /* ver la palabra */
  }
  return 'tog';
}
function mzWake() {                                     /* los controles a la vista, y contar otra vez */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || mz.p === 'memoria') return;       /* en «De memoria» no se esconden solos: ahí se escribe (con el teclado abierto) */
  mz.calmT = setTimeout(() => { if (mzFocusOn() && mz.p !== 'memoria' && $('mzRates').hidden) mzCalm(true); }, MZ_CALM_MS);
}
const MZ_I = {                                          /* los iconos de los botones de abajo */
  spk: '<path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/>',
  stop: '<rect class="f" x="6.5" y="6.5" width="11" height="11" rx="2"/>',
  fsIn: '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
  fsOut: '<path d="M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5"/>',
  ok: '<path d="M5 12.5l4.5 4.5L19 7.5"/>'
};
const mzFocusOn = () => $('mzDlg').classList.contains('mz-focus');
function mzFocus(on) {
  const d = $('mzDlg'), b = $('mzFull');
  if (on === mzFocusOn()) return;
  d.classList.toggle('mz-focus', on);
  if (!on && $('mzToast')) $('mzToast').hidden = true;  /* el aviso ya se ve arriba, en su lugar */
  const t = on ? 'Salir de la pantalla completa' : 'Iniciar: pantalla completa, sin distracciones';
  b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', t); b.title = t;
  b.querySelector('svg').innerHTML = on ? MZ_I.fsOut : MZ_I.fsIn; b.querySelector('span').textContent = on ? 'Salir' : 'Iniciar';
  mzCtlFit();
  if (on) mzWake(); else { clearTimeout(mz.calmT); mzCalm(false); }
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
  b.firstChild.textContent = r; b.setAttribute('aria-label', 'Velocidad de la voz: ' + r + ', ' + ttsSpeedName(TTS.rate)); b.title = 'Velocidad de la voz: ' + r;
}
function mzRateMenu(open) {                             /* al tocarla: las cinco, en un menú hacia arriba */
  const m = $('mzRates'), b = $('mzRate');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) { if (mzFocusOn()) mzWake(); return; }
  clearTimeout(mz.calmT);                               /* sin distracciones: con el menú abierto no se esconde */
  m.textContent = '';
  for (const [r, name] of TTS_SPEEDS) {
    const it = el('button'); it.type = 'button'; it.dataset.rate = String(r);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(r === TTS.rate));
    const chk = el('span', 'mn-chk', '✓'), nm = el('span', 'sz-name', r + '×');
    chk.setAttribute('aria-hidden', 'true'); nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]');
  if (f && document.activeElement !== $('mzIn')) f.focus({ preventScroll: true });   /* escribiendo de memoria, el teclado sigue */
}
function mzHush() { mz.gen++; if (mz.talk) { mz.talk = false; try { speechSynthesis.cancel(); } catch (_) { /* nada */ } } mzListenUi(); }
function mzSpeak() {
  if (!TTS_OK || !mz.it) return;
  if (mz.talk) { mzHush(); return; }
  if (TTS.state !== 'off') ttsStop();
  if (!TTS.voice) ttsPickVoice();
  mzSay([...ttsChunks(mz.plain), ttsRef(mz.it.v, mz.it.x) + '.'], 0);   /* el texto y, al final, la cita */
}
function mzSay(parts, from) {                           /* decir parts desde from, con la velocidad de ahora */
  const g = ++mz.gen;
  let i = from;
  mz.parts = parts;
  const say = () => {
    if (g !== mz.gen) return;
    if (i >= parts.length) { mz.talk = false; mzListenUi(); return; }
    mz.at = i;
    const u = new SpeechSynthesisUtterance(parts[i++]);
    if (TTS.voice) { u.voice = TTS.voice; u.lang = TTS.voice.lang; } else u.lang = 'es-MX';
    u.rate = Math.round(TTS.rate * TTS_BASE * 100) / 100;
    u.onend = say;
    u.onerror = () => { if (g === mz.gen) { mz.talk = false; mzListenUi(); } };
    try { speechSynthesis.speak(u); } catch (_) { mz.talk = false; mzListenUi(); }
  };
  mz.talk = true; mzListenUi();
  try { speechSynthesis.cancel(); } catch (_) { /* nada */ }
  setTimeout(say, 60);                                  /* tras cortar otra frase, Chrome necesita un momento */
}
/* abrir un versículo para practicar. o.queue: los que siguen en el repaso; o.msg: un aviso arriba */
function mzOpen(it, o = {}) {                            /* o.keep: lo tocado (− o +), que se queda en su lugar */
  const kp = o.keep || null;
  mzHush(); mzRateMenu(false);
  mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = []; mz.last = null; mz.done = false;
  if (acct) linkShort('m', mzHash(it).slice(11), 0);   /* su enlace corto, listo para compartir */
  const d = $('mzDlg'), fresh = !d.open;
  $('mzTitle').textContent = mzLabel(it);
  $('mzTx').className = 'mz-tx'; $('mzTx').textContent = 'Cargando…';
  $('mzFoot').hidden = true;
  $('mzTip').textContent = '';
  mzMeta(o.msg);
  $('mzPrev').disabled = $('mzNext').disabled = true;
  mzEdClose(); $('mzOpts').hidden = true; mz.cite = mzCiteGet();
  stDlgShow(d); if (!kp) { d.scrollTop = 0; $('mzBox').scrollTop = 0; }
  if (fresh) { mzFocus(true); if (o.msg) mzToast(o.msg); }   /* al empezar a memorizar: sin distracciones (el aviso, arriba) */
  const go = () => {
    if (!d.open || mz.it !== it) return;
    mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || 'leer'); mzFit(); mzKeepTo(kp);   /* al abrir un pasaje, siempre el primer paso */
    if (document.fonts && document.fonts.status !== 'loaded') document.fonts.ready.then(() => { if (mz.it === it) { mzFit(); mzCtlFit(); } });
  };
  const need = [];
  if (!mzHas(it)) need.push(loadBooks(it.k, booksOf(it.v, it.v + it.x), true));   /* solo sus libros: lo demás, después */
  if (!WJ[it.k]) need.push(wjLoad().catch(() => null));
  if (need.length) waitFirst(Promise.all(need)).then(go, () => { if (d.open && mz.it === it) $('mzTx').textContent = 'No se pudo cargar el texto. Revisa la conexión.'; });
  else go();
}
/* ---- compartir: el texto (el suyo, si lo cambió por el de otra versión) y un enlace #memorizar=… que, al abrirlo, lo
   agrega a «Mis versículos de memoria» del otro teléfono y lo abre para practicarlo ---- */
const mzHash = (it) => '#memorizar=' + stB64(JSON.stringify({ v: 1, p: [it.v, it.x, it.k], ...(it.c ? { c: it.c, cv: it.cv || '' } : {}) }));
function mzFullText(it) {                               /* todo lo que se memoriza (sin la cita) */
  if (it.c) return it.c;
  if (!mzHas(it)) return '';
  if (!rd.poem) rdInit();
  return mzRows(it.k, it.v, it.x).map((r) => { const [t, off] = mzRowText(it.k, r); return t.slice(off); }).join(' ').replace(/\s+/g, ' ').trim();
}
function mzNote(msg) {                                  /* el aviso, en la ventana que está abierta */
  if ($('mzDlg').open) mzMeta(msg);
  else if ($('mzList').open) { const m = $('mzMsg'); m.classList.remove('err'); m.textContent = msg; }
  else toast(msg);
}
async function mzShare(it) {
  if (!it) return;
  const ref = mzLabel(it), tx = mzFullText(it), out = [ref + ' (' + mzVer(it) + ')'], h = mzHash(it);
  const id = await linkShort('m', h.slice(11), 1500);  /* con la sesión iniciada, el enlace corto (casi siempre ya hecho al abrirlo) */
  if (tx) out.push(tx);
  out.push('', 'Apréndelo de memoria en Conexiones de la Biblia:', SITE + (id ? '#m=' + id : h));
  const text = out.join('\n'), data = { title: ref + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  mzNote(ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function mzUnhash() { if (/^#(memorizar|m)=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function mzFromHash(raw) {                              /* raw: lo que va después de «#memorizar=» (de un enlace corto) */
  let o = null;
  try { o = JSON.parse(stUnB64(decodeURIComponent(raw != null ? raw : location.hash.slice(11)))); } catch (_) { o = null; }
  const p = o && Array.isArray(o.p) ? o.p : null, n = p ? mzClean({ v: p[0], x: p[1], k: p[2], c: o.c, cv: o.cv }) : null;
  mzUnhash();
  if (!n) { toast('No se pudo abrir el pasaje: el enlace está incompleto.'); return; }
  let it = mzFind(n.v, n.x, n.k), msg = 'Ya estaba en «Mis versículos de memoria».';
  if (!it) {
    const L = mzLoad();
    if (L.length >= MZ_MAXN) { toast('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
    it = { v: n.v, x: n.x, k: n.k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(n.c ? { c: n.c, cv: n.cv } : {}) };
    L.push(it); mzStore(); tabSync();
    msg = 'Te compartieron este pasaje y se agregó a «Mis versículos de memoria».';
  }
  mzOpen(it, { msg });
}
/* desde la hoja o el menú ⋮: lo agrega (si no está) y lo abre */
function mzFrom(v, x) {
  const k = mainVer(), [it, isNew] = mzAdd(v, x, k);
  if (!it) { toast('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mzOpen(it, { msg: isNew ? 'Se agregó a «Mis versículos de memoria».' : '' });
}
/* ---- la lista ---- */
/* ---------- abajo: las secciones (Biblia, Notas y marcadores, Mis estudios y Memorizar) ----------
   Notas y marcadores, Mis estudios y Memorizar abren su ventana (en el teléfono, a toda la pantalla, con la misma barra
   abajo); Biblia la cierra. En Memorizar, cuántos hay para repasar hoy. */
const TABS = { mk: ['mkList', 'mkX', () => mkListOpen()], st: ['stList', 'stLX', () => stListOpen()], mz: ['mzList', 'mzLX', () => mzListOpen()] };
function tabSync() {
  if (!ready) return;
  const due = mzLoad().filter((it) => mzDue(it)).length;
  for (const n of document.querySelectorAll('.tab-n')) { n.textContent = due > 99 ? '99+' : String(due); n.hidden = !due; }
  for (const b of document.querySelectorAll('.tab[data-tab="mz"]')) b.setAttribute('aria-label', 'Memorizar' + (due ? ': ' + plural(due, 'para repasar hoy', 'para repasar hoy') : ''));
}
function tabGo(k) {
  const was = Object.values(TABS).some(([id]) => $(id).open);
  for (const [kk, [id, x]] of Object.entries(TABS)) if (kk !== k && $(id).open) $(x).click();   /* cierra la otra (como su ×) */
  if (TABS[k] && !$(TABS[k][0]).open) TABS[k][2]();
  if (k === 'biblia' && !was && !document.querySelector('dialog[open]'))      /* ya en la Biblia: al principio */
    window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
function tabCur() {                                   /* la de abajo marca la ventana abierta (o «Biblia») */
  const k = Object.keys(TABS).find((kk) => $(TABS[kk][0]).open) || 'biblia';
  for (const b of $('tabbar').querySelectorAll('.tab')) { if (b.dataset.tab === k) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
}
function wireTabs() {
  const bar = $('tabbar'), root = document.documentElement;
  const tabH = () => root.style.setProperty('--tabh', bar.getBoundingClientRect().height + 'px');   /* con «Notas y marcadores» en dos líneas */
  if (window.ResizeObserver) new ResizeObserver(tabH).observe(bar);
  tabH();
  const mo = new MutationObserver(tabCur);
  for (const [id] of Object.values(TABS)) mo.observe($(id), { attributes: true, attributeFilter: ['open'] });
  for (const [k, [id]] of Object.entries(TABS)) {            /* la misma barra, dentro de cada ventana */
    const c = bar.cloneNode(true); c.removeAttribute('id'); c.classList.add('in-dlg');
    for (const b of c.querySelectorAll('.tab')) { if (b.dataset.tab === k) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
    $(id).append(c);
  }
  document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.tab[data-tab]'); if (b) tabGo(b.dataset.tab); });
}
function mzListOpen() {
  const d = $('mzList'), m = $('mzMsg');
  m.textContent = ''; m.classList.remove('err'); mz.undo = null;
  mzListRender(); stDlgShow(d); d.scrollTop = 0;
  const miss = mzLoad().filter((it) => !mzHas(it));
  if (miss.length) Promise.all(miss.map((it) => loadBooks(it.k, booksOf(it.v, it.v + it.x), true).catch(() => null))).then(() => { if (d.open) mzListRender(); });   /* el texto de cada uno: sus libros */
}
function mzListRender() {
  const L = mzLoad(), t = mzToday(), ul = $('mzUl'), due = L.filter((it) => mzDue(it, t)).length, go = $('mzGo');
  go.hidden = !due; go.querySelector('span').textContent = 'Repasar los de hoy (' + fmt(due) + ')';
  ul.textContent = '';
  if (!L.length) { ul.append(el('li', 'stl-empty', 'Todavía no tienes versículos de memoria. Escribe uno aquí arriba, o toca un versículo y elige «Memorizar».')); return; }
  for (const it of [...L].sort((a, b) => a.d - b.d || a.v - b.v || a.x - b.x)) {
    const li = el('li'), b = el('button', 'stl-it mzl-it'), x = el('button', 'mzl-x'), lab = mzLabel(it);
    b.type = 'button'; x.type = 'button';
    b.append(el('span', 'stl-t', lab));
    const pv = mzPreview(it); if (pv) b.append(el('span', 'mzl-tx', pv));
    const m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mzVer(it) + ' · ' + mzStatus(it, t));
    b.append(m);
    b.addEventListener('click', () => mzOpen(it));
    x.innerHTML = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
    x.setAttribute('aria-label', 'Quitar ' + lab); x.title = 'Quitar de la lista';
    x.addEventListener('click', () => mzAsk(li, it));
    const sh = el('button', 'mzl-x mzl-sh'); sh.type = 'button'; sh.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>';
    sh.setAttribute('aria-label', 'Compartir ' + lab); sh.title = 'Compartir';
    sh.addEventListener('click', () => mzShare(it));
    li.append(b, sh, x); ul.append(li);
  }
}
function mzAsk(li, it) {                                /* antes de quitarlo, que lo confirme */
  for (const o of $('mzUl').querySelectorAll('li.mzl-ask')) if (o !== li) mzAskOff(o);
  if (li.classList.contains('mzl-ask')) return;
  li.classList.add('mzl-ask');
  const q = el('div', 'mzl-q'), no = el('button', 'btn', 'Cancelar'), yes = el('button', 'btn mzl-yes', 'Quitar');
  no.type = 'button'; yes.type = 'button';
  const bx = el('span', 'mzl-qb'); bx.append(no, yes);                 /* los dos juntos (si no caben, abajo a la derecha) */
  q.append(el('span', 'mzl-qt', '¿Quitar ' + mzLabel(it) + ' de tu lista?'), bx);
  li.append(q);
  no.addEventListener('click', () => { mzAskOff(li); const x = li.querySelector('.mzl-x:not(.mzl-sh)'); if (x) x.focus(); });
  yes.addEventListener('click', () => mzRemove(it));
  try { yes.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function mzAskOff(li) { li.classList.remove('mzl-ask'); const q = li.querySelector('.mzl-q'); if (q) q.remove(); }
function mzRemove(it) {                                 /* quitarlo, con «Deshacer» */
  const L = mzLoad(), i = L.indexOf(it); if (i < 0) return;
  L.splice(i, 1); mzStore(); mz.undo = { it, i };
  const m = $('mzMsg'), u = el('button', 'linkbtn', 'Deshacer');
  m.classList.remove('err'); m.textContent = 'Se quitó ' + mzLabel(it) + '. '; u.type = 'button'; m.append(u);
  u.addEventListener('click', () => {
    const z = mz.undo; if (!z) return; mz.undo = null;
    if (!mzFind(z.it.v, z.it.x, z.it.k)) { const M = mzLoad(); M.splice(Math.min(z.i, M.length), 0, z.it); mzStore(); }
    m.textContent = 'Se volvió a poner ' + mzLabel(z.it) + '.';
    mzListRender();
  });
  mzListRender();
  try { u.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function wireMz() {
  const d = $('mzDlg'), li = $('mzList'), inp = $('mzIn');
  $('lsMzList').addEventListener('click', mzListOpen);
  $('lsMz').addEventListener('click', () => { const b = pas.blocks[0]; if (b && pas.blocks.length === 1 && pas.search == null && !pas.word) mzFrom(b.v0, b.v1 - b.v0); });
  $('rdsMz').addEventListener('click', () => {
    if (!rdsCur) return;
    const v = rdsCur.v, x = Math.max(0, (rdsCur.e || v) - v);
    if (x >= MZ_MAXV) { $('rdsSt').textContent = 'Para memorizar, elige hasta ' + MZ_MAXV + ' versículos.'; return; }
    rdsCloseAll(); mzFrom(v, x);
  });
  $('mzLX').addEventListener('click', () => stDlgHide(li));
  $('mzX').addEventListener('click', () => { mzFocus(false); stDlgHide(d); });
  $('mzShare').addEventListener('click', () => mzShare(mz.it));
  for (const g of [d, li]) g.addEventListener('click', (e) => { if (e.target === g) stDlgHide(g); });   /* clic en el fondo */
  d.addEventListener('close', () => { mzRateMenu(false); mzFocus(false); mzHush(); $('mzIn').blur(); mz.queue = []; if (li.open) mzListRender(); tabSync(); });
  $('mzFull').addEventListener('click', () => {
    mzFocus(!mzFocusOn());
    if (mz.p === 'memoria' && !mz.done) try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }   /* de memoria: seguir escribiendo */
  });
  for (const id of ['mzWake', 'mzWakeT']) $(id).addEventListener('click', () => mzWake());   /* las rayitas de abajo y de arriba */
  d.addEventListener('pointerdown', (e) => {            /* tocar un control: siguen a la vista otros 3 segundos */
    if (mzFocusOn() && !d.classList.contains('mz-calm') && e.target.closest && e.target.closest('#mzSeg, #mzTip, #mzFoot')) mzWake();
  });
  d.addEventListener('mousedown', (e) => {              /* escribiendo de memoria, tocar para mostrar u ocultar no cierra el teclado */
    if (mzFocusOn() && document.activeElement === inp && mzTapKind(e.target) === 'tog') e.preventDefault();
  });
  d.addEventListener('click', (e) => { mz.tap = mzFocusOn() ? mzTapKind(e.target) : ''; }, true);   /* antes de que responda la palabra o el texto */
  d.addEventListener('click', () => {                   /* tocar cualquier parte: muestra u oculta los controles */
    const k = mz.tap; mz.tap = '';
    if (k !== 'tog' || !mzFocusOn()) return;
    if (d.classList.contains('mz-calm')) mzWake(); else { clearTimeout(mz.calmT); mzCalm(true); }
  });
  d.addEventListener('keydown', (e) => { if (e.key === 'Tab' && mzFocusOn()) mzWake(); });
  const rm = $('mzRates'), rb = $('mzRate');
  rb.addEventListener('click', () => mzRateMenu(rm.hidden));
  rm.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-rate]'); if (!b) return;
    TTS.rate = +b.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    mzRateMenu(false); if (document.activeElement !== inp) rb.focus({ preventScroll: true });
    ttsUi(); mzRateUi();
    if (mz.talk && mz.parts) mzSay(mz.parts, Math.max(0, mz.at || 0));   /* la frase de ahora, ya con la nueva velocidad */
  });
  ttsMenuKeys(rm, () => mzRateMenu(false), rb);
  MENUS.push(['mzRates', () => mzRateMenu(false)]);   /* tocar fuera lo cierra (y ese toque no hace nada más) */
  document.addEventListener('click', (e) => { if (!rm.hidden && !(e.target.closest && e.target.closest('.mz-rbox'))) mzRateMenu(false); });
  $('mzCtl').addEventListener('mousedown', (e) => {     /* escribiendo de memoria: la bocina, la velocidad o «Iniciar» no cierran el teclado */
    if (document.activeElement === inp && e.target.closest && e.target.closest('#mzListen, #mzRate, #mzRates, #mzFull')) e.preventDefault();
  });
  $('mzCtl').classList.toggle('mz-novoz', !TTS_OK);
  window.addEventListener('resize', () => {             /* otro ancho (girar el teléfono) o más alto: otra vez; el teclado, no */
    if (!d.open) return;
    const w = mzVW, h = mzVH; mzScreenH();
    if (mzVW !== w || mzVH !== h) requestAnimationFrame(mzFit);
    requestAnimationFrame(mzCtlFit);                     /* otro ancho: ¿caben los nombres de los botones? */
  });
  $('mzSeg').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('button[data-p]'); if (b && mz.ws.length) mzStep(b.dataset.p); });
  $('mzOn').addEventListener('click', () => { const i = MZ_STEPS.indexOf(mz.p); if (mz.ws.length && i >= 0 && i < MZ_STEPS.length - 1) mzStep(MZ_STEPS[i + 1]); });
  $('mzBack').addEventListener('click', () => { const i = MZ_STEPS.indexOf(mz.p); if (mz.ws.length && i > 0) mzStep(MZ_STEPS[i - 1]); });
  $('mzListen').addEventListener('click', mzSpeak);
  $('mzLess').addEventListener('click', () => mzLevel(mz.lv - 1));
  $('mzMore').addEventListener('click', () => mzLevel(mz.lv + 1));
  $('mzTx').addEventListener('click', (e) => {
    if (mz.p === 'memoria') { if (!mz.done) inp.focus(); return; }   /* tocar el texto: el teclado */
    const w = e.target.closest && e.target.closest('.mz-w'); if (!w) return;
    if (mz.p === 'letras' || (mz.p === 'ocultar' && w.classList.contains('h'))) w.classList.toggle('v');   /* ver la palabra (y ocultarla otra vez) */
  });
  /* De memoria: cada letra escrita es la primera de la palabra que sigue. Con los teclados que van armando la palabra
     (Gboard), el cuadro crece letra por letra: se toman solo las letras nuevas al final; si el teclado cambia lo escrito
     (una sugerencia, una corrección) o se borra, no cuenta. Se vacía cuando el teclado termina la palabra */
  inp.addEventListener('input', (e) => {
    const val = inp.value, prev = mz.val;
    mz.val = val;
    if (val.length > prev.length && mzFold(val).startsWith(mzFold(prev))) for (const ch of val.slice(prev.length)) mzKey(ch);
    if (!e.isComposing) { inp.value = ''; mz.val = ''; }   /* sin teclado que arme palabras: vacío otra vez */
  });
  inp.addEventListener('compositionend', () => setTimeout(() => { inp.value = ''; mz.val = ''; }, 0));
  inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') e.preventDefault(); });
  $('mzHint').addEventListener('mousedown', (e) => e.preventDefault());   /* el cuadro no pierde el foco (ni el teclado se cierra) */
  $('mzHint').addEventListener('click', () => { if (mz.p !== 'memoria' || mz.done) return; mz.hint++; mzReveal('pista'); if (!mz.done) inp.focus(); });
  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });
  $('mzAddR').addEventListener('click', mzAddCur);
  $('mzPrev').addEventListener('click', () => mzGoSide(-1));
  $('mzNext').addEventListener('click', () => mzGoSide(1));
  $('mzFewer').addEventListener('click', () => mzExtent(-1, $('mzFewer')));
  $('mzMoreV').addEventListener('click', () => mzExtent(1, $('mzMoreV')));
  $('mzCite').addEventListener('change', () => {
    mz.cite = $('mzCite').checked;
    try { localStorage.setItem(MZ_CITE, mz.cite ? '1' : '0'); } catch (_) { /* sin memoria */ }
    if (mz.it) { const k = mzKeepFrom($('mzCite').closest('label')); mzRebuild(); mzKeepTo(k); }
  });
  $('mzEdit').addEventListener('click', mzEdOpen);
  $('mzOrig').addEventListener('click', mzOrigBack);
  $('mzEdNo').addEventListener('click', () => { mzEdClose(); try { $('mzEdit').focus({ preventScroll: true }); } catch (_) { /* sin foco */ } });
  $('mzEdOk').addEventListener('click', mzEdSave);
  d.addEventListener('cancel', (e) => {                /* Esc o «atrás»: primero cierra el menú o el texto, o sale de la pantalla completa */
    if (!$('mzRates').hidden) { e.preventDefault(); mzRateMenu(false); }
    else if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }
    else if (mzFocusOn()) { e.preventDefault(); mzFocus(false); }
  });
  $('mzOk').addEventListener('click', () => {
    const nx = mz.queue.shift();
    if (nx && mzLoad().includes(nx)) mzOpen(nx, { queue: mz.queue }); else { mzFocus(false); stDlgHide(d); }
  });
  $('mzGo').addEventListener('click', () => {
    const t = mzToday(), q = mzLoad().filter((it) => mzDue(it, t)).sort((a, b) => a.d - b.d || a.v - b.v || a.x - b.x);
    if (q.length) mzOpen(q[0], { queue: q.slice(1) });
  });
  $('mzAddF').addEventListener('submit', (e) => {
    e.preventDefault();
    const box = $('mzAddIn'), t = box.value.trim(), m = $('mzMsg'); if (!t) return;
    mz.undo = null;
    const r = parsePassages(t);
    if (!r.blocks.length) { m.textContent = r.errors.join(' ') || 'Escribe un versículo o un pasaje; por ejemplo, «Salmos 23:1».'; m.classList.add('err'); return; }
    const k = mainVer(), added = [], had = [], long = [], parts = [];
    let full = false;
    for (const b of r.blocks) {
      const x = b.v1 - b.v0;
      if (x >= MZ_MAXV) { long.push(refText(b.v0, x)); continue; }
      const [it, isNew] = mzAdd(b.v0, x, k);
      if (!it) { full = true; continue; }
      (isNew ? added : had).push(mzLabel(it));
    }
    if (added.length) parts.push('Se agregó ' + added.join('; ') + '.');
    if (had.length) parts.push((had.length === 1 ? 'Ya estaba ' : 'Ya estaban ') + had.join('; ') + '.');
    if (long.length) parts.push('Para memorizar, elige hasta ' + MZ_MAXV + ' versículos (' + long.join('; ') + (long.length === 1 ? ' tiene más).' : ' tienen más).'));
    if (full) parts.push('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
    parts.push(...r.errors);
    m.textContent = parts.join(' '); m.classList.toggle('err', !added.length);
    if (added.length) { box.value = ''; const miss = mzLoad().filter((it) => !mzHas(it)); if (miss.length) Promise.all(miss.map((it) => loadBooks(it.k, booksOf(it.v, it.v + it.x), true))).then(() => { if (li.open) mzListRender(); }, () => {}); }
    mzListRender();
  });
  window.addEventListener('storage', (e) => { if (e.key === MZ_KEY) { MZ = null; tabSync(); if (li.open) mzListRender(); } });   /* otra pestaña */
}
/* ---------- el buscador desde la barra de arriba ----------
   La cita de la barra (con su lupa) o la tecla «/» abren el buscador de arriba encima de la página, sin perder el lugar:
   otro pasaje o palabras, el modo, la versión, «Aa», el orden y los filtros. Se cierra al buscar, al cambiar de modo,
   con Esc o tocando fuera (ese toque no hace nada más). Mientras flota, un espacio igual guarda su lugar. */
let qSp = null;
const qOn = () => $('toolbar').classList.contains('flot');
function qOpen() {
  const tb = $('toolbar'), j = $('jump');
  if (!qOn()) {
    setMenu(false); hideVtip();
    qSp = el('div', 'tb-space'); qSp.style.height = tb.offsetHeight + 'px'; qSp.setAttribute('aria-hidden', 'true');
    tb.style.setProperty('--qw', tb.offsetWidth + 'px');
    tb.before(qSp); tb.classList.add('flot'); $('qVeil').hidden = false;
    pkFit();                                            /* más angosto: el libro, quizá abreviado */
  }
  try { j.focus({ preventScroll: true }); j.select(); } catch (_) { /* sin foco */ }
}
function qClose() {
  if (!qOn()) return;
  const tb = $('toolbar');
  tb.classList.remove('flot'); tb.style.removeProperty('--qw');
  if (qSp) { qSp.remove(); qSp = null; }
  pkFit();
  $('qVeil').hidden = true;
  setSizeMenu(false); setVerMenu(false); showRecent(false);
}
function wireQ() {
  $('rdRunQ').addEventListener('click', () => (qOn() ? qClose() : qOpen()));
  window.addEventListener('pointerdown', (e) => {         /* tocar fuera lo cierra, y ese toque no hace nada más (como los menús) */
    if (!qOn() || $('toolbar').contains(e.target) || $('rdRunQ').contains(e.target) || (e.target.closest && e.target.closest('#lpMenu'))) return;
    qClose(); menuEat = performance.now(); e.stopImmediatePropagation();
    if (e.pointerType === 'mouse') e.preventDefault();
  }, true);
  window.addEventListener('keydown', (e) => {            /* Esc: primero lo de dentro (la lista de recientes, la versión, «Aa»), luego el buscador */
    if (e.key === 'Escape' && qOn()) { if ($('recent').hidden && $('verMenu').hidden && $('sizeMenu').hidden) qClose(); return; }
  }, true);
  document.addEventListener('keydown', (e) => {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]')) return;
    const t = e.target; if (t && t.closest && t.closest('input, textarea, select, [contenteditable]')) return;
    e.preventDefault();
    const r = $('toolbar').getBoundingClientRect();
    if (!qOn() && r.bottom > 40 && r.top < innerHeight) { const j = $('jump'); j.focus(); j.select(); } else qOpen();   /* «/»: el buscador (si no se ve, flotando) */
  });
  window.addEventListener('resize', () => { if (qOn() && qSp) $('toolbar').style.setProperty('--qw', qSp.offsetWidth + 'px'); });
  for (const t of ['popstate', 'hashchange']) window.addEventListener(t, qClose);   /* atrás o adelante del navegador: se cierra */
}
/* ---------- mantener el lugar al cambiar todo de una vez ----------
   «Ver todas las conexiones», «Ver solo los versículos», «Ver textos completos» y «Ver textos en 3 líneas» cambian el alto
   de la página arriba y abajo de lo que se está viendo. Antes del cambio se toma un punto (el versículo o la conexión de
   la flecha que se presionó; desde el menú ⋮, lo primero que se ve debajo de la barra) y, ya acomodada la página, se deja
   donde estaba. Si ese versículo se cierra o esa conexión se acorta, su principio queda a la vista. */
function placeRef(from) {                               /* { g: el versículo, li: la conexión (si hay) } */
  if (from) return { g: from.closest('.ls-grp'), li: from.classList.contains('lv-exp') ? from.closest('.lv-row') : null };
  const g = [...$('listBody').querySelectorAll('.ls-grp')].find((x) => x.getBoundingClientRect().bottom > RUNH + 2);
  if (!g) return null;
  const cov = RUNH + lvCover(g);
  const li = g.classList.contains('closed') ? null : [...g.querySelectorAll('.lv-row')].find((r) => r.getBoundingClientRect().bottom > cov + 4) || null;
  return { g, li: li && li.getBoundingClientRect().top < innerHeight ? li : null };
}
function keepPlace(ref, fn) {
  const g = ref && ref.g;
  if (!g || !g.isConnected) { fn(); return; }
  const li = ref.li && ref.li.isConnected && ref.li.offsetParent ? ref.li : null;
  const open0 = !g.classList.contains('closed'), gt0 = g.getBoundingClientRect().top;
  const y0 = open0 ? Math.max(gt0, RUNH) : gt0;          /* donde se ve el versículo (su encabezado fijo, si lo estaba) */
  const lt0 = li ? li.getBoundingClientRect().top : 0, lh0 = li ? li.offsetHeight : 0;
  const de = document.documentElement; de.style.overflowAnchor = 'none';   /* que el navegador no acomode por su cuenta */
  fn();
  const fix = () => {
    if (!g.isConnected) return;
    const open = !g.classList.contains('closed');
    let now, want;
    if (li && open && li.isConnected && li.offsetParent) {   /* la conexión: donde estaba; si se acortó, su principio a la vista */
      now = li.getBoundingClientRect().top;
      want = li.offsetHeight < lh0 - 1 ? Math.max(lt0, RUNH + lvCover(g) + 6) : lt0;
    } else {                                            /* el versículo: si sigue abierto, igual; si se cerró o se abrió, su encabezado donde se veía */
      now = g.getBoundingClientRect().top;
      want = open0 && open ? gt0 : y0;
    }
    if (Math.abs(now - want) > 0.5) window.scrollBy(0, now - want);
  };
  fix();
  requestAnimationFrame(() => requestAnimationFrame(() => { fix(); de.style.overflowAnchor = ''; }));
}
const openAll = () => { setAllGroups(true); remeasure(); };   /* ya medido, para acomodar la página de una vez */
/* ---------- mantener presionada una flecha: lo mismo para todos ----------
   La flecha de un versículo (mostrar u ocultar sus conexiones) y la ⌄ de una conexión (su texto completo o en 3 líneas):
   tocarlas cambia solo esa; mantenerlas presionadas (o con clic derecho) abre un menú corto que lo hace con todas, con
   solo las opciones que cambian algo. */
const LP_SEL = '.ls-tog, .lv-exp';
let lp = null;                                          /* { b, x, y, timer, done, until } */
function lpCancel() { if (lp && !lp.done) clearTimeout(lp.timer); if (!lp || !lp.done) lp = null; }
function lpItems(b) {
  if (b.id === 'jumpGo') return qmItems();
  const body = $('listBody'), out = [];
  if (b.classList.contains('ls-tog')) {
    const gs = [...body.querySelectorAll('.ls-grp')], closed = gs.filter((g) => g.classList.contains('closed')).length;
    if (gs.length < 2) return out;
    if (closed > 0) out.push(['Ver todas las conexiones', $('lsOpen').querySelector('svg').outerHTML, () => keepPlace(placeRef(b), openAll)]);
    if (closed < gs.length) out.push(['Ver solo los versículos', $('lsClose').querySelector('svg').outerHTML, () => keepPlace(placeRef(b), () => setAllGroups(false))]);
  } else {
    const rows = [...body.querySelectorAll('.lv-row')].filter((li) => !li.querySelector('.lv-exp').hidden), open = rows.filter((li) => li.classList.contains('open')).length;
    if (rows.length < 2) return out;
    const ic = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + FULL_ICONS[k] + '</svg>';
    if (open < rows.length) out.push(['Ver textos completos', ic('on'), () => keepPlace(placeRef(b), () => setFull(true))]);
    if (open > 0) out.push(['Ver textos en 3 líneas', ic('off'), () => keepPlace(placeRef(b), () => setFull(false))]);
  }
  return out;
}
function lpClose() { const m = $('lpMenu'); if (m && !m.hidden) { m.hidden = true; m.textContent = ''; } }
/* ---- mantener presionada la lupa del buscador («Ver»): lo que se puede hacer con lo escrito ----
   Un pasaje: leerlo, estudiar sus conexiones, escucharlo, memorizarlo (si es corto), proyectarlo, agregarlo a un estudio,
   copiar su texto o compartirlo. Palabras: buscarlas (también en la otra versión) o compartir la búsqueda. Un número
   Strong: dónde aparece o compartirlo. Sin nada escrito: buscar por libro y capítulo, o las recientes. */
const QM_IC = {
  leer: '<path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/>',
  estudio: '<circle cx="6" cy="6" r="2.2"/><circle cx="18" cy="9" r="2.2"/><circle cx="8" cy="18" r="2.2"/><path d="M8 7l8 1.6M7.4 8.1l.4 7.7M16.3 10.6l-6.6 6"/>',
  bocina: '<path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/>',
  memorizar: '<path d="M9.5 20.5v-2.8c-2.6-.7-4.5-3-4.5-5.8 0-3.5 2.9-6.4 6.5-6.4 3.4 0 6.2 2.6 6.4 5.9l1.6 2.6h-1.6v2.3c0 1.2-1 2.1-2.1 2.1h-1.3v2.1"/><circle class="f" fill="currentColor" stroke="none" cx="11.4" cy="11.3" r="1.25"/><path stroke-width="1.3" d="M13.8 11.3h1.2M13.1 13l.63.63M11.4 13.7v1.2M9.7 13l-.63.63M9 11.3H7.8M9.7 9.6l-.63-.63M11.4 8.9V7.7M13.1 9.6l.63-.63"/>',
  proyectar: '<path d="M3 4.5h18"/><path d="M4.5 4.5v10h15v-10"/><path d="M12 14.5V18"/><path d="M8.5 21l3.5-3 3.5 3"/>',
  estudios: '<path d="M12.5 19.5h-8A1.5 1.5 0 0 1 3 18V7.5A1.5 1.5 0 0 1 4.5 6h5.9l1.9 2.5h7.2A1.5 1.5 0 0 1 21 10v2.5"/><path d="M18 14.5v6M15 17.5h6"/>',
  copiar: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>',
  compartir: '<circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/>',
  lupa: '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>',
  version: '<path d="M4 6h10M4 10h7M4 14h10M4 18h7"/><path d="M17 8l3 3-3 3"/>',
  libros: '<path d="M5 4.5h3.5v15H5zM10.5 4.5H14v15h-3.5z"/><path d="M15.8 5.4l3.2-.9 3 14.4-3.2.9z"/>',
  reloj: '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>'
};
const qmIc = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + QM_IC[k] + '</svg>';
function qmItems() {
  const t = $('jump').value.trim(), out = [];
  if (!ready) return out;
  if (!t) {
    out.push(['Buscar por libro y capítulo', qmIc('libros'), () => { qClose(); pkOpen(); }]);
    if (recentList().length) out.push(['Búsquedas recientes', qmIc('reloj'), () => { qClose(); pkOpen('recientes'); }]);
    return out;
  }
  const wq = wordQuery(t);
  if (wq) {
    out.push(['Ver dónde aparece ' + wq, qmIc('lupa'), () => qmRun(t)]);
    out.push(['Compartir el enlace', qmIc('compartir'), () => qmLink(wq + ' · Conexiones de la Biblia', SITE + '#palabra=' + wq)]);
    return out;
  }
  const sq = textQuery(t);
  if (sq) {
    out.push(['Buscar «' + sq + '»', qmIc('lupa'), () => qmRun(t)]);
    for (const k of ['rv', 'bes']) if (k !== mainVer()) out.push(['Buscarlo en la ' + VERS[k].name, qmIc('version'), () => { applyVer(k, true); qmRun(t); }]);
    out.push(['Compartir la búsqueda', qmIc('compartir'), () => qmLink('«' + sq + '» · Conexiones de la Biblia', SITE + '#buscar=' + encodeURIComponent(sq))]);
    return out;
  }
  const bl = parsePassages(t).blocks;
  if (!bl.length) return out;
  const one = bl.length === 1, x = bl[0].v1 - bl[0].v0;
  out.push(['Leer', qmIc('leer'), () => qmRun(t, true)]);
  out.push(['Estudiar sus conexiones', qmIc('estudio'), () => qmRun(t, false)]);
  if (TTS_OK) out.push(['Escuchar', qmIc('bocina'), () => qmListen(t)]);
  if (one && x < MZ_MAXV) out.push(['Memorizar', qmIc('memorizar'), () => { qClose(); mzFrom(bl[0].v0, x); }]);
  out.push(['Proyectar', qmIc('proyectar'), () => { qClose(); pjOpen(() => { let rows = []; for (const b of bl) rows = rows.concat(pjRows(b.v0, b.v1)); return rows.length === 1 ? pjChapter(rows[0].s) : rows; }, bl[0].v0); }]);
  out.push(['Agregar a un estudio', qmIc('estudios'), () => { qClose(); stPick(bl.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })), pasLabel(bl)); }]);
  out.push(['Copiar el texto', qmIc('copiar'), () => qmCopy(bl)]);
  out.push(['Compartir', qmIc('compartir'), () => qmShare(bl)]);
  return out;
}
function qmRun(t, lectura) {                            /* buscarlo (en Lectura o en Estudio, si se pidió) */
  const was = rd.on;
  if (lectura != null && lectura !== rd.on) setMode(lectura, true);
  $('jump').value = t; syncClear();
  if (runPassages(t, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); qClose(); return true; }
  if (rd.on !== was) renderLista();
  return false;
}
function qmListen(t) {                                  /* leerlo en voz alta, desde el principio */
  if (!qmRun(t, true)) return;
  let n = 0;
  const go = () => { if (vstate === 'ready' && $('listBody').querySelector('.rd-v')) { ttsStart(); return; } if (++n < 240) requestAnimationFrame(go); };
  loadVerseText().then(() => requestAnimationFrame(go), () => {});
}
function qmText(bl) {                                   /* «Juan 3:16 (RV1909)» y su texto, de cada pasaje */
  const out = [];
  for (const b of bl) {
    const x = b.v1 - b.v0, ref = refText(b.v0, x);
    if (out.length) out.push('');
    out.push(ref + ' (' + verShort() + ')', passageText(b.v0, x));
    if (rdTwo()) out.push('', ref + ' (BES)', besText(b.v0, x));
  }
  return out;
}
async function qmCopy(bl) {
  qClose();
  if (vstate !== 'ready') { try { await loadVerseText(); } catch (_) { toast('No se pudo cargar el texto.'); return; } }
  const ok = await copyText(qmText(bl).join('\n'));
  toast(ok ? 'Se copió ' + pasLabel(bl) + ' con su texto.' : 'No se pudo copiar.');
}
async function qmShare(bl) {
  qClose();
  const out = vstate === 'ready' ? qmText(bl) : [pasLabel(bl)];
  out.push('', SITE + '#' + pasHash(bl));
  await qmSend(pasLabel(bl) + ' · Conexiones de la Biblia', out.join('\n'));
}
function qmLink(title, url) { qClose(); qmSend(title, title.replace(/ · Conexiones de la Biblia$/, '') + '\n' + url); }
async function qmSend(title, text) {
  const data = { title, text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  toast(ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function wireQm() {                                     /* la lupa: un toque busca; mantenerla presionada (o clic derecho), el menú */
  const g = $('jumpGo');
  g.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    lp = null;
    const p = { b: g, x: e.clientX, y: e.clientY, done: false, until: 0, timer: 0 };
    p.timer = setTimeout(() => {
      if (lp !== p) return;
      if (lpOpen(g)) { p.done = true; p.until = performance.now() + 4000; try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ } }
      else lp = null;
    }, PRESS_MS);
    lp = p;
  });
  g.addEventListener('contextmenu', (e) => {
    e.preventDefault();
    const m = $('lpMenu');
    if (m && !m.hidden && lp && lp.b === g) return;     /* ya lo abrió el mantener presionado */
    if (lp) clearTimeout(lp.timer);
    if (lpOpen(g)) lp = { b: g, done: true, until: performance.now() + 700 }; else lp = null;
  });
  g.addEventListener('click', (e) => {                    /* el toque que abrió el menú no busca */
    if (e.detail !== 0 && lp && lp.done && lp.b === g && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }   /* (Intro: detail 0) */
    if (lp && lp.b === g) lp = null;
  }, true);
}
function lpOpen(b) {
  const items = lpItems(b); if (!items.length) return false;
  setMenu(false); hideVtip();
  let m = $('lpMenu');
  if (!m) { m = el('div', 'menu-pop lp-menu'); m.id = 'lpMenu'; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', 'Para todos'); document.body.append(m); }
  m.textContent = '';
  for (const [t, svg, fn] of items) {
    const it = el('button'); it.type = 'button'; it.setAttribute('role', 'menuitem');
    it.innerHTML = svg; it.append(el('span', null, t));
    it.addEventListener('click', () => { lpClose(); lp = null; fn(); });
    m.append(it);
  }
  m.hidden = false;
  const r = b.getBoundingClientRect(), h = m.offsetHeight, w = m.offsetWidth;
  const top = r.bottom + 6 + h <= innerHeight - 8 ? r.bottom + 6 : Math.max(8, r.top - 6 - h);
  m.style.top = Math.round(top) + 'px'; m.style.left = Math.round(Math.max(8, Math.min(innerWidth - 8 - w, r.right - w))) + 'px';
  const f = m.querySelector('button'); if (f) try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  return true;
}
function wireLp() {
  const body = $('listBody');
  MENUS.push(['lpMenu', lpClose]);                      /* tocar fuera lo cierra (y ese toque no hace nada más) */
  body.addEventListener('pointerdown', (e) => {
    const b = e.target.closest && e.target.closest(LP_SEL);
    if (!b || (e.pointerType === 'mouse' && e.button !== 0)) return;
    lp = null;
    const p = { b, x: e.clientX, y: e.clientY, done: false, until: 0, timer: 0 };
    p.timer = setTimeout(() => {
      if (lp !== p) return;
      if (lpOpen(b)) { p.done = true; p.until = performance.now() + 4000; try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ } }
      else lp = null;
    }, PRESS_MS);
    lp = p;
  });
  window.addEventListener('pointermove', (e) => { if (lp && !lp.done && Math.hypot(e.clientX - lp.x, e.clientY - lp.y) > 10) lpCancel(); }, true);
  const up = () => { if (!lp) return; if (lp.done) lp.until = performance.now() + 700; else lpCancel(); };
  window.addEventListener('pointerup', up, true);
  window.addEventListener('pointercancel', up, true);
  body.addEventListener('contextmenu', (e) => {           /* mantener presionado (o clic derecho): el menú, no el del navegador */
    const b = e.target.closest && e.target.closest(LP_SEL); if (!b) return;
    e.preventDefault();
    if (lp && lp.done && lp.b === b) return;
    if (lp) clearTimeout(lp.timer);
    if (lpOpen(b)) lp = { b, done: true, until: performance.now() + 700 }; else lp = null;
  });
  body.addEventListener('click', (e) => {                 /* el toque que abrió el menú no cambia esa flecha */
    if (!lp || !lp.done) return;
    const b = e.target.closest && e.target.closest(LP_SEL);
    if (b === lp.b && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }
    lp = null;
  }, true);
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') lpClose(); });
  window.addEventListener('scroll', () => { if (!lp || !lp.done || performance.now() > lp.until) lpClose(); }, { passive: true });   /* fijo junto a la flecha: si la página se mueve, se cierra */
}
/* leer el capítulo del versículo: Lectura, con el versículo a la vista y marcado un momento */
function rdsReadChapter() {
  const c = rdsCur; if (!c) return;
  const v = c.v, was = rd.on;
  rdsCloseAll();
  setMode(true, true);
  const before = pas.text;
  goTo(chapterName(verseChap[v]));
  if (pas.text === before && !was) { renderLista(); scrollToResults(); }
  let n = 0;
  const seek = () => {
    const sp = [...$('listBody').querySelectorAll('.rd-v[data-v]')].find((t) => +t.dataset.v <= v && v <= +t.dataset.e);
    if (!sp) { if (++n < 90) requestAnimationFrame(seek); return; }
    window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - 72));
    sp.classList.add('flash'); setTimeout(() => sp.classList.remove('flash'), 1900);
  };
  requestAnimationFrame(seek);
}
function rdsVerseText(c) {                              /* «Juan 3:16 — Porque de tal manera… (RV1909)» (y la BES, con «Las dos») */
  const x = c.e - c.v, ref = refText(c.v, x);
  let t = ref + ' — ' + passageText(c.v, x) + ' (' + verShort() + ')';
  if (rdTwo()) t += '\n' + ref + ' — ' + besText(c.v, x) + ' (BES)';
  return t;
}
function rdsCopy() {
  const c = rdsCur; if (!c) return;
  if (vstate !== 'ready') { $('rdsSt').textContent = 'Espera: el texto aún se está cargando.'; return; }
  const ref = refText(c.v, c.e - c.v);
  copyText(rdsVerseText(c)).then((ok) => { if (rdsCur === c) $('rdsSt').textContent = ok ? 'Se copió ' + ref + ' con su texto.' : 'No se pudo copiar.'; });
}
async function rdsShare() {
  const c = rdsCur; if (!c) return;
  const x = c.e - c.v, ref = refText(c.v, x), out = [ref + ' (' + verShort() + ')'];
  if (vstate === 'ready') { out.push(passageText(c.v, x)); if (rdTwo()) out.push('', ref + ' (BES)', besText(c.v, x)); }
  out.push('', SITE + hashFor(c.v, x));
  const text = out.join('\n'), data = { title: ref + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (err) { if (err && err.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  if (rdsCur === c) $('rdsSt').textContent = ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.';
}
/* una ficha (vista compacta): su hoja */
function citeSheet(a) {
  hideVtip();
  const v = +a.dataset.v, x = +a.dataset.x || 0, g = a.closest('.ls-grp[data-v]');
  rdSheetOpen(v, v + x, null, false, { ctx: 'row', meta: g ? 'Conexión de ' + refText(+g.dataset.v, 0) : '' });
}
/* pasar a estudiar el versículo (con sus palabras originales abiertas, si se pidió) */
function rdStudy(withOg) {
  const c = rdsCur; if (!c) return;
  rdsCloseAll();
  if (withOg) ogOpen.add(c.v);
  setMode(false, true);
  const before = pas.text;
  goTo(refText(c.v, c.e - c.v));
  if (pas.text === before) { renderLista(); scrollToResults(); }
}
function rdListenHere() {
  const c = rdsCur; if (!c) return;
  const t = c.tts && c.tts.isConnected ? c.tts : c.span && c.span.isConnected ? c.span : $('listBody').querySelector('.rd-v[data-v="' + c.v + '"]');
  rdSheetClose();
  ttsStartAt(t);
}
/* el texto de la lectura, para copiar: la cita arriba y cada versículo con su número */
function rdAsText() {
  const out = [$('lsTitle').textContent + ' (' + (rdTwo() ? 'RV1909 y BES' : verShort()) + ')'];
  const line = (p) => [...p.querySelectorAll('.rd-v')].map((sp) => {
    const nb = sp.querySelector(':scope > .rd-n, :scope > .rd-cn'), v = +sp.dataset.v, e = +sp.dataset.e;
    return (e > v ? verseNo(v) + '-' + verseNo(e) : verseNo(v)) + ' ' + [...sp.childNodes].filter((x) => x !== nb && !(x.classList && x.classList.contains('rd-ntw'))).map((x) => x.textContent).join('').trim();
  }).join(' ');
  for (const sec of $('listBody').querySelectorAll('.rd-blk')) {
    if (sec.querySelector('.rd-h')) out.push('', sec.dataset.label);
    for (const col of sec.querySelectorAll('.rd-col')) {
      for (const n of col.children) {
        if (n.classList.contains('rd-p')) out.push('', line(n));
        else if (n.classList.contains('rd-poem')) { out.push(''); for (const q of n.children) out.push(line(q)); }
        else out.push('', n.textContent);
      }
    }
  }
  return out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
}
function wireMode() {
  let saved = '';
  try { saved = localStorage.getItem(RD_KEY) || ''; } catch (_) { /* sin memoria */ }
  setMode(saved !== 'estudio', false);                  /* Lectura, si no se eligió Estudio */
  $('modeSeg').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-mode]'); if (!b) return;
    const on = b.dataset.mode === 'lectura'; if (on === rd.on) return;
    qClose(); setMode(on, true); renderLista();
    sr.textContent = on ? 'Modo Lectura: el texto de corrido.' : 'Modo Estudio: cada versículo con sus conexiones.';
  });
  $('listBody').addEventListener('click', (e) => {     /* Lectura: tocar un versículo (su número o su texto) abre su hoja; su ✎ muestra u oculta su nota */
    const t = e.target; if (!t || !t.closest) return;
    const q = t.closest('.rd-ntp .rd-note, .rd-ntp .rd-npx');
    if (q) {                                            /* la nota de abajo: tocarla la cambia; su × la oculta */
      e.preventDefault();
      const v = +q.dataset.v;
      if (q.classList.contains('rd-npx')) {
        rdNtOpen.delete(v); mkPaintV(v);
        const a = $('listBody').querySelector('.rd-v[data-v="' + v + '"] .rd-nt'); if (a) a.focus({ preventScroll: true });
      } else rdSheetOpen(v, +q.dataset.e, $('listBody').querySelector('.rd-v[data-v="' + v + '"]'), true, { ctx: 'rd', mk: true });
      return;
    }
    const b = t.closest('.rd-n, .rd-cn, .rd-nt'), sp = b ? b.closest('.rd-v[data-v]') : t.closest('.rd-v[data-v]');
    if (!sp || e.defaultPrevented) return;
    const nt = !!b && b.classList.contains('rd-nt');
    if (nt) {                                           /* el ✎: la nota, ahí mismo (para cambiarla, se toca la nota) */
      e.preventDefault();
      const v = +sp.dataset.v;
      if (rdNtOpen.has(v)) rdNtOpen.delete(v); else rdNtOpen.add(v);
      mkPaintV(v);
      return;
    }
    if (b && !nt && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */
    if (!b) { let sel = ''; try { sel = String(window.getSelection() || ''); } catch (_) { sel = ''; } if (sel.trim()) return; }   /* si se está seleccionando texto, no */
    e.preventDefault();
    rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, nt, { ctx: 'rd', mk: nt });   /* su ✎: solo colores, nota y estudio */
  });
  $('listBody').addEventListener('click', (e) => {
    const p = e.target.closest && e.target.closest('.lv-pin.on'); if (!p) return;
    const hd = p.nextElementSibling, b = e.target.closest('.og-btn, .ls-tog, .lv-mk, .lv-sb, .lv-nb');
    const cls = b ? ['og-btn', 'lv-mk', 'lv-sb', 'lv-nb', 'ls-tog'].find((c) => b.classList.contains(c)) : '';
    const o = cls && hd ? hd.querySelector('.' + cls) : null;
    if (o) {
      o.click();
      if (!/^(og-btn|lv-sb|lv-nb)$/.test(cls) || o.getAttribute('aria-expanded') !== 'true') return;
      const q = p.parentElement.querySelector(':scope > ' + (cls === 'og-btn' ? '.og' : cls === 'lv-sb' ? '.lv-stp' : '.lv-ntp'));   /* las palabras, los estudios o la nota: sube a verlos, debajo de la copia */
      if (q) { window.scrollTo({ top: Math.max(0, q.getBoundingClientRect().top + window.scrollY - RUNH - p.offsetHeight - 8), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); return; }
    }
    window.scrollTo({ top: Math.max(0, grpTop(p.parentElement) - RUNH), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  $('listBody').addEventListener('keydown', (e) => {   /* como botón: también con la barra espaciadora */
    if (e.key !== ' ' || !e.target.matches || !e.target.matches('.rd-n, .rd-cn')) return;
    e.preventDefault(); e.target.click();
  });
  $('rdsClose').addEventListener('click', rdSheetClose);
  wireSheetDrag();
  $('rdsStudy').addEventListener('click', () => rdStudy(false));
  $('rdsAll').addEventListener('click', () => rdStudy(false));
  $('rdsWordsAll').addEventListener('click', () => rdStudy(true));
  $('rdsListen').addEventListener('click', rdListenHere);
  $('rdsChap').addEventListener('click', rdsReadChapter);
  $('rdsCopy').addEventListener('click', rdsCopy);
  $('rdsShare').addEventListener('click', rdsShare);
  $('rdsBack').addEventListener('click', () => {
    const p = rdsStack.pop(); if (!p) return;
    mkNoteFlush();
    rdSheetOpen(p.v, p.e, p.span, false, { ctx: p.ctx, tts: p.tts, meta: p.meta, keep: true });
  });
  const d = $('rdSheet');
  d.addEventListener('click', (e) => { if (e.target === d) rdSheetClose(); });   /* toque afuera de la hoja */
  d.addEventListener('close', () => { rdsCur = null; });
  $('rdPrev').addEventListener('click', () => { $('prev').click(); scrollToResults(); });   /* el capítulo nuevo, desde su principio */
  $('rdNext').addEventListener('click', () => { $('next').click(); scrollToResults(); });
  $('rdListen').addEventListener('click', rdRunListen);
  window.addEventListener('scroll', () => {              /* la barra aparece cuando el título ya quedó debajo de ella */
    if (rd.runQ) return;
    rd.runQ = true;
    requestAnimationFrame(() => { rd.runQ = false; const was = rd.headSeen; rdHeadSeen(); if (was !== rd.headSeen) rdRunSync(); else if (!$('rdRun').hidden) rdRunLabel(); pinSync(); lastQ(); });
  }, { passive: true });
  if ('ResizeObserver' in window) new ResizeObserver(rdLayoutQ).observe(document.querySelector('.wrap'), { box: 'border-box' });   /* también su relleno de abajo */
  window.addEventListener('resize', () => { rd.runKey = ''; rdLayoutQ(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(rdLayoutQ);
}

/* ---------- la barra de arriba (en Lectura y en Estudio), la voz arriba y el espacio del final ----------
   La barra aparece al bajar, cuando ya no se ve el título: dice el versículo que está arriba (en Estudio, el que se estudia),
   y su bocina lee desde ahí. Lo que va leyendo la voz queda arriba, justo debajo de la barra; si no es el primer versículo
   de su pasaje y el pasaje cabe completo desde su principio, queda arriba el principio del pasaje. Al final hay espacio para
   que el último versículo también pueda subir hasta arriba. */
const RUNH = 50;                                         /* alto de la barra de arriba */
/* los nombres de los libros, más cortos: «1 Tesalonicenses» → «1 Tes» → «1 Ts» */
const BOOK_MED = ['Gén', 'Éxodo', 'Lev', 'Núm', 'Deut', 'Josué', 'Jueces', 'Rut', '1 Sam', '2 Sam', '1 Reyes', '2 Reyes', '1 Crón', '2 Crón',
  'Esdras', 'Neh', 'Ester', 'Job', 'Salmos', 'Prov', 'Ecl', 'Cant', 'Isaías', 'Jer', 'Lam', 'Ezeq', 'Daniel', 'Oseas', 'Joel', 'Amós', 'Abdías',
  'Jonás', 'Miq', 'Nahúm', 'Hab', 'Sof', 'Hageo', 'Zac', 'Mal', 'Mateo', 'Marcos', 'Lucas', 'Juan', 'Hechos', 'Rom', '1 Cor', '2 Cor', 'Gál',
  'Efesios', 'Filip', 'Col', '1 Tes', '2 Tes', '1 Tim', '2 Tim', 'Tito', 'Filem', 'Heb', 'Sant', '1 Pedro', '2 Pedro', '1 Juan', '2 Juan',
  '3 Juan', 'Judas', 'Apoc'];
function nameVariants(b, full) {                         /* de lo más largo a lo más corto, sin repetir */
  const nm = BOOKS[b][0];
  if (!full.startsWith(nm)) return [full];
  const rest = full.slice(nm.length), out = [full, BOOK_MED[b] + rest, BOOKS[b][1] + rest];
  return out.filter((t, i) => out.indexOf(t) === i);
}
const refVariants = (v, x) => nameVariants(chapBook[verseChap[v]], refText(v, x));
const chapVariants = (c) => nameVariants(chapBook[c], chapterName(c));
function fitLabel(box, span, vs) {                       /* el texto más largo que cabe en un renglón */
  for (const t of vs) { span.textContent = t; if (box.scrollWidth <= box.clientWidth + 0.5) return t; }
  return vs[vs.length - 1];
}
function rdFitNav() {
  for (const b of $('listBody').querySelectorAll('.rd-nav-b .btn')) if (b._v) fitLabel(b, b.querySelector('.rd-nl'), b._v);
}
/* lo que está arriba, debajo de la barra: el versículo (Lectura), o el versículo que se estudia o la fila (Estudio) */
/* en Estudio, dónde termina lo que se ve de un versículo: su texto (o lo que tiene abierto debajo: sus palabras originales,
   su nota, sus estudios o sus conexiones), sin el margen de abajo. Así la barra cambia en cuanto el texto queda debajo de ella */
function lsEnd(g) {
  if (!g.classList.contains('ls-grp')) return g.getBoundingClientRect().bottom;
  let end = -1e9;
  for (const c of g.children) {
    if (c.classList.contains('lv-pin') || !c.offsetHeight) continue;
    let e = c;
    if (c.classList.contains('lv-head')) e = c.querySelector(':scope > .lv-vt2') || c.querySelector(':scope > .lv-vt') || c;
    else if (c.classList.contains('ls-box')) e = c.lastElementChild || c;
    end = Math.max(end, e.getBoundingClientRect().bottom);
  }
  return end > -1e9 ? end : g.getBoundingClientRect().bottom;
}
function rdRunCur() {
  const body = $('listBody'), y = RUNH;
  const list = rd.on ? [...body.querySelectorAll('.rd-v[data-ver="' + (rdTwo() ? 'rv' : mainVer()) + '"]')] : [...body.querySelectorAll('.ls-grp[data-v], .sr-row')];
  if (!list.length) return null;
  let lo = 0, hi = list.length - 1, ans = list.length - 1;
  while (lo <= hi) {                                     /* el primero que todavía se ve debajo de la barra */
    const mid = (lo + hi) >> 1, e = list[mid], rs = rd.on ? e.getClientRects() : null, lr = rs && rs[rs.length - 1];
    const bottom = rd.on ? (lr ? lr.top + lr.height / 2 : -1e9) : lsEnd(e) - 4;   /* en Lectura, la mitad de su último renglón; en Estudio, el final de su texto */
    if (bottom > y) { ans = mid; hi = mid - 1; } else lo = mid + 1;
  }
  let cur = list[ans];
  if (rd.on) {                                           /* si del versículo de arriba solo queda el final del renglón, el que sigue */
    const rs = cur.getClientRects(), last = rs[rs.length - 1], prev = rs[rs.length - 2], nx = list[ans + 1];
    if (nx && prev && prev.top + prev.height / 2 < y) {   /* solo se ve su último renglón, y el que sigue empieza en ese renglón */
      const nr = nx.getClientRects()[0];
      if (nr && Math.abs(nr.top - last.top) < 4) cur = nx;
    }
  }
  return cur;
}
function rdHeadSeen() {
  const h = document.querySelector('#resCard .ls-head');
  if (!h || !h.offsetParent) { rd.headSeen = true; return; }
  /* se ven el título y sus botones. La barra aparece en cuanto esos botones empiezan a salir por arriba (con un título de
     dos renglones salen bastante antes que el título): así siempre hay controles a la vista */
  const t = h.querySelector('.ls-tools');
  rd.headSeen = h.getBoundingClientRect().bottom > RUNH && !(t && t.offsetParent && t.getBoundingClientRect().top < -1);
}
function elTop(e) {                                      /* arriba del renglón donde empieza (con su interlineado), o del número grande */
  const rs = e.getClientRects();
  if (!rs.length) return e.getBoundingClientRect().top + window.scrollY;
  const lh = parseFloat(getComputedStyle(e).lineHeight) || rs[0].height;
  let t = rs[0].top - Math.max(0, (lh - rs[0].height) / 2);
  const cn = e.querySelector && e.querySelector(':scope > .rd-cn'); if (cn) t = Math.min(t, cn.getBoundingClientRect().top);
  return t + window.scrollY;
}
function elBottom(e) { const rs = e.getClientRects(); return (rs.length ? rs[rs.length - 1].bottom : e.getBoundingClientRect().bottom) + window.scrollY; }
const grpTop = (g) => g.getBoundingClientRect().top + window.scrollY + (parseFloat(getComputedStyle(g).paddingTop) || 0);
/* a dónde va la pantalla para que lo que se lee quede arriba */
function ttsTarget(hl, tail) {
  const room = window.innerHeight - ($('tts').offsetHeight || 0) - RUNH - 12;
  if (rd.on) {
    const top = elTop(hl), col = hl.closest('.rd-col');
    if (col && !tail) { const st = col.getBoundingClientRect().top + window.scrollY; if (st < top - 2 && elBottom(hl) - st <= room) return st - RUNH - 2; }
    return top - RUNH;                                   /* su renglón, justo debajo de la barra: sin pedazos del renglón de antes */
  }
  const g = hl.closest('.ls-grp');
  if (!g) return hl.getBoundingClientRect().top + window.scrollY - RUNH - 6;
  const hd = g.querySelector(':scope > .lv-head'), gt = grpTop(g);
  if (hd && (hl === hd || hd.contains(hl))) return gt - RUNH;          /* el versículo que se estudia: su encabezado, debajo de la barra */
  const top = hl.getBoundingClientRect().top + window.scrollY, bottom = top + hl.offsetHeight;
  if (!tail && gt < top - 2 && bottom - gt <= room) return gt - RUNH;   /* cabe desde el versículo que se estudia */
  return top - RUNH - lvCover(g) - 4;
}
/* el espacio del final: lo justo para que lo último pueda quedar arriba */
function tailSync() {
  const w = document.querySelector('.wrap'), cur = rd.tail || 0;
  if (window.innerWidth !== rd.vw) { rd.vw = window.innerWidth; rd.vh = 0; }
  rd.vh = Math.max(rd.vh || 0, window.innerHeight);     /* el alto mayor: la barra del navegador aparece y desaparece */
  let need = 0;
  if (!$('resCard').hidden) {
    const items = ttsItems(), last = items[items.length - 1];
    if (last) need = Math.max(0, Math.ceil(ttsTarget(ttsMark(last), true) + rd.vh - (document.documentElement.scrollHeight - cur)));
  }
  if (Math.abs(need - cur) > 1) { rd.tail = need; w.style.setProperty('--tail', need + 'px'); }
}
function rdLayoutQ() {                                   /* tras cualquier cambio de tamaño, una vez por cuadro */
  if (rd.layQ) return;
  rd.layQ = true;
  requestAnimationFrame(() => {
    rd.layQ = false;
    mkPaintAll();
    if (!rd.on && ls.cur && ls.cur.view === 'txt') checkSticky($('listBody'));   /* cambió el alto: otra versión, otro tamaño, girar el teléfono */
    tailSync(); rdHeadSeen(); rdRunSync(); rdFitNav(); pinSync();
  });
}
/* la bocina de la barra: lee desde lo que dice la barra; si ya está leyendo algo que se ve, lo detiene */
function rdRunListen() {
  if (!TTS_OK) return;
  if (TTS.state !== 'off' && TTS.cur && TTS.cur.hl.isConnected) {
    const r = TTS.cur.hl.getBoundingClientRect(), bottom = window.innerHeight - ($('tts').offsetHeight || 0);
    if (r.bottom > RUNH && r.top < bottom) { ttsStop(); return; }
  }
  const cur = rdRunCur();
  let e = null;
  if (cur) e = rd.on ? cur : cur.classList.contains('sr-row') ? cur.querySelector('a.lv-go[data-v]') : cur.querySelector('.ls-vt[data-v]') || cur.querySelector('a.lv-go[data-v]');
  if (e) ttsStartAt(e); else if (TTS.state === 'off') ttsStart();
}

/* ---------- hebreo, arameo y griego: las palabras originales de cada versículo ----------
   Datos de STEPBible (Tyndale House, CC BY 4.0), en data/orig/, con la numeración de la King James que usa la página.
   bNN.txt: una línea por versículo; palabras separadas por tabulador: original|transliteración|significado|gramática|ids.
   En el hebreo, «/» separa prefijos, palabra y sufijos, y en ids la palabra principal lleva «*».
   lexH.json y lexG.json: palabra de diccionario, transliteración, significado y clase de cada id; etiquetas de gramática;
   número Strong con cuántas veces aparece. concH.txt y concG.txt: versículos de cada número Strong (diferencias en base 36).
   alH-rv.txt, alG-rv.txt, alH-bes.txt y alG-bes.txt: en el mismo orden que concH y concG, qué palabras de la fila de la
   RV1909 (o del versículo de la BES) traducen esa palabra; índices de palabra en base 36 separados por «.», contados como OVW.
   Se bajan solo al abrirlos (el libro que se consulta), y el service worker los guarda para usarlos sin conexión. */
const OG = { lex: {}, lexP: {}, book: {}, bookP: {}, conc: {}, concP: {}, al: {}, alP: {}, heb: false };
const ogOpen = new Set();                               /* versículos con las palabras originales abiertas (se conservan al redibujar) */
const OG_ARAM = [[26, 2, 4, 7, 28], [14, 4, 8, 6, 18], [14, 7, 12, 7, 26], [23, 10, 11, 10, 11]];   /* Daniel, Esdras y Jeremías en arameo */
const ogTest = (v) => (chapBook[verseChap[v]] < NT_FIRST ? 'H' : 'G');
function ogAram(v) {
  const c = verseChap[v], b = chapBook[c], ch = chapNum[c], vn = verseNo(v);
  return OG_ARAM.some(([bb, c1, v1, c2, v2]) => b === bb && (ch > c1 || (ch === c1 && vn >= v1)) && (ch < c2 || (ch === c2 && vn <= v2)));
}
const ogLang = (v) => (ogTest(v) === 'G' ? 'Griego' : ogAram(v) ? 'Arameo' : 'Hebreo');
const ogLangAttr = (v) => (ogTest(v) === 'G' ? 'grc' : ogAram(v) ? 'arc' : 'he');
function ogFetch(url, json) {
  return fetch(url).then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return json ? r.json() : r.text(); });
}
function ogLoad(kind, key, url, json, parse) {
  const P = OG[kind + 'P'];
  if (!P[key]) P[key] = ogFetch(url, json).then((d) => { OG[kind][key] = parse ? parse(d) : d; return OG[kind][key]; }, (e) => { P[key] = null; throw e; });
  return P[key];
}
const ogLex = (t) => ogLoad('lex', t, 'data/orig/lex' + t + '.json', true);
const ogBook = (b) => ogLoad('book', b, 'data/orig/b' + String(b + 1).padStart(2, '0') + '.txt', false, (x) => x.split('\n'));
const ogConc = (t) => ogLoad('conc', t, 'data/orig/conc' + t + '.txt', false, (x) => x.split('\n'));
const ogAlign = (t, m) => ogLoad('al', t + '-' + m, 'data/orig/al' + t + '-' + m + '.txt', false, (x) => x.split('\n'));
function ogHebFont() {                                  /* la letra hebrea con vocales se pide solo cuando hace falta */
  if (OG.heb) return;
  OG.heb = true;
  const l = document.createElement('link');
  l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=Noto+Serif+Hebrew:wght@400;600&display=swap';
  document.head.append(l);
}
function ogWords(v) {
  const b = chapBook[verseChap[v]], lines = OG.book[b], line = lines ? lines[v - chapStart[bookFirst[b]]] : '';
  if (!line) return [];
  return line.split('\t').map((w, i) => {
    const f = w.split('|'), raw = (f[4] || '').split(',');
    const mi = Math.max(0, raw.findIndex((x) => x[0] === '*'));
    return { i, o: f[0], tr: f[1] || '', g: f[2] || '', gi: parseInt(f[3], 36), ids: raw.map((x) => parseInt(x.replace('*', ''), 36)), mi };
  });
}
/* «mano: poder» (sentido de la palabra en ese número Strong) → «mano, en el sentido de «poder»» */
function ogMeaning(g) {
  const k = g.indexOf(': ');
  return g[0] !== '[' && k > 0 ? g.slice(0, k) + ', en el sentido de «' + g.slice(k + 2) + '»' : g;
}
function ogPanel(v) {
  const t = ogTest(v), box = el('div', 'og');
  box.dataset.v = String(v);
  box.append(el('p', 'og-wait', 'Cargando las palabras en ' + ogLang(v).toLowerCase() + '…'));
  if (t === 'H') ogHebFont();
  Promise.all([ogLex(t), ogBook(chapBook[verseChap[v]])]).then(() => ogFill(box, v), () => {
    box.textContent = '';
    box.append(el('p', 'og-wait', 'No se pudieron cargar las palabras originales. Revisa la conexión y vuelve a intentarlo.'));
  });
  return box;
}
function ogFill(box, v) {
  const t = ogTest(v), r = rowAt(v), s0 = r.text ? r.s : v, e0 = r.text ? r.e : v;
  const ws = el('div', 'og-ws');
  ws.dir = t === 'H' ? 'rtl' : 'ltr'; ws.lang = ogLangAttr(v);
  for (let k = s0; k <= e0; k++) {                       /* si la RV1909 junta versículos, van todos, cada uno con su número */
    if (e0 > s0) ws.append(el('span', 'og-vn', String(verseNo(k))));
    for (const w of ogWords(k)) ws.append(ogCard(w, k, t));
  }
  box.textContent = '';
  box.append(ws, el('p', 'og-hint', (t === 'H' ? 'Debajo de cada palabra va su significado básico, no la traducción del versículo.'
    : 'Debajo de cada palabra va una traducción literal.') + ' Toca una palabra para ver su forma, su significado y dónde más aparece.'));
}
function ogCard(w, k, t) {
  const b = el('button', 'og-w'), o = el('span', 'og-o'), parts = w.o.split('/');
  b.type = 'button'; b.dataset.v = String(k); b.dataset.i = String(w.i);
  if (parts.length > 1 && parts.length === w.ids.length) parts.forEach((p, j) => o.append(j === w.mi ? document.createTextNode(p) : el('span', 'og-af', p)));
  else o.textContent = parts.join('');
  const tr = el('span', 'og-tr', w.tr), g = el('span', 'og-g', w.g);
  tr.dir = 'ltr'; g.dir = 'ltr';                        /* sin esto, en el hebreo (de derecha a izquierda) el apóstrofo de «'elohím» se va al otro lado */
  b.append(o, tr, g);
  b.setAttribute('aria-label', parts.join('') + ', ' + w.tr + ': ' + w.g);
  return b;
}
function ogToggle(btn) {
  const sec = btn.closest('.ls-grp'), v = +btn.dataset.v;
  if (!sec) return;
  const cur = sec.querySelector(':scope > .og');
  if (cur) { cur.remove(); ogOpen.delete(v); btn.setAttribute('aria-expanded', 'false'); return; }
  ogOpen.add(v); btn.setAttribute('aria-expanded', 'true');
  (sec.querySelector(':scope > .lv-stp') || sec.querySelector(':scope > .lv-ntp') || sec.querySelector(':scope > .lv-head')).after(ogPanel(v));   /* después de la nota y los estudios */
}
/* ficha de una palabra: cómo está escrita aquí (partes y gramática) y la palabra de diccionario, con cuántas veces aparece */
function ogShow(v, i) {
  const t = ogTest(v), L = OG.lex[t], w = ogWords(v)[i];
  if (!L || !w) return;
  const id = w.ids[w.mi], en = L.e[id], lang = ogLangAttr(v), dir = t === 'H' ? 'rtl' : 'ltr';
  const labs = String(L.gram[w.gi] || '').slice(2).split(' + '), parts = w.o.split('/');
  const word = $('wdWord');
  word.textContent = parts.join(''); word.lang = lang; word.dir = dir;
  const tr = $('wdTr'); tr.textContent = ''; tr.append(el('i', null, w.tr), ' · ' + refText(v, 0));
  const body = $('wdBody'); body.textContent = '';
  const here = el('p', 'wd-here');
  here.append(t === 'H' ? 'Significado básico: ' : 'Traducción literal aquí: ', el('b', null, w.g));
  body.append(here, el('h3', null, 'Forma'));
  if (parts.length > 1 && parts.length === w.ids.length && labs.length === parts.length) {
    const ul = el('ul', 'wd-parts');
    parts.forEach((p, j) => {
      const li = el('li'), po = el('span', 'wd-po', p), g = el('span', 'wd-pg'), ej = L.e[w.ids[j]];
      po.lang = lang; po.dir = dir;
      g.append(el('b', null, j === w.mi ? (ej ? ogMeaning(ej[2]) : '') : (ej ? ej[2] : '')), el('small', null, labs[j]));
      li.append(po, g); ul.append(li);
    });
    body.append(ul);
  } else body.append(el('p', null, labs.join(' + ')));
  if (!en) { wdOpen(); return; }
  body.append(el('h3', null, 'Palabra de diccionario'));
  const lx = el('p', 'wd-lex'), lm = el('span', 'wd-lemma', en[0]);
  lm.lang = lang; lm.dir = dir;
  lx.append(lm, el('span', 'wd-ltr', en[1]));
  body.append(lx, el('p', null, ogMeaning(en[2]) + (L.pos[en[3]] ? ' · ' + L.pos[en[3]] : '')));
  const base = en[4] >= 0 ? L.base[en[4]] : null;
  if (base) {
    body.append(el('p', null, 'Aparece ' + plural(base[1], 'vez', 'veces') + ' en ' + plural(base[2], 'versículo', 'versículos') + ' · número Strong ' + base[0]));
    const go = el('button', 'btn wd-go', 'Ver dónde aparece'); go.type = 'button';
    go.addEventListener('click', () => { wdClose(); goWord(base[0], id); });
    body.append(go);
  } else body.append(el('p', 'wd-note', 'Es un prefijo o un sufijo: se une a otras palabras y no tiene número Strong propio.'));
  wdOpen();
}
function wdOpen() {
  const d = $('wd'); hideVtip();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  $('wdBody').scrollTop = 0; d.scrollTop = 0;
}
function wdClose() { const d = $('wd'); if (d.close) d.close(); else d.removeAttribute('open'); }
function wireWord() {
  const d = $('wd');
  $('wdX').addEventListener('click', wdClose);
  d.addEventListener('click', (e) => { if (e.target === d) wdClose(); });      /* clic en el fondo */
}

/* ---------- concordancia: versículos donde aparece un número Strong ----------
   «H1121», «h 1121» o «G26» en el cuadro de búsqueda; enlace #palabra=H1121. Se cuentan juntos todos sus sentidos. */
const WD_PAGE = 50;
let wdGen = 0, wdLast = null;
function wordQuery(text) {
  const m = /^\s*([hg])\s*0*(\d{1,4})\s*$/i.exec(String(text || ''));
  return m && +m[2] > 0 ? m[1].toUpperCase() + (+m[2]) : null;
}
function runWord(s, o) {
  const msg = $('jumpMsg');
  msg.textContent = ''; msg.classList.remove('err');
  const keep = pas.word && pas.word.s === s ? pas.label : null;
  pas.blocks = []; pas.search = null; pas.word = { s, id: o.id }; pas.text = s; pas.label = keep || s;
  if (o.clearNav) { nav.stack = []; nav.fwd = []; }
  if ($('jump').value.trim() !== s) $('jump').value = s;
  syncClear();
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
/* el texto con las palabras de los índices js (contadas con OVW) resaltadas; las seguidas van en un solo resaltado */
function markIdx(text, js) {
  const frag = document.createDocumentFragment();
  let last = 0, k = 0, cur = null;
  for (const m of text.matchAll(OVW)) {
    if (js.has(k)) {
      const gap = text.slice(last, m.index);
      if (cur && /^\s+$/.test(gap)) cur.textContent += gap + m[0];
      else { frag.append(gap); cur = el('mark', 'hl', m[0]); frag.append(cur); }
      last = m.index + m[0].length;
    } else cur = null;
    k++;
  }
  frag.append(text.slice(last));
  return frag;
}
/* hl: fila → índices de las palabras que traducen la palabra original (llega después que la lista) */
function hlRow(tx, hl) {
  const k = +tx.dataset.k, js = hl && hl.get(k), text = vtext[k] || '';
  if (!js || !js.size || !text) return;
  tx.textContent = '';
  tx.append(wjNodes(mainVer(), k, [markIdx(text, js)]));
}
function concRow(i, hl) {
  const r = rowAt(i), x = r.text ? r.e - r.s : 0, v = r.text ? r.s : i, full = refText(v, x), bk = chapBook[verseChap[v]];
  const li = el('li', 'sr-row'), a = el('a', 'lv-go');
  a.href = hashFor(v, x); a.dataset.go = full; a.dataset.v = String(v); a.dataset.x = String(x); a.title = 'Estudiar ' + full;
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  ref.append(el('span', 'sr', full + '. '), rv);
  const tx = el('span', 'lv-txt', r.text ? '' : 'La ' + verShort() + ' no tiene texto propio para este versículo.'); tx.dataset.done = '1';
  if (r.text) tx.append(wjNodes(mainVer(), v, [r.text]));
  if (r.text) { tx.dataset.k = String(v); hlRow(tx, hl); }
  a.append(ref, tx); li.append(a);
  return li;
}
function renderWord() {
  const wq = pas.word, s = wq.s, t = s[0], body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  $('resCard').hidden = false; document.body.classList.add('has-res');
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  body.textContent = '';
  ls.cur = null; $('chNav').hidden = true; $('lsMenuBtn').hidden = false;
  title.textContent = s; title.classList.remove('long');
  syncBack(); syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();
  sub.textContent = 'Cargando la concordancia…';
  if (t === 'H') ogHebFont();
  const gen = ++wdGen;
  if (vstate === 'error') vprom = null;
  Promise.all([ogLex(t), ogConc(t), loadVerseText()]).then(() => {
    if (gen !== wdGen || pas.word !== wq) return;
    if (vstate !== 'ready') throw new Error('texto');
    const L = OG.lex[t], bi = L.base.findIndex((x) => x[0] === s);
    if (bi < 0) { sub.textContent = 'Ninguna palabra de ' + (t === 'H' ? 'Antiguo' : 'Nuevo') + ' Testamento tiene el número Strong ' + s + '.'; return; }
    const id = wq.id != null && L.e[wq.id] && L.e[wq.id][4] === bi ? wq.id : L.e.findIndex((x) => x[4] === bi), en = L.e[id], base = L.base[bi];
    title.textContent = '';
    const lm = el('span', 'ls-lemma', en[0]); lm.lang = t === 'G' ? 'grc' : 'he'; lm.dir = t === 'G' ? 'ltr' : 'rtl';
    title.append(lm, ' ', el('span', 'ls-ltr', en[1]));
    pas.label = en[0] + ' · ' + s; syncBack();
    sub.textContent = ogMeaning(en[2]) + ' · Strong ' + s + ' · ' + plural(base[1], 'vez', 'veces') + ' en ' + plural(base[2], 'versículo', 'versículos');
    const vs = [], seen = new Set(), all = []; let acc = 0;
    for (const d of (OG.conc[t][bi] || '').split(',')) {
      if (!d) continue;
      acc += parseInt(d, 36);
      all.push(acc);
      const r = rowAt(acc), k = r.text ? r.s : acc;       /* si la RV1909 junta versículos, el pasaje va una vez */
      if (!seen.has(k)) { seen.add(k); vs.push(acc); }
    }
    wdLast = { s, meaning: en[2].split(':')[0], n: base[1], nv: base[2], nr: vs.length, lang: t === 'H' ? 'hebreo o arameo' : 'griego',
      refs: vs.slice(0, 10).map((i) => { const r = rowAt(i); return r.text ? refText(r.s, r.e - r.s) : refText(i, 0); }) };
    body.append(el('p', 'sr-note', 'Pasajes de la ' + verName() + ' donde el texto ' + (t === 'H' ? 'hebreo (o arameo)' : 'griego') + ' usa esta palabra, en cualquiera de sus formas'
      + (t === 'H' ? ' y con prefijos o sufijos' : '') + '. Va resaltada la traducción de la ' + verShort() + ': se calculó automáticamente y en algunos versículos puede faltar o no ser exacta.'));
    const ul = el('ul', 'sr-list'); body.append(ul);
    let shown = 0, hl = null;
    const more = el('button', 'btn wd-more'); more.type = 'button';
    const page = () => {
      for (const i of vs.slice(shown, shown + WD_PAGE)) ul.append(concRow(i, hl));
      shown = Math.min(vs.length, shown + WD_PAGE);
      more.hidden = shown >= vs.length;
      more.textContent = 'Ver ' + fmt(Math.min(WD_PAGE, vs.length - shown)) + ' más (de ' + fmt(vs.length - shown) + ')';
    };
    more.addEventListener('click', page);
    body.append(more);
    page();
    syncMenuItems();
    const mv = mainVer();                                 /* la palabra resaltada: se pide aparte y, si falla, la lista queda igual */
    ogAlign(t, mv).then((A) => {
      if (gen !== wdGen || pas.word !== wq || mainVer() !== mv) return;
      const line = (A[bi] || '').split(',');
      if (line.length !== all.length) return;              /* archivo de otra edición de los datos: mejor sin resaltar */
      const m = new Map();
      all.forEach((v, n) => {
        if (!line[n]) return;
        const r = rowAt(v), k = r.text ? r.s : v;
        let js = m.get(k);
        if (!js) m.set(k, (js = new Set()));
        for (const x of line[n].split('.')) js.add(parseInt(x, 36));
      });
      hl = m;
      for (const tx of ul.querySelectorAll('.lv-txt[data-k]')) hlRow(tx, hl);
    }).catch(() => {});
    sr.textContent = en[0] + ', ' + ogMeaning(en[2]) + ': ' + plural(vs.length, 'pasaje', 'pasajes') + '.';
  }).catch(() => { if (gen === wdGen) sub.textContent = 'No se pudo cargar la concordancia. Revisa la conexión y vuelve a intentarlo.'; });
}

/* ---------- búsqueda de palabras en la versión que se ve (RV1909 o BES) ----------
   Sin importar acentos ni mayúsculas. Las palabras de 4 letras o más valen también como principio de otra
   («congoj» halla «congojéis»); las de 1 a 3 letras («no», «mi», «luz») solo completas.
   Primero, los versículos que tienen todas las palabras: con la frase tal cual, luego en el mismo orden y luego en
   cualquier orden. Si son pocos o ninguno, siguen los que tienen buena parte de ellas: pesan más las palabras raras
   que «el» o «que», suma tenerlas seguidas, y ahí un plural también halla el singular («pastores» → «pastor»).
   Al tocar un resultado se estudia ese versículo; si se mantiene pulsado, se copia. */
const SR_MAX = 50, SR_MORE = 20, SR_WORDS = 16;
const SR_STOP = new Set('a al ante asi aun como con cual de del e el ella ellos en entre era es esa ese eso esta este esto fue ha han has hay la las le les lo los mas me mi mis muy ni no nos o os para pero por porque pues que se sea ser si sin sobre son soy su sus te ti tu tus u un una uno unos y ya yo'.split(' '));
let vnorm = null, vflat = null, srGen = 0, srLast = null;
function buildSearchIndex() {                           /* una sola vez: el texto sin acentos (misma longitud, para marcar) */
  if (vnorm) return;
  vnorm = vtext.join('\n').normalize('NFC').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().split('\n');
  vflat = vnorm.map((r) => (r ? ' ' + r.replace(/[^a-z0-9]+/g, ' ').trim() + ' ' : ''));
}
const escRe = (w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
function srWords(query) {                               /* las palabras buscadas (sin repetir) y el orden en que se escribieron */
  const words = [], at = new Map(), seq = [];
  for (const raw of String(query).match(/[\p{L}\p{N}]+/gu) || []) {
    const q = normW(raw).replace(/[^a-z0-9]/g, '');
    if (!q) continue;
    if (!at.has(q)) {
      if (words.length >= SR_WORDS) break;
      const alts = [];                                  /* plural → singular («pastores» → «pastore», «pastor») */
      if (q.length >= 5 && q.endsWith('s')) { alts.push(q.slice(0, -1)); if (q.endsWith('es')) alts.push(q.slice(0, -2)); }
      at.set(q, words.length); words.push({ q, raw, short: q.length < 4, alts, wt: 0, df: 0 });
    }
    seq.push(at.get(q));
  }
  return { words, seq };
}
const srHas = (w, hay) => (w.short ? hay.includes(' ' + w.q + ' ') : hay.includes(' ' + w.q));
const srAlt = (w, hay) => w.alts.some((x) => hay.includes(' ' + x + ' '));
const srTok = (w, t, relax) => (w.short ? t === w.q : t.startsWith(w.q) || (relax && w.alts.includes(t)));
function srShape(i, sp, relax) {                        /* frase tal cual, mismo orden y la racha más larga de palabras seguidas */
  const W = sp.words, S = sp.seq, toks = vflat[i].trim().split(' '), n = toks.length, hit = new Int32Array(n);
  let exact = 0, run = 0, runW = 0, k = 0;
  for (let p = 0; p < n; p++) for (let j = 0; j < W.length; j++) if (srTok(W[j], toks[p], relax)) { hit[p] |= 1 << j; if (toks[p] === W[j].q) exact |= 1 << j; }
  for (let p = 0; p < n; p++) {
    if (!hit[p]) continue;
    for (let s0 = 0; s0 < S.length; s0++) {
      let j = 0, w = 0;
      while (s0 + j < S.length && p + j < n && (hit[p + j] >> S[s0 + j]) & 1) { w += W[S[s0 + j]].wt; j++; }
      if (j > run || (j === run && w > runW)) { run = j; runW = w; }
    }
  }
  for (let p = 0; p < n && k < S.length; p++) if ((hit[p] >> S[k]) & 1) k++;
  return { phrase: run === S.length, inOrder: k === S.length, run, runW, exact: bits(exact) };
}
function bits(m) { let c = 0; while (m) { m &= m - 1; c++; } return c; }
function searchVerses(query) {
  buildSearchIndex();
  const sp = srWords(query), W = sp.words, U = W.length, ALL = (1 << U) - 1;
  const r = { words: W, full: [], part: [], missing: [], len: sp.seq.length };
  if (!U) return r;
  const cand = [];                                      /* de tres en tres: versículo, palabras exactas, palabras con plurales */
  for (let i = 0; i < TOTAL; i++) {
    const hay = vflat[i]; if (!hay) continue;
    let sm = 0, rm = 0;
    for (let k = 0; k < U; k++) { if (srHas(W[k], hay)) sm |= 1 << k; else if (W[k].alts.length && srAlt(W[k], hay)) rm |= 1 << k; }
    rm |= sm;
    if (!rm) continue;
    for (let k = 0; k < U; k++) if ((rm >> k) & 1) W[k].df++;
    cand.push(i, sm, rm);
  }
  let totalW = 0, found = 0;
  for (const w of W) if (w.df) { w.wt = Math.log((TOTAL + 1) / (w.df + 1)); totalW += w.wt; found++; } else r.missing.push(w.raw);
  const one = U === 1 && sp.seq.length === 1;
  for (let c = 0; c < cand.length; c += 3) {
    if (cand[c + 1] !== ALL) continue;
    const i = cand[c];
    if (one) { r.full.push({ i, tier: 3, exact: vflat[i].includes(' ' + W[0].q + ' ') ? 1 : 0 }); continue; }
    const f = srShape(i, sp, false);
    r.full.push({ i, tier: f.phrase ? 3 : f.inOrder ? 2 : 1, exact: f.exact });
  }
  r.full.sort((a, b) => b.tier - a.tier || b.exact - a.exact || a.i - b.i);
  if (r.full.length && (r.full.length >= 10 || U < 3)) return r;
  const minHits = found >= 3 ? 2 : 1;
  for (let c = 0; c < cand.length; c += 3) {
    if (cand[c + 1] === ALL) continue;
    const i = cand[c], rm = cand[c + 2], hits = bits(rm);
    let base = 0;
    for (let k = 0; k < U; k++) if ((rm >> k) & 1) base += W[k].wt;
    if (hits < minHits || base < totalW / 2) continue;
    const f = srShape(i, sp, true);
    r.part.push({ i, hits, score: base + (f.run >= 2 ? f.runW / 2 : 0) });
  }
  r.part.sort((a, b) => b.score - a.score || b.hits - a.hits || a.i - b.i);
  return r;
}
function markWords(orig, norm, words, relax) {          /* resalta las palabras buscadas (no «de», «la», «que»…, salvo que no haya otras) */
  let ws = words.filter((w) => w.df && !SR_STOP.has(w.q));
  if (!ws.length) ws = words.filter((w) => w.df);
  if (!ws.length || orig.length !== norm.length) return [orig];
  const pats = [];
  for (const w of ws) {
    pats.push(escRe(w.q) + (w.short ? '(?![a-z0-9])' : '[a-z0-9]*'));
    if (relax) for (const x of w.alts) pats.push(escRe(x) + '(?![a-z0-9])');
  }
  const re = new RegExp('(^|[^a-z0-9])(?:' + pats.join('|') + ')', 'g'), out = [];
  let last = 0, m;
  while ((m = re.exec(norm))) { const a = m.index + m[1].length, z = m.index + m[0].length; out.push(orig.slice(last, a), el('mark', 'hl', orig.slice(a, z))); last = z; }
  out.push(orig.slice(last));
  return out;
}
function searchRow(i, words, relax) {
  const e = rowAt(i).e, x = e - i, full = refText(i, x), bk = chapBook[verseChap[i]];
  const li = el('li', 'sr-row'), a = el('a', 'lv-go');
  a.href = hashFor(i, x); a.dataset.go = full; a.dataset.v = String(i); a.dataset.x = String(x); a.title = 'Estudiar ' + full;
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  ref.append(el('span', 'sr', full + '. '), rv);
  const t = el('span', 'lv-txt');
  t.append(wjNodes(mainVer(), i, markWords(vtext[i].normalize('NFC'), vnorm[i], words, relax))); t.dataset.done = '1';
  a.append(ref, t); li.append(a);
  return li;
}
function runSearch(query, o) {
  const msg = $('jumpMsg');
  msg.textContent = ''; msg.classList.remove('err');
  pas.blocks = []; pas.search = query; pas.text = '«' + query + '»'; pas.word = null; pas.label = null;
  if (o.clearNav) { nav.stack = []; nav.fwd = []; }
  if ($('jump').value.trim() !== query) $('jump').value = query;
  syncClear();
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
function renderSearch() {
  const q = pas.search, body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  $('resCard').hidden = false; document.body.classList.add('has-res');
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  body.textContent = '';
  ls.cur = null; $('chNav').hidden = true; $('lsMenuBtn').hidden = false; srLast = null;
  title.textContent = '«' + q + '»'; title.classList.toggle('long', q.length > 30);
  syncBack(); syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();
  const gen = ++srGen;
  const show = () => {
    if (gen !== srGen || pas.search !== q) return;
    if (vstate !== 'ready') { sub.textContent = 'No se pudo cargar el texto para buscar. Revisa la conexión y vuelve a intentarlo.'; vprom = null; return; }
    const r = searchVerses(q), n = r.full.length, m = r.part.length, many = r.len > 1;
    srLast = { q, total: n || m, some: !n, refs: (n ? r.full : r.part).slice(0, 10).map((it) => refText(it.i, rowAt(it.i).e - it.i)) };
    const top = many ? ' · se ven los ' + SR_MAX + ' más parecidos' : ' · se ven los primeros ' + SR_MAX;
    if (n) sub.textContent = plural(n, 'versículo', 'versículos') + ' con esas palabras' + (m ? ' · abajo, otros con algunas' : n > SR_MAX ? top : '');
    else if (m) sub.textContent = (many ? 'Ninguno las tiene todas · ' + plural(m, 'versículo tiene', 'versículos tienen') + ' algunas'
      : plural(m, 'versículo', 'versículos') + ' con palabras parecidas') + (m > SR_MAX ? top : '');
    else sub.textContent = 'Ningún versículo tiene esas palabras.';
    if (r.missing.length && (n || m)) body.append(el('p', 'sr-note', (r.missing.length > 1 ? 'No aparecen' : 'No aparece') + ' en la ' + verName() + ': ' + r.missing.map((w) => '«' + w + '»').join(', ') + '.'));
    if (n) { const ul = el('ul', 'sr-list'); for (const it of r.full.slice(0, SR_MAX)) ul.append(searchRow(it.i, r.words, false)); body.append(ul); }
    if (m) {
      if (n) body.append(el('p', 'sr-tier', 'Otros con algunas de las palabras'));
      const ul = el('ul', 'sr-list'); for (const it of r.part.slice(0, n ? SR_MORE : SR_MAX)) ul.append(searchRow(it.i, r.words, true)); body.append(ul);
    }
    const note = !n ? 'Se busca en la ' + verName() + (mainVer() === 'rv' ? ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras. También puedes elegir la Biblia en Español Sencillo con el botón de la versión, arriba.'
      : ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras. También puedes buscar en la Reina-Valera 1909 (con el botón de la versión, arriba).')
      : !m && n > SR_MAX ? 'Hay ' + fmt(n - SR_MAX) + ' más; agrega otra palabra para precisar.' : '';
    if (note) body.append(el('p', 'sr-note', note));
    sr.textContent = '«' + q + '»: ' + (n ? plural(n, 'versículo', 'versículos') + ' con esas palabras' : m ? plural(m, 'versículo', 'versículos') + ' con algunas' : 'ningún versículo') + '.';
  };
  if (vstate === 'error') vprom = null;
  if (vstate === 'ready') show();
  else { sub.textContent = 'Cargando el texto para buscar…'; loadVerseText().then(show); }
}

/* texto plano de un pasaje para copiar (hasta 8 filas o 700 caracteres, como en la ventana) */
function passageText(v, x) {
  const e = Math.min(TOTAL - 1, v + x);
  const parts = []; let used = 0, i = rowAt(v).s;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
    const t = vtext[i];
    if (t) {
      if (parts.length && (parts.length >= 8 || used + t.length > 700)) { parts.push('[…]'); break; }
      parts.push((x > 0 || i !== v || j - 1 !== v ? '[' + rowLabel(i, j - 1, verseChap[v]) + '] ' : '') + t);
      used += t.length;
    }
    i = j;
  }
  return parts.join(' ');
}
function listAsText() {
  const cur = ls.cur, minV = minVotes();
  const out = [(cur.mode === 'pasajes' ? pasLabel(cur.blocks) : chapLabel(cur.c)) + ' · referencias cruzadas con ' + (minV === 1 ? '1 voto' : minV + ' votos') + ' o más'
    + (ls.book !== 'all' ? ' · solo ' + bookLabel(ls.book) : '') + (kindsFilterText() ? ' · ' + kindsFilterText() : ''), ''];
  const verse = (v, arr) => {
    const r = rowAt(v);
    out.push(refText(v, 0) + (r.text ? ' — ' + r.text : ''));
    if (!arr || !arr.length) out.push('  (sin conexiones con estos filtros)');
    else for (const it of arr) {
      const c = tipState === 'ready' ? KBY[it.k || 0].name.toLowerCase() : '';
      out.push('  • ' + refText(it.ov, it.ox) + ' (' + it.votes + (it.votes === 1 ? ' voto' : ' votos') + (it.mx > 0 ? '; abarca ' + refText(it.mv, it.mx) : '')
        + (c ? '; ' + c : '') + '): ' + passageText(it.ov, it.ox));
    }
    out.push('');
  };
  if (cur.mode === 'pasajes') { for (const b of cur.blocks) for (let v = b.v0; v <= b.v1; v++) verse(v, cur.groups.get(v)); }
  else for (const mv of cur.keys) verse(mv, cur.groups.get(mv));
  out.push('Texto: ' + verName() + ' (dominio público). Conexiones: OpenBible.info (CC BY). Clasificación (cita, paralelo, eco verbal o temática): cálculo automático sobre la RV1909; ver «Fuentes y método».');
  return out.join('\n');
}
async function copyText(t) {
  try { if (navigator.clipboard && navigator.clipboard.writeText) { await navigator.clipboard.writeText(t); return true; } } catch (_) { /* se prueba el otro método */ }
  try {
    const ta = document.createElement('textarea');
    ta.value = t; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
    document.body.append(ta); ta.select();
    const ok = document.execCommand('copy'); ta.remove(); return ok;
  } catch (_) { return false; }
}
let copyTimer = 0;
async function onCopy() {
  if (rd.on) {
    if (vstate !== 'ready' || !$('listBody').querySelector('.rd-v')) return;
    const t = rdAsText(), fb = $('lsFallback');
    fb.hidden = true;
    if (await copyText(t)) { toast('Texto copiado'); sr.textContent = 'Texto copiado.'; }
    else { fb.value = t; fb.hidden = false; fb.focus(); fb.select(); fb.scrollTop = 0; $('lsMsg').textContent = 'No se pudo copiar automáticamente: el texto quedó seleccionado aquí abajo; cópialo con Ctrl+C (o Cmd+C).'; }
    return;
  }
  if (!ls.cur || !ls.cur.items.length || vstate !== 'ready') return;
  const t = listAsText(), fb = $('lsFallback');
  fb.hidden = true;
  if (await copyText(t)) {
    const m = $('lsMsg'); m.textContent = 'Lista copiada ✓'; sr.textContent = 'Lista copiada.';
    clearTimeout(copyTimer); copyTimer = setTimeout(() => { if (m.textContent === 'Lista copiada ✓') m.textContent = ''; }, 2500);
  } else {
    fb.value = t; fb.hidden = false; fb.focus(); fb.select(); fb.scrollTop = 0;
    $('lsMsg').textContent = 'No se pudo copiar automáticamente: el texto quedó seleccionado aquí abajo; cópialo con Ctrl+C (o Cmd+C).';
  }
}
let toastTimer = 0;
function toast(msg) {
  const t = $('toast'); t.textContent = msg; t.hidden = false; t.classList.toggle('long', msg.length > 42);
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, msg.length > 42 ? 4000 : 2000);
}
function copyPassage(a) {
  const v = +a.dataset.v, x = a.classList.contains('lv-go') || a.classList.contains('cite') ? (+a.dataset.x || 0) : 0, ref = refText(v, x);
  if (vstate !== 'ready') { toast('Espera: el texto aún se está cargando.'); return; }
  copyText(ref + ' — ' + passageText(v, x) + ' (' + verShort() + ')').then((ok) => {
    toast(ok ? 'Copiado: ' + ref : 'No se pudo copiar ' + ref + '.');
    if (ok) sr.textContent = 'Copiado: ' + ref + '.';
  });
}
/* ---------- ver el capítulo completo desde un versículo ----------
   Solo si lo consultado está dentro de un capítulo y no es el capítulo entero. «←» regresa al versículo. */
function wholeChapterOf() {
  const bl = pas.blocks;
  if (pas.search != null || pas.word || !bl.length) return -1;
  const c = verseChap[bl[0].v0];
  if (!bl.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c)) return -1;
  if (bl.length === 1 && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1) return -1;
  return c;
}
const chapterName = (c) => (BOOKS[chapBook[c]][4] === 1 ? BOOKS[chapBook[c]][0] : chapLabel(c));   /* «Judas», no «Judas 1» */
function openWholeChapter() {
  const c = wholeChapterOf();
  if (c < 0) return;
  const v = pas.blocks[0].v0;
  goTo(chapterName(c));
  requestAnimationFrame(() => {                         /* se queda en el versículo de donde se vino, marcado un momento */
    if (rd.on) {
      const sp = $('listBody').querySelector('.rd-v[data-v="' + v + '"]');
      if (!sp) return;
      window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - 72));
      sp.classList.add('flash'); setTimeout(() => sp.classList.remove('flash'), 1900);
      return;
    }
    const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
    if (!g) return;
    window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - RUNH));
    g.classList.add('flash'); setTimeout(() => g.classList.remove('flash'), 1900);
  });
}
/* qué opciones del menú ⋮ aplican: en la búsqueda de palabras, solo «Compartir» */
function syncMenuItems() {
  const words = pas.search != null || !!pas.word, c = wholeChapterOf();
  for (const id of ['lsClose', 'lsOpen', 'lsCopy', 'lsView']) $(id).hidden = words;
  if (words) $('lsFull').hidden = true;
  const ch = $('lsChap');
  ch.hidden = c < 0;
  if (c >= 0) ch.querySelector('span').textContent = (rd.on ? 'Leer ' : 'Ver ') + chapterName(c) + ' completo';
  $('lsCopy').querySelector('span').textContent = rd.on ? 'Copiar el texto' : 'Copiar lista';
  if (rd.on) { for (const id of ['lsClose', 'lsOpen', 'lsView', 'lsFull']) $(id).hidden = true; $('lsCopy').hidden = false; }
  $('lsStAdd').hidden = words || !pas.blocks.length;
  $('lsProj').hidden = words || !pas.blocks.length;
  $('lsMz').hidden = words || pas.blocks.length !== 1 || pas.blocks[0].v1 - pas.blocks[0].v0 >= MZ_MAXV;   /* un versículo o un pasaje corto */
  const due = mzLoad().filter((it) => mzDue(it)).length, mn = $('lsMzN');
  mn.hidden = !due; mn.textContent = due ? fmt(due) : '';
  $('lsMzList').setAttribute('aria-label', 'Mis versículos de memoria' + (due ? ', ' + fmt(due) + ' para repasar hoy' : ''));
  $('mnPas').textContent = words ? 'Esta búsqueda' : 'Este pasaje';
  if (!words && !rd.on) {                                /* contraer o expandir: solo lo que cambia algo */
    const gs = [...$('listBody').querySelectorAll('.ls-grp')], closed = gs.filter((g) => g.classList.contains('closed')).length;
    $('lsClose').hidden = gs.length < 2 || closed === gs.length;
    $('lsOpen').hidden = gs.length < 2 || closed === 0;
  }
  $('mnView').hidden = ['lsClose', 'lsOpen', 'lsView', 'lsFull'].every((id) => $(id).hidden);
}

/* ---------- compartir: el pasaje, su texto, las conexiones más votadas y el enlace ----------
   Abre el menú de compartir del teléfono (WhatsApp, Mensajes, correo…). Sin ese menú, copia el mensaje.
   Texto sin formato (sin *negritas*), para que se vea bien en cualquier app. */
const SITE = 'https://versoconverso.github.io/Conexiones-de-la-Biblia/';
function shareMessage() {
  if (pas.word) {
    const w = wdLast && wdLast.s === pas.word.s ? wdLast : null, out = [pas.label || pas.word.s];
    if (w) {
      out[0] += ' — «' + w.meaning + '» (Strong ' + w.s + '): ' + plural(w.n, 'vez', 'veces') + ' en ' + plural(w.nv, 'versículo', 'versículos') + ' del texto ' + w.lang + '.';
      out.push(w.refs.join(' · ') + (w.nr > w.refs.length ? ' y ' + fmt(w.nr - w.refs.length) + ' más' : ''));
    }
    out.push('', SITE + curHash());
    return out.join('\n');
  }
  if (pas.search != null) {
    const s = srLast && srLast.q === pas.search ? srLast : null, out = ['«' + pas.search + '»'];
    if (s && s.total) {
      out[0] += ' — ' + plural(s.total, 'versículo', 'versículos') + (s.some ? ' con algunas de esas palabras' : '') + ' en la ' + verName() + ':';
      out.push(s.refs.join(' · ') + (s.total > s.refs.length ? ' y ' + fmt(s.total - s.refs.length) + ' más' : ''));
    }
    out.push('', SITE + curHash());
    return out.join('\n');
  }
  const cur = ls.cur;
  if (!cur) return '';
  const out = [pasLabel(pas.blocks) + ' (' + verShort() + ')'];
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  if (nv <= 3 && vstate === 'ready') {
    for (const b of pas.blocks) out.push(passageText(b.v0, b.v1 - b.v0));
    if (verPref === 'ambas' && VT.bes) { out.push('', pasLabel(pas.blocks) + ' (BES)'); for (const b of pas.blocks) out.push(besText(b.v0, b.v1 - b.v0)); }
  }
  const seen = new Set(), refs = [];
  for (const it of cur.items.slice().sort(byVotes)) { const t = refText(it.ov, it.ox); if (!seen.has(t)) { seen.add(t); refs.push(t); } }
  if (refs.length) out.push('', 'Conexiones: ' + refs.slice(0, 10).join(' · ') + (refs.length > 10 ? ' y ' + fmt(refs.length - 10) + ' más' : ''));
  out.push('', SITE + curHash());
  return out.join('\n');
}
async function sharePassage() {
  const text = shareMessage();
  if (!text) return;
  const data = { title: (pas.word ? pas.label || pas.word.s : pas.search != null ? '«' + pas.search + '»' : pasLabel(pas.blocks)) + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* se llama en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }   /* cerró el menú sin elegir: nada que hacer */
  }
  const ok = await copyText(text);                      /* computadora sin menú de compartir, o dentro de un marco */
  toast(ok ? 'Mensaje copiado: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}

/* ---------- búsquedas recientes: las últimas 8, guardadas en este teléfono ---------- */
const RECENT_KEY = 'conexiones-biblia-recientes', RECENT_MAX = 8;
let recentMem = null;
function recentList() {
  if (!recentMem) {
    let a = [];
    try { a = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]'); } catch (_) { a = []; }
    recentMem = Array.isArray(a) ? a.filter((x) => typeof x === 'string' && x).slice(0, RECENT_MAX) : [];
  }
  return recentMem;
}
function saveRecent(list) {
  recentMem = list.slice(0, RECENT_MAX);
  try { localStorage.setItem(RECENT_KEY, JSON.stringify(recentMem)); } catch (_) { /* sin memoria: valen mientras la página esté abierta */ }
}
const addRecent = (t) => { if (t) saveRecent([t].concat(recentList().filter((x) => x !== t))); };
function renderRecent() {
  const box = $('recent'), list = recentList();
  box.textContent = '';
  const head = el('div', 'rc-head'), clr = el('button', 'linkbtn', 'Borrar todas');
  clr.type = 'button'; clr.dataset.rc = 'all';
  head.append(el('span', null, 'Búsquedas recientes'), clr);
  box.append(head);
  for (const t of list) {
    const row = el('div', 'rc-item'), go = el('button', 'rc-go', t), x = el('button', 'rc-x', '×');
    go.type = 'button'; x.type = 'button'; go.dataset.t = t; x.dataset.t = t; x.dataset.rc = 'del';
    x.title = 'Quitar'; x.setAttribute('aria-label', 'Quitar «' + t + '» de las recientes');
    row.append(go, x); box.append(row);
  }
}
function showRecent(on) {
  const box = $('recent'), want = !!on && ready && !$('jump').value && recentList().length > 0;
  if (want) renderRecent();
  box.hidden = !want;
}
function wireRecent() {
  const jump = $('jump'), box = $('recent');
  jump.addEventListener('focus', () => showRecent(true));
  jump.addEventListener('click', () => showRecent(true));
  jump.addEventListener('blur', () => setTimeout(() => { if (!box.contains(document.activeElement) && document.activeElement !== jump) showRecent(false); }, 120));
  jump.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown' && !box.hidden) { e.preventDefault(); const f = box.querySelector('.rc-go'); if (f) f.focus(); }
    else if (e.key === 'Escape' && !box.hidden) showRecent(false);
  });
  box.addEventListener('mousedown', (e) => { if (e.target.closest('button')) e.preventDefault(); });   /* que el cuadro no pierda el cursor */
  box.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.rc === 'all') { saveRecent([]); showRecent(false); jump.focus(); return; }
    if (b.dataset.rc === 'del') { saveRecent(recentList().filter((x) => x !== b.dataset.t)); showRecent(true); jump.focus(); return; }
    showRecent(false);
    if (runPassages(b.dataset.t, { clearNav: true })) { addRecent(pas.text); jump.blur(); qClose(); }
  });
  box.addEventListener('keydown', (e) => {
    const items = [...box.querySelectorAll('.rc-go')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      const j = i + (e.key === 'ArrowDown' ? 1 : -1);
      if (j < 0) jump.focus(); else if (j < items.length) items[j].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); showRecent(false); jump.focus(); }
  });
  box.addEventListener('focusout', () => setTimeout(() => { if (!box.contains(document.activeElement) && document.activeElement !== jump) showRecent(false); }, 120));
  document.addEventListener('click', (e) => {          /* clic fuera las oculta (un botón ya redibujado no cuenta como «fuera») */
    const t = e.target;
    if (!box.hidden && t.isConnected && !(t.closest && t.closest('.jumpbox'))) showRecent(false);
  });
}

/* ---------- versión nueva: tres consejos la primera vez que se abre ----------
   Al publicar una versión con novedades, cambia id (fecha) y, si hace falta, los consejos. */
const NOVEDADES = {
  version: 80, fecha: '4 de diciembre de 2026',         /* sube de uno en uno con cada versión publicada */
  consejos: [
    ['Tu cuenta:', ' arriba, junto a «Aa», inicia sesión con Google y tendrás tus notas, estudios, versículos de memoria y ajustes en todos tus dispositivos.'],
    ['Enlaces cortos:', ' con la sesión iniciada, un versículo de memoria o un estudio se comparte con un enlace corto.'],
    ['Abre más rápido:', ' baja primero solo el libro que vas a leer; el resto de la Biblia y las conexiones llegan después.']
  ]
};
const SEEN_KEY = 'conexiones-biblia-version';
function showNews() {
  let seen = null;
  try { seen = localStorage.getItem(SEEN_KEY); } catch (_) { /* sin memoria: se muestra cada vez */ }
  const sv = /^\d+$/.test(seen || '') ? +seen : 0;     /* hasta la 67 se guardaba una fecha («2026-12-02.1»): cuenta como anterior */
  try { if (sv < NOVEDADES.version) localStorage.setItem(SEEN_KEY, String(NOVEDADES.version)); } catch (_) { /* ídem */ }
  if (seen && sv >= NOVEDADES.version) return;          /* ya se vio esta versión (o una más nueva) */
  $('newsDate').textContent = 'Versión ' + NOVEDADES.version + ' · ' + NOVEDADES.fecha + ' · tres consejos:';
  const ol = $('newsTips');
  ol.textContent = '';
  for (const [b, t, alt] of NOVEDADES.consejos) { const li = el('li'); li.append(el('b', null, b), alt && !TTS_OK ? alt : t); ol.append(li); }   /* alt: donde no hay voces */
  const close = () => { $('news').hidden = true; };
  $('newsOk').addEventListener('click', close);
  $('newsX').addEventListener('click', close);
  $('news').hidden = false;
}

/* ---------- escuchar: la voz del propio teléfono o computadora (síntesis de voz del navegador) ----------
   Lee lo que se ve en la lista, en orden: el versículo estudiado (con «Las dos», en ambas versiones) y sus conexiones,
   o los resultados de una búsqueda o de un número Strong. Antes de cada pasaje dice su cita completa. No lee las
   conexiones de los versículos contraídos: con «Contraer todo» se escuchan solo los versículos estudiados.
   Cada pasaje se dice en frases de hasta 160 letras: así la pausa funciona igual en todos los navegadores
   (se corta la frase y al seguir se repite) y Chrome no corta las voces por internet, que paran a los 15 segundos. */
const TTS_OK = (() => { try { return !!window.speechSynthesis && typeof window.SpeechSynthesisUtterance === 'function'; } catch (_) { return false; } })();
/* velocidades: «1×» es 0.8 de la velocidad del navegador, que para leer la Biblia se oye apresurada (0.5× es 0.4) */
const TTS_SPEEDS = [[0.5, 'muy lenta'], [0.75, 'lenta'], [1, 'normal'], [1.25, 'rápida'], [1.5, 'muy rápida']], TTS_BASE = 0.8;
const TTS_RATE_KEY = 'conexiones-biblia-velocidad', TTS_VOICE_KEY = 'conexiones-biblia-voz';
const ttsSpeedName = (r) => (TTS_SPEEDS.find(([x]) => x === r) || [0, ''])[1];
const TTS = { state: 'off', cur: null, k: 0, gen: 0, page: '', rate: 1, voice: null, ok: false, dog: 0, wake: null, timer: 0, tmin: 0, tick: 0 };
/* temporizador: la voz se detiene al cumplirse, al terminar el versículo que lee (en pausa, se detiene ahí mismo) */
const TTS_TIMERS = [0, 15, 30, 45, 60];
function ttsTimerSet(min) {
  clearInterval(TTS.tick); TTS.tick = 0;
  TTS.tmin = min; TTS.timer = min ? Date.now() + min * 60000 : 0;
  if (min) TTS.tick = setInterval(ttsTimerTick, 15000);
  ttsUi();
}
const ttsTimerLeft = () => Math.max(0, Math.ceil((TTS.timer - Date.now()) / 60000));
const ttsTimerDue = () => !!TTS.timer && Date.now() >= TTS.timer;
function ttsTimerTick() {
  if (!TTS.timer) return;
  if (ttsTimerDue() && TTS.state === 'pause') { ttsStop(); toast('Se cumplió el temporizador.'); return; }
  ttsUi();
}
const ICON_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M8 5.5v13l10.5-6.5z"/></svg>';
const ICON_PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M7 5.5h3.5v13H7zM13.5 5.5H17v13h-3.5z"/></svg>';
/* «1 Juan» → «Primera de Juan»; «2 Reyes» → «Segundo de Reyes»; «Salmos 23» → «Salmo 23» */
function ttsBook(b) {
  const n = BOOKS[b][0], m = /^([123]) (.+)$/.exec(n);
  if (!m) return n === 'Salmos' ? 'Salmo' : n;
  return (/^(Samuel|Reyes|Crónicas)$/.test(m[2]) ? ['', 'Primero', 'Segundo'] : ['', 'Primera', 'Segunda', 'Tercera'])[+m[1]] + ' de ' + m[2];
}
/* la cita como se dice: «Mateo 24, versículo 12», «Santiago 4, versículos 1 al 4», «Judas, versículo 3» */
function ttsRef(v, x) {
  const c = verseChap[v], b = chapBook[c], e = Math.min(TOTAL - 1, v + x), c2 = verseChap[e];
  const s = ttsBook(b) + (BOOKS[b][4] === 1 ? '' : ' ' + chapNum[c]) + ', ';
  if (e === v) return s + 'versículo ' + verseNo(v);
  if (c2 === c) return s + 'versículos ' + verseNo(v) + (e === v + 1 ? ' y ' : ' al ') + verseNo(e);
  return s + 'versículo ' + verseNo(v) + ', al capítulo ' + chapNum[c2] + ', versículo ' + verseNo(e);
}
/* el texto de una fila, igual que se ve (hasta 8 versículos o 700 letras) */
function ttsRowText(v, x) {
  const e = Math.min(TOTAL - 1, v + x), out = [];
  let i = rowAt(v).s, shown = 0, used = 0;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
    const t = vtext[i];
    if (t) { if (shown && (shown >= 8 || used + t.length > 700)) break; out.push(t); used += t.length; shown++; }
    i = j;
  }
  return out.join(' ');
}
function ttsCut(t, re) {                                /* corta después de cada signo, sin perderlo */
  const out = []; let last = 0, m; re.lastIndex = 0;
  while ((m = re.exec(t))) { out.push(t.slice(last, m.index + m[0].length).trim()); last = m.index + m[0].length; }
  out.push(t.slice(last).trim());
  return out.filter(Boolean);
}
function ttsChunks(t, max = 160) {
  const out = []; let cur = '';
  const add = (p) => { if (cur && cur.length + 1 + p.length > max) { out.push(cur); cur = ''; } cur = cur ? cur + ' ' + p : p; };
  for (const f of ttsCut(t, /[.;:?!][»”’"]*\s+/g)) {
    if (f.length <= max) { add(f); continue; }
    for (const p of ttsCut(f, /,\s+/g)) {                /* frase muy larga: por comas y, si hace falta, por palabras */
      if (p.length <= max) { add(p); continue; }
      let w = '';
      for (const x of p.split(' ')) { if (w && w.length + 1 + x.length > max) { add(w); w = ''; } w = w ? w + ' ' + x : x; }
      if (w) add(w);
    }
  }
  if (cur) out.push(cur);
  return out;
}
/* lo que se puede leer, en el orden de la pantalla (sin las conexiones de los versículos contraídos) */
function ttsItems() {
  const out = [];
  if (rd.on) {                                          /* Lectura: cada versículo (o fila de la RV1909), en el orden en que se ve */
    for (const e of $('listBody').querySelectorAll('.rd-v[data-v]')) out.push({ e, own: false, rd: true, key: 'v:' + e.dataset.ver + ':' + e.dataset.v });
    return out;
  }
  for (const e of $('listBody').querySelectorAll('.ls-vt[data-v], a.lv-go[data-v]')) {
    if (e.closest('.ls-grp.closed > .ls-box')) continue;
    const own = e.classList.contains('ls-vt'), g = e.closest('.ls-grp');
    out.push({ e, own, key: (own ? 'o:' : 'r:') + e.dataset.v + ':' + (e.dataset.x || '') + ':' + (e.dataset.mv || '') + ':' + (g ? g.dataset.v : '') });
  }
  return out;
}
function ttsParts(it) {
  if (it.rd) {                                          /* Lectura: la cita solo donde la marca la página (al empezar un pasaje o un capítulo) */
    const v = +it.e.dataset.v, x = +it.e.dataset.e - v, T = txOf(it.e.dataset.ver) || vtext || [], tx = T[v] || '';
    const say = it.say != null ? it.say : it.e.dataset.say, parts = say ? [say + '.'] : [];
    if (/[\p{L}\p{N}]/u.test(tx)) parts.push(...ttsChunks(tx)); else return null;
    const bk = chapBook[verseChap[v]], full = refText(v, x);
    return { parts, short: BOOKS[bk][1] + ' ' + full.slice(BOOKS[bk][0].length + 1) };
  }
  const v = +it.e.dataset.v;
  let s0, x, txt;
  if (it.own) {
    const r = rowAt(v); if (!r.text) return null;
    s0 = r.s; x = r.e - r.s; txt = [r.text];
    if (verPref === 'ambas' && VT.bes && it.e.classList.contains('lv-vt')) {     /* «Las dos»: también la BES */
      const b = []; for (let i = r.s; i <= r.e; i++) if (VT.bes[i]) b.push(VT.bes[i]);
      txt = ['Reina-Valera: ' + r.text, 'Español Sencillo: ' + b.join(' ')];
    }
  } else { s0 = v; x = +it.e.dataset.x || 0; txt = [ttsRowText(v, x)]; }
  const parts = [ttsRef(s0, x) + '.'];
  for (const t of txt) if (/[\p{L}\p{N}]/u.test(t.replace(/^(Reina-Valera|Español Sencillo): /, ''))) parts.push(...ttsChunks(t));
  if (parts.length < 2) return null;                    /* sin texto en esta versión: se salta */
  const bk = chapBook[verseChap[s0]], full = refText(s0, x);
  return { parts, short: BOOKS[bk][1] + ' ' + full.slice(BOOKS[bk][0].length + 1) };
}
const ttsPageKey = () => (pas.word ? 'w' + pas.word.s : pas.search != null ? 's' + pas.search : 'p' + pas.blocks.map((b) => b.v0 + '-' + b.v1).join(','))
  + '|' + verPref + '|' + (ls.cur ? ls.cur.view : '') + '|' + (rd.on ? 'L' : 'E');
function ttsVoices() {
  let vs = [];
  try { vs = speechSynthesis.getVoices() || []; } catch (_) { /* sin voces */ }
  const rank = (v) => {                                 /* primero de México, luego de Estados Unidos o Latinoamérica, al final de España */
    const l = String(v.lang || '').replace('_', '-').toLowerCase();
    return (l === 'es-mx' ? 0 : l === 'es-us' || l === 'es-419' ? 1 : l === 'es-es' ? 3 : 2) * 2 + (v.localService === false ? 1 : 0);
  };
  return [...vs].filter((v) => /^es([-_]|$)/i.test(v.lang || '')).sort((a, b) => rank(a) - rank(b) || String(a.name).localeCompare(String(b.name)));
}
function ttsPickVoice() {
  const vs = ttsVoices(); let saved = '';
  try { saved = localStorage.getItem(TTS_VOICE_KEY) || ''; } catch (_) { /* sin memoria */ }
  TTS.voice = vs.find((v) => v.voiceURI === saved) || vs[0] || null;
  $('ttsVbox').hidden = vs.length < 2;
  return vs;
}
const TTS_LANGS = { mx: 'México', us: 'Estados Unidos', es: 'España', ar: 'Argentina', co: 'Colombia', cl: 'Chile', pe: 'Perú', ve: 'Venezuela', 419: 'Latinoamérica' };
const ttsLangName = (l) => { const r = String(l || '').split(/[-_]/)[1]; return (r && TTS_LANGS[r.toLowerCase()]) || l || 'Español'; };
function ttsUi() {
  const on = TTS.state !== 'off', play = TTS.state === 'play';
  $('tts').hidden = !on; document.body.classList.toggle('tts-on', on);
  const lb = $('lsListen'), t = on ? 'Dejar de escuchar' : 'Escuchar en voz alta';
  lb.setAttribute('aria-pressed', String(on)); lb.setAttribute('aria-label', t); lb.title = t;
  const t2 = on ? t : 'Escuchar desde aquí';
  $('rdListen').setAttribute('aria-pressed', String(on)); $('rdListen').setAttribute('aria-label', t2); $('rdListen').title = t2;
  const left = TTS.timer ? ttsTimerLeft() : 0, tm = !TTS.timer ? '' : left > 0 ? ' · ' + left + ' min' : ' · último versículo';
  $('ttsState').textContent = (play ? 'Leyendo' : 'En pausa') + tm;
  $('ttsWhere').title = 'Ver lo que se está leyendo' + (TTS.timer ? (left > 0 ? '. Se detiene en ' + left + (left === 1 ? ' minuto' : ' minutos') : '. Se detiene al terminar este versículo') : '');
  const pb = $('ttsPlay'), pt = play ? 'Pausa' : 'Seguir';
  pb.innerHTML = play ? ICON_PAUSE : ICON_PLAY; pb.setAttribute('aria-label', pt); pb.title = pt;
  const rb = $('ttsRate');
  rb.textContent = TTS.rate + '×'; rb.classList.toggle('tm-on', !!TTS.timer);
  rb.setAttribute('aria-label', 'Velocidad: ' + TTS.rate + '×, ' + ttsSpeedName(TTS.rate) + (TTS.timer ? '. Temporizador: ' + (left > 0 ? left + ' min' : 'al terminar este versículo') : ''));
}
/* que se vea el pasaje que se lee (debajo del versículo fijo de arriba y arriba de la barra) */
function ttsReveal(hl) {                                /* lo que se lee, arriba, debajo de la barra (ver ttsTarget) */
  if (!hl || !hl.isConnected) return;
  tailSync();
  const y = Math.max(0, Math.round(ttsTarget(hl)));
  if (Math.abs(y - window.scrollY) < 3) return;
  window.scrollTo({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
const ttsMark = (it) => (it.own ? it.e.closest('.lv-head') || it.e.closest('a.ls-go') || it.e : it.e);
function ttsSet(it, p) {
  if (TTS.cur) TTS.cur.hl.classList.remove('tts-cur');
  const hl = ttsMark(it);
  TTS.cur = { e: it.e, key: it.key, own: it.own, hl, parts: p.parts };
  TTS.k = 0;
  hl.classList.add('tts-cur'); pinSync();
  $('ttsRef').textContent = p.short;
  ttsReveal(hl);
}
/* mantener la pantalla encendida mientras lee (si el navegador lo permite): al apagarse, casi todos dejan de leer */
function ttsWake(on) {
  try {
    if (on && !TTS.wake && navigator.wakeLock && document.visibilityState === 'visible') {
      TTS.wake = 1;
      navigator.wakeLock.request('screen').then((w) => {
        if (TTS.state !== 'play') { w.release().catch(() => {}); TTS.wake = null; return; }
        TTS.wake = w; w.addEventListener('release', () => { if (TTS.wake === w) TTS.wake = null; });
      }, () => { TTS.wake = null; });
    } else if (!on && TTS.wake) { const w = TTS.wake; TTS.wake = null; if (w !== 1) w.release().catch(() => {}); }
  } catch (_) { TTS.wake = null; }
}
function ttsSay() {
  const c = TTS.cur; if (!c || TTS.state !== 'play') return;
  const g = ++TTS.gen, u = new SpeechSynthesisUtterance(c.parts[TTS.k]);
  if (TTS.voice) { u.voice = TTS.voice; u.lang = TTS.voice.lang; } else u.lang = 'es-MX';
  u.rate = Math.round(TTS.rate * TTS_BASE * 100) / 100;
  u.onstart = () => { if (g === TTS.gen) { TTS.ok = true; clearTimeout(TTS.dog); } };
  u.onend = () => {
    if (g !== TTS.gen || TTS.state !== 'play') return;
    if (++TTS.k < c.parts.length) ttsSay(); else ttsGo(1, true);
  };
  u.onerror = (e) => {
    if (g !== TTS.gen) return;
    const er = e && e.error;
    ttsPause();
    if (er === 'interrupted' || er === 'canceled') return;   /* lo cortó el sistema (otra app, la pantalla): queda en pausa */
    toast(er === 'not-allowed' ? 'Toca ▶ para seguir escuchando.'
      : er === 'language-unavailable' || er === 'voice-unavailable' ? 'No hay voz en español en este dispositivo; se instala en sus ajustes de voz.'
      : 'No se pudo leer en voz alta.');
  };
  clearTimeout(TTS.dog);
  if (!TTS.ok) TTS.dog = setTimeout(() => {               /* nunca empezó: este navegador o visor no tiene voz */
    if (g !== TTS.gen || TTS.ok || speechSynthesis.speaking) return;
    ttsStop(); toast('Aquí no se puede leer en voz alta. Abre la página en Chrome o Safari.');
  }, 8000);
  try {
    if (speechSynthesis.speaking || speechSynthesis.pending) {   /* tras cortar otra frase, Chrome necesita un momento */
      speechSynthesis.cancel(); setTimeout(() => { if (g === TTS.gen) speechSynthesis.speak(u); }, 60);
    } else speechSynthesis.speak(u);
  } catch (_) { ttsStop(); toast('No se pudo leer en voz alta.'); }
}
/* el pasaje siguiente (d = 1) o anterior (d = -1) entre los que se ven; al terminar, pide más si hay «Ver más» */
function ttsGo(d, auto) {
  const c = TTS.cur; if (!c) return;
  if (auto && ttsTimerDue()) { ttsStop(); toast('Se cumplió el temporizador.'); return; }   /* terminó el versículo: se detiene */
  let items = ttsItems(), n = items.findIndex((x) => x.e === c.e);
  if (n < 0) n = items.findIndex((x) => x.key === c.key);
  if (n >= 0) n += d;
  else if (c.e.isConnected) {                           /* quedó oculto (versículo contraído): el que sigue o el anterior */
    const f = items.findIndex((x) => c.e.compareDocumentPosition(x.e) & Node.DOCUMENT_POSITION_FOLLOWING);
    n = (f < 0 ? items.length : f) - (d < 0 ? 1 : 0);
  } else { ttsStop(); return; }                         /* la lista cambió y ya no está: no se sabe por dónde seguir */
  for (;;) {
    for (; n >= 0 && n < items.length; n += d) {
      const p = ttsParts(items[n]);
      if (p) { ttsSet(items[n], p); if (TTS.state === 'play') ttsSay(); return; }
    }
    const more = d > 0 && auto ? $('listBody').querySelector('.wd-more') : null;
    if (more && !more.hidden && !more.disabled) {
      more.click();
      const all = ttsItems();
      if (all.length > items.length) { n = items.length; items = all; continue; }
    }
    break;
  }
  if (d < 0) { TTS.k = 0; if (TTS.state === 'play') ttsSay(); return; }   /* ya era el primero: vuelve a empezarlo */
  ttsStop();
  if (auto) toast('Terminó la lectura.');
}
function ttsStart() {
  if (!TTS_OK) return;
  if (vstate !== 'ready' && !(rd.on && $('listBody').querySelector('.rd-v'))) { toast('Todavía se está cargando el texto.'); return; }
  const items = ttsItems();
  let n = 0, p = null;
  for (; n < items.length && !(p = ttsParts(items[n])); n++);
  if (!p) { toast('No hay texto para leer.'); return; }
  ttsPickVoice();
  TTS.state = 'play'; TTS.ok = false; TTS.page = ttsPageKey();
  ttsUi(); ttsSet(items[n], p); ttsWake(true);
  ttsSay();
}
/* «Escuchar desde aquí» (hoja de un versículo): empieza en ese versículo y dice su cita */
function ttsStartAt(span) {
  if (!TTS_OK || !span) return;
  if (TTS.state !== 'off') ttsStop();
  const it = ttsItems().find((x) => x.e === span); if (!it) return;
  if (it.rd) it.say = ttsRef(+span.dataset.v, +span.dataset.e - +span.dataset.v);
  const p = ttsParts(it); if (!p) return;
  ttsPickVoice();
  TTS.state = 'play'; TTS.ok = false; TTS.page = ttsPageKey();
  ttsUi(); ttsSet(it, p); ttsWake(true);
  ttsSay();
}
function ttsPause() {
  if (TTS.state !== 'play') return;
  TTS.state = 'pause'; TTS.gen++; clearTimeout(TTS.dog);
  try { speechSynthesis.cancel(); } catch (_) { /* nada */ }
  ttsUi(); ttsWake(false);
}
function ttsResume() {
  if (TTS.state !== 'pause' || !TTS.cur) return;
  TTS.state = 'play'; ttsUi(); ttsWake(true); ttsSay();       /* repite la frase que se cortó */
}
function ttsStop() {
  if (TTS.state === 'off') return;
  TTS.state = 'off'; TTS.gen++; clearTimeout(TTS.dog);
  try { speechSynthesis.cancel(); } catch (_) { /* nada */ }
  if (TTS.cur) TTS.cur.hl.classList.remove('tts-cur');
  TTS.cur = null; clearInterval(TTS.tick); TTS.tick = 0; TTS.timer = 0; TTS.tmin = 0;   /* el temporizador es de cada lectura */
  pinSync(); setVoiceMenu(false); setRateMenu(false); ttsUi(); ttsWake(false);
}
/* después de dibujar la lista: el botón, y si se estaba leyendo, sigue con la misma fila (o se detiene si es otra página) */
function ttsKick() { if (TTS_OK) Promise.resolve().then(ttsAfter); }
function ttsAfter() {
  const has = !$('resCard').hidden && (!!pas.word || pas.search != null || pas.blocks.length > 0);
  $('lsListen').hidden = !has;
  rdRunSync();
  if (TTS.state === 'off') return;
  if (!has || ttsPageKey() !== TTS.page) { ttsStop(); return; }
  const c = TTS.cur; if (!c || c.e.isConnected) return;
  const it = ttsItems().find((x) => x.key === c.key);
  if (it) { c.hl.classList.remove('tts-cur'); c.e = it.e; c.hl = ttsMark(it); c.hl.classList.add('tts-cur'); }
}
function setVoiceMenu(open) {
  const m = $('ttsVoices'), b = $('ttsVoice');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) return;
  setRateMenu(false);
  m.textContent = '';
  for (const v of ttsVoices()) {
    const it = el('button'); it.type = 'button'; it.dataset.uri = v.voiceURI;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(!!TTS.voice && v.voiceURI === TTS.voice.voiceURI));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', v.name);
    chk.setAttribute('aria-hidden', 'true');
    nm.append(el('small', null, ttsLangName(v.lang) + (v.localService === false ? ' · por internet' : '')));
    it.append(chk, nm); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button'); if (f) f.focus();
}
function setRateMenu(open) {
  const m = $('ttsRates'), b = $('ttsRate');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) return;
  setVoiceMenu(false);
  m.textContent = '';
  for (const [r, name] of TTS_SPEEDS) {
    const it = el('button'); it.type = 'button'; it.dataset.rate = String(r);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(r === TTS.rate));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', r + '×');
    chk.setAttribute('aria-hidden', 'true');
    nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  const sep = el('div', 'mn-sep'), lab = el('div', 'mn-lab', 'Detener en (minutos)'), row = el('div', 'tm-row');
  sep.setAttribute('role', 'separator'); lab.setAttribute('role', 'presentation');
  row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Temporizador');
  for (const n of TTS_TIMERS) {
    const it = el('button', null, n ? String(n) : 'No'); it.type = 'button'; it.dataset.min = String(n);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(n === TTS.tmin));
    it.setAttribute('aria-label', n ? 'Detener en ' + n + ' minutos' : 'Sin temporizador');
    row.append(it);
  }
  m.append(sep, lab, row);
  const f = m.querySelector('[data-rate][aria-checked="true"]'); if (f) f.focus();
}
/* flechas, Escape y Tab dentro de una lista de la barra */
function ttsMenuKeys(m, close, btn) {
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      if (n) items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); btn.focus(); }
    else if (e.key === 'Tab') close();
  });
}
function wireTts() {
  if (!TTS_OK) return;
  try {                                                 /* la versión anterior guardaba la velocidad del navegador (0.8, 1, 1.2 o 1.5) */
    const r = parseFloat(localStorage.getItem(TTS_RATE_KEY)), k = TTS_SPEEDS.some(([x]) => x === r) ? r : { 0.8: 1, 1.2: 1.5 }[r];
    if (k) TTS.rate = k;
  } catch (_) { /* sin memoria */ }
  ttsPickVoice();
  const vc = () => { ttsPickVoice(); };
  if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', vc); else speechSynthesis.onvoiceschanged = vc;
  $('lsListen').addEventListener('click', () => { if (TTS.state === 'off') ttsStart(); else ttsStop(); });
  $('ttsPlay').addEventListener('click', () => { if (TTS.state === 'play') ttsPause(); else ttsResume(); });
  $('ttsPrev').addEventListener('click', () => ttsGo(-1, false));
  $('ttsNext').addEventListener('click', () => ttsGo(1, false));
  $('ttsStop').addEventListener('click', () => { ttsStop(); $('lsListen').focus({ preventScroll: true }); });
  $('ttsWhere').addEventListener('click', () => { if (TTS.cur) ttsReveal(TTS.cur.hl); });
  const rm = $('ttsRates'), rb = $('ttsRate');
  rb.addEventListener('click', () => setRateMenu(rm.hidden));
  rm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    if (it.dataset.min != null) {                       /* temporizador */
      const n = +it.dataset.min; ttsTimerSet(n);
      setRateMenu(false); rb.focus({ preventScroll: true });
      toast(n ? 'La voz se detendrá en ' + n + ' minutos.' : 'Sin temporizador.');
      return;
    }
    TTS.rate = +it.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    setRateMenu(false); rb.focus({ preventScroll: true }); ttsUi();
    if (TTS.state === 'play') ttsSay();                 /* la frase actual, ya con la nueva velocidad */
  });
  ttsMenuKeys(rm, () => setRateMenu(false), rb);
  document.addEventListener('click', (e) => { if (!rm.hidden && !(e.target.closest && e.target.closest('.tts-rbox'))) setRateMenu(false); });
  const m = $('ttsVoices'), vb = $('ttsVoice');
  vb.addEventListener('click', () => setVoiceMenu(m.hidden));
  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    const v = ttsVoices().find((x) => x.voiceURI === it.dataset.uri);
    if (v) { TTS.voice = v; try { localStorage.setItem(TTS_VOICE_KEY, v.voiceURI); } catch (_) { /* sin memoria */ } }
    setVoiceMenu(false); vb.focus({ preventScroll: true });
    if (TTS.state === 'play') ttsSay();
  });
  ttsMenuKeys(m, () => setVoiceMenu(false), vb);
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.tts-vbox'))) setVoiceMenu(false); });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && TTS.state === 'play') ttsWake(true); });
  window.addEventListener('pagehide', () => { try { speechSynthesis.cancel(); } catch (_) { /* nada */ } });   /* que no siga hablando al salir */
  ttsUi();
}

/* menú ⋮ del título */
let menuSrc = 'head';                                   /* de dónde se abrió el menú ⋮: del título o de la barra de arriba */
function setMenu(open, focusFirst, src) {
  const m = $('lsMenu'), b = $('lsMenuBtn'), rb = $('rdMenuBtn');
  if (open) {                                           /* el mismo menú, debajo del botón que lo abrió */
    menuSrc = src === 'bar' ? 'bar' : 'head';
    const box = menuSrc === 'bar' ? $('rdMenuBox') : b.parentElement;
    if (m.parentElement !== box) box.append(m);
  }
  if (open) syncMenuItems();                            /* lo que aplica ahora (p. ej., si ya todo está contraído) */
  m.hidden = !open;
  b.setAttribute('aria-expanded', String(open && menuSrc === 'head')); rb.setAttribute('aria-expanded', String(open && menuSrc === 'bar'));
  if (open) { hideVtip(); setSizeMenu(false); setVerMenu(false); if (focusFirst) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } }
}
function wireMenu() {
  const m = $('lsMenu'), b = $('lsMenuBtn'), rb = $('rdMenuBtn');
  b.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'head', e.detail === 0, 'head'));   /* con teclado (detail 0) entra a la primera opción */
  rb.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'bar', e.detail === 0, 'bar'));
  rb.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } });
  m.addEventListener('click', (e) => { const it = e.target.closest('button'); if (it && !it.disabled) setMenu(false); });
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.menu'))) setMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !m.hidden) setMenu(false); });
  b.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } });
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button:not(:disabled):not([hidden])')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length; if (!n) return;
      const d = e.key === 'ArrowDown' ? 1 : -1; items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setMenu(false); (menuSrc === 'bar' ? rb : b).focus(); }
    else if (e.key === 'Tab') setMenu(false);
  });
}
function wireLista() {
  $('lsort').addEventListener('change', () => { ls.sort = $('lsort').value; renderLista(); });
  $('lsBook').addEventListener('change', () => { ls.book = $('lsBook').value; renderLista(); });
  $('fltBtn').addEventListener('click', () => {
    const box = $('fltBox'), open = box.hidden;
    box.hidden = !open; $('fltBtn').setAttribute('aria-expanded', String(open));
  });
  $('lsOpen').addEventListener('click', () => keepPlace(placeRef(null), openAll));   /* lo que se ve se queda en su lugar */
  $('lsClose').addEventListener('click', () => keepPlace(placeRef(null), () => setAllGroups(false)));
  $('lsCopy').addEventListener('click', onCopy);
  try { localStorage.removeItem('conexiones-biblia-textos'); } catch (_) { /* sin memoria */ }   /* la elección de textos completos ya no se guarda */
  $('lsFull').addEventListener('click', () => keepPlace(placeRef(null), () => setFull(!ls.full)));
  $('lsView').addEventListener('click', () => {
    if (!ls.cur) return;
    ls.view = ls.mode = ls.cur.view === 'txt' ? 'chips' : 'txt';   /* se queda para las búsquedas siguientes */
    renderLista(); scrollToResults();
  });
  $('lsBack').addEventListener('click', goBack);
  $('lsFwd').addEventListener('click', goForward);
  $('lsChap').addEventListener('click', openWholeChapter);
  $('lsShare').addEventListener('click', sharePassage);
  $('fltReset').addEventListener('click', resetFilters);
  wireMenu();
  wireProject();
  wireMz();
  wireQ();
  wireLp();
  wireQm();
  wirePk();
  wireTabs();
  $('listBody').addEventListener('click', onListClick);
  let rt = 0;
  window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(remeasure, 150); });
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', () => requestAnimationFrame(remeasure));
}

/* ---------- tamaño de letra: cada dispositivo recuerda el suyo ---------- */
const SIZES = [['s', 'Pequeña', 0.88], ['m', 'Normal', 1], ['l', 'Grande', 1.15], ['xl', 'Muy grande', 1.32]];
const SIZE_KEY = 'conexiones-biblia-tamano';
function savedSize() {
  try { const v = localStorage.getItem(SIZE_KEY); return SIZES.some((s) => s[0] === v) ? v : 'm'; } catch (_) { return 'm'; }
}
function applySize(v, save) {
  if (v === 'm') delete document.documentElement.dataset.tam; else document.documentElement.dataset.tam = v;
  if (save) { try { localStorage.setItem(SIZE_KEY, v); } catch (_) { /* sin memoria: vale solo mientras la página esté abierta */ } }
  document.querySelectorAll('#sizeMenu [data-tam], #lsMenu [data-tam]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.tam === v)));
  requestAnimationFrame(remeasure);                     /* cambian las filas que no caben en 3 líneas */
}
function setVerMenu(open, focusSel) {
  const m = $('verMenu'), b = $('verBtn');
  if (!m || m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) {
    setMenu(false); setSizeMenu(false); hideVtip();
    if (focusSel) { const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button'); if (f) f.focus(); }
  }
}
const VER_BTN = { rv: ['RV1909', 'RV'], bes: ['BES', 'BES'], ambas: ['Las dos', 'Ambas'] };
function syncVerBtn() {                                 /* el botón dice la versión que se está usando */
  const b = $('verBtn'), [l, sh] = VER_BTN[verPref] || VER_BTN.rv, o = VER_OPTS.find((x) => x[0] === verPref) || VER_OPTS[0];
  b.querySelector('.vb-l').textContent = l; b.querySelector('.vb-s').textContent = sh;
  b.setAttribute('aria-label', 'Versión: ' + o[1]); b.title = 'Versión de la Biblia: ' + o[1];
}
function setSizeMenu(open, focusSel) {
  const m = $('sizeMenu'), b = $('sizeBtn');
  if (!m || m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) {
    setMenu(false); setVerMenu(false); hideVtip();
    if (focusSel) { const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button'); if (f) f.focus(); }
  }
}
const VER_OPTS = [['rv', 'Reina-Valera 1909', ''], ['bes', 'Español Sencillo', 'BES, en español actual'], ['ambas', 'Las dos', 'el versículo que estudias, en ambas']];
function wireSize() {
  const m = $('sizeMenu'), b = $('sizeBtn'), lab = (t) => { const d = el('div', 'sz-lab', t); d.setAttribute('role', 'presentation'); return d; };
  m.append(lab('Tamaño de letra'));
  for (const [k, name, f] of SIZES) {
    const it = el('button'); it.type = 'button'; it.dataset.tam = k;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', 'false');
    const chk = el('span', 'sz-chk', '✓'), demo = el('span', 'sz-demo', 'Aa');
    chk.setAttribute('aria-hidden', 'true'); demo.setAttribute('aria-hidden', 'true');
    demo.style.fontSize = Math.round(17 * f) + 'px';
    it.append(chk, el('span', 'sz-name', name), demo);
    m.append(it);
  }
  const wsp = el('div', 'sz-sep'), wjb = el('button'), wjc = el('span', 'sz-chk', '✓'), wjn = el('span', 'sz-name', 'Palabras de Dios en rojo');
  wsp.setAttribute('role', 'separator'); wjc.setAttribute('aria-hidden', 'true');
  wjb.type = 'button'; wjb.dataset.wj = '1'; wjb.setAttribute('role', 'menuitemcheckbox'); wjb.setAttribute('aria-checked', String(wjOn));
  wjn.append(el('small', null, 'Dios, el Ángel de Jehová y Jesús'));
  wjb.append(wjc, wjn); m.append(wsp, wjb);
  const vm = $('verMenu'), vb = $('verBtn');            /* la versión: su propio botón, junto a «Aa» */
  for (const [k, name, hint] of VER_OPTS) {
    const it = el('button'); it.type = 'button'; it.dataset.ver = k;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', name);
    chk.setAttribute('aria-hidden', 'true');
    if (hint) nm.append(el('small', null, hint));
    it.append(chk, nm);
    vm.append(it);
  }
  syncVerBtn();
  vb.addEventListener('click', (e) => setVerMenu(vm.hidden, e.detail === 0));   /* con teclado (detail 0) entra a la versión actual */
  vm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    applyVer(it.dataset.ver, true);
    setVerMenu(false);
    if (e.detail === 0) vb.focus();
  });
  document.addEventListener('click', (e) => { if (!vm.hidden && !(e.target.closest && e.target.closest('.verbox'))) setVerMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !vm.hidden) { setVerMenu(false); vb.focus(); } });
  vm.addEventListener('keydown', (e) => {
    const items = [...vm.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Tab') setVerMenu(false);
  });
  /* lo mismo en el menú ⋮ (el del título y el de la barra de arriba) */
  const lm = $('lsMenu'), lab2 = (t) => { const d = el('div', 'mn-lab', t); d.setAttribute('role', 'presentation'); return d; };
  const sp2 = el('div', 'mn-sep'), row = el('div', 'mn-sizes');
  sp2.setAttribute('role', 'separator'); row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Tamaño de letra');
  for (const [k, name, f] of SIZES) {
    const it = el('button'), a = el('span', null, 'A');
    it.type = 'button'; it.dataset.tam = k; it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', 'false');
    it.setAttribute('aria-label', 'Letra ' + name.toLowerCase()); it.title = name;
    a.style.fontSize = Math.round(15 * f) + 'px'; a.setAttribute('aria-hidden', 'true');
    it.append(a); row.append(it);
  }
  lm.append(sp2, lab2('Tamaño de letra'), row, lab2('Versión'));   /* el texto, después de «Este pasaje», «Lo tuyo» y «Vista» */
  for (const [k, name] of VER_OPTS) {
    const it = el('button'), chk = el('span', 'mn-chk', '✓');
    it.type = 'button'; it.dataset.ver = k; it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    chk.setAttribute('aria-hidden', 'true'); it.append(chk, el('span', null, name)); lm.append(it);
  }
  const wj2 = el('button'), wj2c = el('span', 'mn-chk', '✓');
  wj2.type = 'button'; wj2.dataset.wj = '1'; wj2.setAttribute('role', 'menuitemcheckbox'); wj2.setAttribute('aria-checked', String(wjOn));
  wj2c.setAttribute('aria-hidden', 'true'); wj2.append(wj2c, el('span', null, 'Palabras de Dios en rojo'));
  const sp4 = el('div', 'mn-sep'); sp4.setAttribute('role', 'separator');
  lm.append(sp4, wj2);
  const sp3 = el('div', 'mn-sep'); sp3.setAttribute('role', 'separator');
  lm.append(sp3, $('lsRep'));                           /* «Reportar un error», al final */
  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-tam], [data-ver], [data-wj]'); if (!it) return;
    if (it.dataset.wj) applyWj(!wjOn, true); else if (it.dataset.ver) applyVer(it.dataset.ver, true); else applySize(it.dataset.tam, true);
  });
  applySize(savedSize(), false);
  b.addEventListener('click', (e) => setSizeMenu(m.hidden, e.detail === 0));   /* con teclado (detail 0) entra al tamaño actual */
  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"], [data-wj]'); if (!it) return;
    if (it.dataset.wj) applyWj(!wjOn, true); else applySize(it.dataset.tam, true);
    setSizeMenu(false);
    if (e.detail === 0) b.focus();
  });
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.sizebox'))) setSizeMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !m.hidden) { setSizeMenu(false); b.focus(); } });
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Tab') setSizeMenu(false);
  });
}

/* ---------- selección ---------- */
const sr = $('sr');
/* ---------- controles ---------- */
function buildStaticUi() {
  wireMode(); wireLista(); wireSources(); wireReport(); wireMk(); wireSt(); wireToTop(); wireKeyboard(); wireSize(); wireRecent(); wireTts(); showNews();
  $('toolbar').addEventListener('submit', (e) => {
    e.preventDefault();
    if (!ready) { pending = $('jump').value; $('jumpMsg').classList.remove('err'); $('jumpMsg').textContent = 'Cargando…'; return; }
    if (runPassages($('jump').value, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); qClose(); }
  });
  $('jump').addEventListener('input', () => { $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); syncClear(); showRecent(true); });
  $('jumpClear').addEventListener('click', () => {
    $('jump').value = ''; syncClear(); $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); $('jump').focus(); showRecent(true);
  });
  $('votes').addEventListener('input', () => { state.minIdx = +$('votes').value; renderPlotHead(); refreshView(); });
  $('prev').addEventListener('click', () => step(-1));
  $('next').addEventListener('click', () => step(1));
}
const curHash = () => (pas.word ? '#palabra=' + pas.word.s : pas.search != null ? '#buscar=' + encodeURIComponent(pas.search) : pas.blocks.length ? '#' + pasHash(pas.blocks) : '');
function syncHash() {
  const h = curHash();
  if (h && location.hash !== h) setHash(h, false);      /* sin agregar entradas al historial; conserva la marca de «ir» */
}
const defaultChapter = () => bookFirst[BOOKS.findIndex((b) => b[0] === 'Isaías')] + 52;

/* ---------- fuentes y método ---------- */
function openSources() {
  const dlg = $('fuentes');
  hideVtip();
  const hoy = new Date().toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' });
  $('srcCite').textContent = 'Pérez Valdez, I. Conexiones de la Biblia [herramienta web]. Conexiones: OpenBible.info, Cross References (CC BY), versión de febrero de 2016, basadas en el Treasury of Scripture Knowledge. Texto: Reina-Valera 1909 y Biblia en Español Sencillo 2026 (AudioBiblia.org). Clasificación automática: Reina-Valera 1909. Palabras originales: STEPBible-Data (Tyndale House, CC BY 4.0). Consultado el ' + hoy + '.';
  if (dlg.showModal) { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');
}
function closeSources() { const dlg = $('fuentes'); if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
function wireSources() {
  const dlg = $('fuentes');
  document.querySelectorAll('[data-src]').forEach((b) => b.addEventListener('click', openSources));
  $('srcX').addEventListener('click', closeSources);
  dlg.addEventListener('click', (e) => { if (e.target === dlg) closeSources(); });     /* clic en el fondo */
  dlg.addEventListener('close', () => { if (location.hash === '#fuentes') syncHash(); });
  $('srcCopy').addEventListener('click', async () => {
    const b = $('srcCopy'), t = $('srcCite').textContent;
    if (await copyText(t)) { b.textContent = 'Copiada ✓'; setTimeout(() => { b.textContent = 'Copiar cita'; }, 2200); }
    else { const r = document.createRange(); r.selectNodeContents($('srcCite')); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); b.textContent = 'Selecciona y copia'; }
  });
}

/* ---------- reportar un error ----------
   Abre un mensaje para el autor, por WhatsApp (con su formato: *negritas* y _cursivas_) o por correo (el mismo mensaje en
   texto simple): dos preguntas para contar el error y los datos que hacen falta para reproducirlo. */
const REP_MAIL = 'isperval@gmail.com', REP_WA = '526421043307', REP_LINE = '━━━━━━━━━━━━━━';
function repDevice() {
  const ua = navigator.userAgent || '';
  if (/Android/i.test(ua)) return 'Android';
  if (/iPhone|iPod/.test(ua)) return 'iPhone';
  if (/iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return 'iPad';   /* el iPad se presenta como Mac */
  if (/CrOS/.test(ua)) return 'ChromeOS';
  if (/Windows/.test(ua)) return 'Windows';
  if (/Macintosh|Mac OS X/.test(ua)) return 'Mac';
  if (/Linux/.test(ua)) return 'Linux';
  return 'Sin identificar';
}
/* el navegador y su versión; también si es la app instalada, si está dentro de otra app o dentro de otra página */
function repBrowser() {
  const ua = navigator.userAgent || '';
  const tests = [[/SamsungBrowser\/(\d+)/, 'Samsung Internet'], [/EdgA?\/(\d+)|EdgiOS\/(\d+)/, 'Edge'], [/OPR\/(\d+)|OPT\/(\d+)/, 'Opera'],
    [/FxiOS\/(\d+)|Firefox\/(\d+)/, 'Firefox'], [/CriOS\/(\d+)|Chrome\/(\d+)/, 'Chrome'], [/Version\/(\d+)[\d.]*(?: Mobile\/\S+)? Safari\//, 'Safari']];
  let name = 'Sin identificar';
  for (const [re, n] of tests) { const m = re.exec(ua); if (m) { name = n + ' ' + m.slice(1).find(Boolean); break; } }
  const where = [];
  let app = false, framed = false;
  try { app = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true; } catch (_) { /* sin dato */ }
  try { framed = window.top !== window.self; } catch (_) { framed = true; }
  if (app) where.push('app instalada');
  else if (/; wv\)|FBA[NV]|Instagram/.test(ua)) where.push('dentro de otra app');
  if (framed) where.push('dentro de otra página');
  return name + (where.length ? ' · ' + where.join(' · ') : '');
}
function repData() {
  const tam = SIZES.find((x) => x[0] === (document.documentElement.dataset.tam || 'm'));
  return [['Pasaje o búsqueda', pas.text ? pas.label || pas.text : 'Ninguno'],
    ['Modo', rd.on ? 'Lectura' : 'Estudio'],
    ['Versión bíblica', (VER_BTN[verPref] || VER_BTN.rv)[0]],
    ['Tamaño de letra', tam ? tam[1] : 'Normal'],
    ['Versión de la aplicación', String(NOVEDADES.version)],
    ['Dispositivo', repDevice()],
    ['Navegador', repBrowser()],
    ['Enlace', SITE + curHash()]];
}
/* wa: con el formato de WhatsApp; sin él, el mismo mensaje para el correo */
function repText(wa) {
  const b = (t) => (wa ? '*' + t + '*' : t), i = (t) => (wa ? '_' + t + '_' : t);
  return [b('CONEXIONES DE LA BIBLIA'), i('Reporte de error'), '',
    b('¿Qué problema encontraste?'), 'Describe brevemente lo sucedido:', '', '',
    b('¿Qué esperabas que sucediera?'), i('Opcional:'), '', '',
    i('Si es posible, adjunta una captura de pantalla.'), '',
    REP_LINE, b('INFORMACIÓN DEL REPORTE'), i('Datos generados automáticamente'), '',
    ...repData().map(([k, v]) => '• ' + b(k + ':') + ' ' + v),
    REP_LINE, '',
    i('¡Gracias por ayudarnos a mejorar Conexiones de la Biblia!')].join('\n');
}
/* en Android, el enlace pide el WhatsApp de siempre (com.whatsapp): si el teléfono también tiene WhatsApp Business y
   este se queda con los enlaces de wa.me, se abriría ahí aunque no se use. Si no está WhatsApp, el navegador sigue a wa.me.
   Dentro de otra app (vista web) o en otros sistemas, wa.me como siempre. */
function repWaHref(text) {
  const t = encodeURIComponent(text), web = 'https://wa.me/' + REP_WA + '?text=' + t, ua = navigator.userAgent || '';
  if (!/Android/i.test(ua) || /; wv\)/.test(ua)) return web;
  return 'intent://send?phone=' + REP_WA + '&text=' + t + '#Intent;scheme=whatsapp;package=com.whatsapp;S.browser_fallback_url=' + encodeURIComponent(web) + ';end';
}
function openReport() {
  $('repMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent('Reporte de error · Conexiones de la Biblia') + '&body=' + encodeURIComponent(repText(false));
  $('repWa').href = repWaHref(repText(true));
  const d = $('repDlg');
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
}
function closeReport() { const d = $('repDlg'); if (d.close) d.close(); else d.removeAttribute('open'); }
/* el nombre del autor, al pie: un correo con asunto y un saludo ya escritos */
const CONTACT_SUBJ = 'Comentario sobre Conexiones de la Biblia';
const CONTACT_BODY = ['Hola, Ismael:', '', 'Te escribo porque uso Conexiones de la Biblia y quiero compartirte lo siguiente:', '', '', '', 'Bendiciones,', ''].join('\n');
function wireReport() {
  $('authorMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent(CONTACT_SUBJ) + '&body=' + encodeURIComponent(CONTACT_BODY);
  document.querySelectorAll('[data-rep]').forEach((b) => b.addEventListener('click', openReport));
  $('repX').addEventListener('click', closeReport);
  const d = $('repDlg');
  d.addEventListener('click', (e) => { if (e.target === d) closeReport(); });       /* clic en el fondo */
  for (const id of ['repMail', 'repWa']) $(id).addEventListener('click', () => setTimeout(closeReport, 300));
}

/* ---------- tu cuenta (Google): lo guardado y los ajustes, en todos tus dispositivos; y enlaces cortos ----------
   Sin servidor propio: Google Identity Services da la identidad (con el botón de Google), Firebase Authentication (por su
   API REST) la sesión, y Cloud Firestore (también por REST) guarda lo de cada quien en usuarios/{uid}/datos/{parte} y los
   enlaces cortos en enlaces/{id}. Las reglas de Firestore dejan leer y cambiar los datos solo a su dueño; los enlaces,
   abrirlos a cualquiera y crearlos solo a quien inició sesión. Los valores de FB identifican el proyecto (no son secretos).
   Iniciar sesión solo se puede en la dirección de la app (es la que está autorizada en Google). */
const FB = {"apiKey": "AIzaPRUEBA-local", "projectId": "conexiones-prueba", "clientId": "123-prueba.apps.googleusercontent.com"};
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
async function fsCall(method, path, body, auth) {
  const h = {};
  if (body) h['Content-Type'] = 'application/json';
  if (auth) h.Authorization = 'Bearer ' + await fbToken();
  return fbJson(FS_URL() + path + (path.indexOf('?') < 0 ? '?' : '&') + 'key=' + encodeURIComponent(FB.apiKey),
    { method, headers: h, body: body ? JSON.stringify(body) : undefined, cache: 'no-store' });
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
    mine[k] = o && o[1] === syHash(j) ? [o[0], j] : [first ? syOwnTime(d, j) : dt, j];   /* cambió aquí (la primera vez, con su propia fecha si la tiene) */
  }
  for (const k of Object.keys(s0)) if (!loc.has(k)) mine[k] = s0[k][1] === 0 ? [s0[k][0], null] : [dt, null];   /* se borró aquí */
  const R = (rem && rem.e) || {}, out = {}, keys = new Set([...Object.keys(mine), ...Object.keys(R)]);
  let push = false, apply = false;
  for (const k of keys) {
    const a = mine[k] || null, b0 = R[k], b = Array.isArray(b0) && typeof b0[0] === 'number' && (b0[1] === null || typeof b0[1] === 'string') ? b0 : null;
    const w = !b ? a : !a ? b : (b[0] > a[0] ? b : a);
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

/* ---------- arranque ---------- */
let pending = null;                                     /* búsqueda hecha mientras cargaban los datos */
function init() {
  buildStaticUi();
  try { buildStructure(); } catch (err) {
    $('jumpMsg').classList.add('err');
    $('jumpMsg').textContent = 'No se pudieron cargar los datos. Recarga la página (' + err.message + ').';
    return;
  }
  readTokens();
  wireCites();
  wireWord();
  try { history.scrollRestoration = 'manual'; } catch (_) { /* el navegador decide */ }   /* al ir y volver, el lugar en la lista lo pone la página */
  /* con un enlace a un pasaje (#juan-3, #juan-1:1-5,hechos-5:14 o los de antes) se muestra; sin enlace, solo la búsqueda */
  const wantSrc = location.hash === '#fuentes';
  const fromHash = pasHashText(), wq0 = fromHash ? wordQuery(fromHash) : null, sq0 = fromHash && !wq0 ? textQuery(fromHash) : null;
  const pr = fromHash && !sq0 && !wq0 ? parsePassages(fromHash) : { blocks: [], errors: [] };
  if (fromHash && pr.errors.length) { $('jumpMsg').textContent = pr.errors.join(' '); $('jumpMsg').classList.add('err'); }
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks);
  if (sq0) { pas.search = sq0; pas.text = '«' + sq0 + '»'; $('jump').value = sq0; syncClear(); }   /* enlace a una búsqueda de palabras */
  if (wq0) { pas.word = { s: wq0 }; pas.text = wq0; $('jump').value = wq0; syncClear(); }           /* enlace a una concordancia */
  if (pas.blocks.length) state.sel = verseChap[pas.blocks[0].v0];
  ready = true;
  renderPlotHead(); renderLegend(); renderLista();
  if (pending !== null) { const t = pending; pending = null; if (runPassages(t, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); } }
  if (location.hash && !wantSrc) syncHash();          /* deja el enlace en su forma corta */
  tabSync();
  if (!pas.text && !wantSrc && !/^#(estudio|memorizar|e|m)=/.test(location.hash)) startLast();   /* sin enlace: Lectura, en el último pasaje */
  if (/^#estudio=/.test(location.hash)) stFromHash();  /* un estudio compartido */
  if (/^#memorizar=/.test(location.hash)) mzFromHash();   /* un versículo de memoria compartido */
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') lastSave(); });
  window.addEventListener('pagehide', lastSave);
  if (wantSrc) openSources();
  const retheme = () => { readTokens(); renderLegend(); renderLista(); };
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', retheme);
  new MutationObserver(retheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  window.addEventListener('hashchange', onHashChange);
  acctInit();
  if (/^#[me]=/.test(location.hash)) linkOpen();        /* un enlace corto (de un versículo de memoria o de un estudio) */
  prefetchVerseText();
}
/* Después de lo que se ve al abrir (en Lectura, el libro del pasaje), en segundo plano: el resto del texto y luego las
   conexiones; no en ahorro de datos ni en redes 2G (ahí se baja cada cosa al usarla). bgDone: cuando terminó (o falló). */
let bgDone = null;
function prefetchVerseText() {
  const nc = navigator.connection;
  if (nc && (nc.saveData || /(^|-)2g$/.test(nc.effectiveType || ''))) return;
  bgStarted = true;
  bgDone = Promise.all(firstWaits).then(() => new Promise((ok) => setTimeout(ok, 300)))
    .then(() => loadVerseText())
    .then(() => (refsState === 'ready' ? null : loadRefs(false)))
    .catch(() => null);
}
/* Instalable como app: sw.js guarda la página y los datos para abrirla sin conexión. Se registra cuando la página ya bajó
   el texto y las conexiones (están en la caché del navegador), para no bajarlos dos veces; a más tardar, en medio minuto. */
function registerOffline() {
  if (!('serviceWorker' in navigator) || !window.isSecureContext) return;
  try { navigator.serviceWorker.register('sw.js').catch(() => {}); } catch (_) { /* sin permiso (dentro de un marco, por ejemplo): la página funciona igual */ }
}
window.addEventListener('load', () => setTimeout(() => {
  Promise.race([bgDone || Promise.resolve(), new Promise((ok) => setTimeout(ok, 30000))]).then(registerOffline);
}, 4000));
init();
})();
