"""v36: «Compartir» en general: abre el menú de compartir del teléfono (WhatsApp, Mensajes, correo, Telegram…);
sin ese menú, copia el mensaje. Consejos de versión nueva al día."""
SRC, OUT = '../index.v35_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)
rep('''<button type="button" role="menuitem" id="lsShare"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20.5 11.6a8.4 8.4 0 0 1-12.3 7.4l-4.7 1.5 1.5-4.6a8.4 8.4 0 1 1 15.5-4.3z"/></svg><span>Compartir por WhatsApp</span></button>''',
    '''<button type="button" role="menuitem" id="lsShare"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg><span>Compartir</span></button>''')
i = s.index("/* ---------- compartir por WhatsApp:"); j = s.index("/* ---------- búsquedas recientes:")
s = s[:i] + r'''/* ---------- compartir: el pasaje, su texto, las conexiones más votadas y el enlace ----------
   Abre el menú de compartir del teléfono (WhatsApp, Mensajes, correo…). Sin ese menú, copia el mensaje.
   Texto sin formato (sin *negritas*), para que se vea bien en cualquier app. */
const SITE = 'https://versoconverso.github.io/Conexiones-de-la-Biblia/';
function shareMessage() {
  if (pas.search != null) {
    const s = srLast && srLast.q === pas.search ? srLast : null, out = ['«' + pas.search + '»'];
    if (s && s.total) {
      out[0] += ' — ' + plural(s.total, 'versículo', 'versículos') + (s.some ? ' con algunas de esas palabras' : '') + ' en la Reina-Valera 1909:';
      out.push(s.refs.join(' · ') + (s.total > s.refs.length ? ' y ' + fmt(s.total - s.refs.length) + ' más' : ''));
    }
    out.push('', SITE + curHash());
    return out.join('\n');
  }
  const cur = ls.cur;
  if (!cur) return '';
  const out = [pasLabel(pas.blocks) + ' (RV1909)'];
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  if (nv <= 3 && vstate === 'ready') for (const b of pas.blocks) out.push(passageText(b.v0, b.v1 - b.v0));
  const seen = new Set(), refs = [];
  for (const it of cur.items.slice().sort(byVotes)) { const t = refText(it.ov, it.ox); if (!seen.has(t)) { seen.add(t); refs.push(t); } }
  if (refs.length) out.push('', 'Conexiones: ' + refs.slice(0, 10).join(' · ') + (refs.length > 10 ? ' y ' + fmt(refs.length - 10) + ' más' : ''));
  out.push('', SITE + curHash());
  return out.join('\n');
}
async function sharePassage() {
  const text = shareMessage();
  if (!text) return;
  const data = { title: (pas.search != null ? '«' + pas.search + '»' : pasLabel(pas.blocks)) + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* se llama en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }   /* cerró el menú sin elegir: nada que hacer */
  }
  const ok = await copyText(text);                      /* computadora sin menú de compartir, o dentro de un marco */
  toast(ok ? 'Mensaje copiado: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}

''' + s[j:]
rep("  id: '2026-11-29', fecha: '29 de noviembre de 2026',", "  id: '2026-11-29.2', fecha: '29 de noviembre de 2026',")
rep("    ['En el menú ⋮', ' puedes compartir por WhatsApp y ver el capítulo completo.']",
    "    ['En el menú ⋮', ' puedes compartir (por WhatsApp o cualquier app del teléfono) y ver el capítulo completo.']")
rep("  $('lsShare').addEventListener('click', shareWhatsApp);", "  $('lsShare').addEventListener('click', sharePassage);")
assert 'shareWhatsApp' not in s and 'wa.me' not in s
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
