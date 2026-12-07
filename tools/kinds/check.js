'use strict';
const L = require('./load.js'); const K = require('./known.js'); const { classifyAll } = require('./rules.js');
const { n, rf, rt, rr, vid, bi } = L.D;
const F = L.load(); const C = classifyAll(F);
const pv = (t) => { const m = /^(.+) (\d+):(\d+)$/.exec(t); return vid(bi(m[1]), +m[2], +m[3]); };
const find = (x, y) => { const a = pv(x), b = pv(y), h = []; for (let i = 0; i < n; i++) if ((rf[i] === a && b >= rt[i] && b <= rt[i] + rr[i]) || (rf[i] === b && a >= rt[i] && a <= rt[i] + rr[i])) h.push(i); return h; };
const NAMES = ['tema', 'eco', 'PARAL', 'CITA'];
for (const [label, list, exp] of [['CITAS', K.CITAS, 3], ['PARALELOS', K.PARAL, 2], ['ALUSIONES', K.ALUS, 1]]) {
  let ok = 0, tot = 0, eco = 0; const miss = [];
  for (const [x, y] of list) { const h = find(x, y); if (!h.length) continue; tot++; const i = h.reduce((a, b) => (C[b] > C[a] ? b : a)); const k = C[i], f = F[i];
    if (k >= exp) ok++; else { if (k === 1) eco++; miss.push(`${x} / ${y} → ${NAMES[k]}  lcs ${f.lcs} cov ${f.cov} bag ${f.bag} nsh ${f.nsh} m3 ${f.m3} run ${f.rn}/${f.rs} form ${f.form}`); } }
  console.log(`${label}: ${ok}/${tot}` + (exp > 1 ? ` (eco: ${eco})` : '')); for (const m of miss) console.log('   ', m);
}
const cnt = (s) => { const c = [0, 0, 0, 0]; F.forEach((f, i) => { if (f.set === s) c[C[i]]++; }); return c; };
console.log('entre capítulos tema/eco/paralelo/cita:', cnt(0).join(' / '), '| mismo capítulo:', cnt(1).join(' / '));
