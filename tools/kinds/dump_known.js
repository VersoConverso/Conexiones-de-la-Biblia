'use strict';
const fs = require('fs');
const D = require('../refs_io.js'); const K = require('./known.js');
const { n, rf, rt, rr, vid, bi } = D;
const rows = fs.readFileSync('feats.tsv', 'utf8').trim().split('\n'); const H = rows[0].split('\t');
const F = rows.slice(1).map((l) => { const a = l.split('\t'); const o = {}; H.forEach((h, k) => { o[h] = a[k]; }); return o; });
const pv = (t) => { const m = /^(.+) (\d+):(\d+)$/.exec(t); return vid(bi(m[1]), +m[2], +m[3]); };
const find = (x, y) => { const a = pv(x), b = pv(y); for (let i = 0; i < n; i++) if ((rf[i] === a && b >= rt[i] && b <= rt[i] + rr[i]) || (rf[i] === b && a >= rt[i] && a <= rt[i] + rr[i])) return i; return -1; };
const which = process.argv[2] || 'CITAS';
const out = [];
for (const [x, y] of K[which]) { const i = find(x, y); if (i < 0) continue; const f = F[i]; out.push([+f.lcs, `${(x + ' / ' + y).padEnd(34)} lcs ${f.lcs.padStart(6)} cov ${f.cov} bag ${f.bag.padStart(6)} nsh ${f.nsh} m3 ${f.m3} run ${f.rn}/${f.rs} form ${f.form} wa ${f.wa} wb ${f.wb}`]); }
out.sort((a, b) => a[0] - b[0]); for (const [, s] of out) console.log(s);
