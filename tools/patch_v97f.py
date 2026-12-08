"""v97 (f), revisión: el aviso de Memorizar tenía el mismo nombre que la función que lee en voz alta (mzSay): se llama
mzSayMsg; la escucha sigue si el navegador la corta por un silencio (Android) y no repite lo que ya dijo; mientras
se escucha o se califica, los controles no se desvanecen; un consejo con mejor redacción."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep("mzSay('No se pudo guardar en este dispositivo.');", "mzSayMsg('No se pudo guardar en este dispositivo.');")
rep("function mzSay(msg) {", "function mzSayMsg(msg) {")
rep("""  const v = mz.voz = { state: 'on', fin: '', live: '', rec: null, msg: '' }, r = new MZ_SR();""",
    """  const v = mz.voz = { state: 'on', fin: '', live: '', base: '', tries: 0, stop: false, rec: null, msg: '' }, r = new MZ_SR();""")
rep("""  r.onresult = (e) => {
    let f = '', l = '';
    for (let i = 0; i < e.results.length; i++) { const t = e.results[i][0].transcript; if (e.results[i].isFinal) f += ' ' + t; else l += ' ' + t; }
    v.fin = f; v.live = l; if (mz.voz === v) $('mzVozT').textContent = (f + l).trim() || 'Te escucho…';
  };
  r.onerror = (e) => { v.err = e.error; };
  r.onend = () => { if (mz.voz === v && v.state === 'on') mzVozReview(v.err); };""",
"""  r.onresult = (e) => {                                 /* (Android repite lo ya dicho en cada resultado final: se queda el más largo) */
    const F = []; let l = '';
    for (let i = 0; i < e.results.length; i++) {
      const t = String(e.results[i][0].transcript || '').trim(); if (!t) continue;
      if (!e.results[i].isFinal) { l += ' ' + t; continue; }
      if (F.length && t.startsWith(F[F.length - 1])) F[F.length - 1] = t; else F.push(t);
    }
    v.fin = (v.base + ' ' + F.join(' ')).trim(); v.live = l.trim();
    if (mz.voz === v) $('mzVozT').textContent = (v.fin + ' ' + v.live).trim() || 'Te escucho…';
  };
  r.onerror = (e) => { v.err = e.error; };
  r.onend = () => {                                     /* el navegador corta tras un silencio: se sigue escuchando hasta «Terminar» */
    if (mz.voz !== v || v.state !== 'on') return;
    const said = (v.fin + ' ' + v.live).trim();
    if (!v.stop && (!v.err || v.err === 'no-speech') && v.tries < 8 && (said || v.tries < 2)) {
      v.tries++; v.base = said; v.fin = said; v.live = ''; v.err = '';
      try { r.start(); return; } catch (_) { /* no se pudo: se califica lo dicho */ }
    }
    mzVozReview(v.err === 'no-speech' ? '' : v.err);
  };""")
rep("""  $('mzMic').addEventListener('click', () => { if (mz.voz && mz.voz.state === 'on') { try { mz.voz.rec.stop(); } catch (_) { mzVozReview(); } } else mzVozStart(); });""",
    """  $('mzMic').addEventListener('click', () => { const v = mz.voz; if (v && v.state === 'on') { v.stop = true; try { v.rec.stop(); } catch (_) { mzVozReview(); } } else mzVozStart(); });""")
rep("function mzStay() { return (mz.p === 'memoria' && mz.done) || !$('mzRates').hidden; }",
    "function mzStay() { return (mz.p === 'memoria' && mz.done) || !$('mzRates').hidden || !!mz.voz; }   /* (también mientras escucha o se califica lo dicho) */")
rep("' ahora es una lista, lista para más versiones; el pasaje conserva lo que llevas.'",
    "' ahora se elige en una lista, preparada para más versiones; el pasaje conserva lo que llevas.'")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
