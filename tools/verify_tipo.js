'use strict';
const fs = require('fs');
const D = require('./refs_io.js');   // vid, bi, lines, n, rf, rt, rv, rr
const { vid, bi, lines, n, rf, rt, rv, rr, TOTAL } = D;
const buf = fs.readFileSync('../build/data/refs-tipo.bin'), dv = new DataView(buf.buffer, buf.byteOffset, buf.length);
const e1 = dv.getUint32(8, true), e2 = dv.getUint32(12, true);
const tk = new Uint16Array(n); { let o = 16; const idx = []; for (let i = 0; i < e1; i++, o += 4) idx.push(dv.getUint32(o, true)); for (let i = 0; i < e1; i++, o += 2) tk[idx[i]] = dv.getUint16(o, true); }
const rowAt = (v) => { let s = v; while (s > 0 && !lines[s] && v - s < 14) s--; return lines[s] || ''; };
const phrase = (k, fv) => { const nn = (k >> 2) & 63, a = k >> 8; return (rowAt(fv).match(/[\p{L}\p{N}]+/gu) || []).slice(a, a + nn).join(' '); };
const f = (t) => { const m = /^(.+) (\d+):(\d+)$/.exec(t); return vid(bi(m[1]), +m[2], +m[3]); };
const find = (x, y) => { const a = f(x), b = f(y); for (let i = 0; i < n; i++) { if ((rf[i] === a && b >= rt[i] && b <= rt[i] + rr[i]) || (rf[i] === b && a >= rt[i] && a <= rt[i] + rr[i])) return i; } return -1; };
for (const [x, y] of [['Isaías 40:3','Mateo 3:3'],['Salmos 22:1','Mateo 27:46'],['Isaías 53:7','Hechos 8:32'],['Isaías 7:14','Mateo 1:23'],['Joel 2:28','Hechos 2:17'],['Salmos 110:1','Mateo 22:44'],['Salmos 16:10','Hechos 2:27'],['Isaías 53:4','Mateo 8:17'],['Génesis 2:24','Mateo 19:5'],['Salmos 2:7','Hebreos 1:5'],['Oseas 11:1','Mateo 2:15'],['Juan 4:42','1 Juan 4:14']]) {
  const i = find(x, y);
  if (i < 0) { console.log(x.padEnd(14), y.padEnd(14), '(sin conexión en los datos)'); continue; }
  const k = tk[i]; console.log(x.padEnd(14), y.padEnd(14), 'votos', String(rv[i]).padStart(3), 'clase', k & 3, k ? '«' + phrase(k, rf[i]) + '»' : '');
}
let c = 0, bad = 0; for (let i = 0; i < n; i++) if (tk[i]) { c++; const p = phrase(tk[i], rf[i]); if (!p || p.split(' ').length !== ((tk[i] >> 2) & 63)) bad++; }
console.log('entradas', c, 'frases mal formadas', bad);
