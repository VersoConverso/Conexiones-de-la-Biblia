import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# 1. el interruptor en Mis ajustes (Apariencia)
rep("""<input type="checkbox" role="switch" id="cfgTipsKeep"></label>
""", """<input type="checkbox" role="switch" id="cfgTipsKeep"></label>
      <label class="cfg-sw" id="cfgFsRow" hidden><span><b>Pantalla completa</b><small>Desde que abres la página, con el primer toque</small></span><input type="checkbox" role="switch" id="cfgFs"></label>
""")

# 2. pantalla completa desde el inicio: 'app' se pide con el primer toque o tecla
rep("""   no se vuelve a pedir hasta la próxima vez. */
const FS = { want: new Set(), mine: false, pend: false };""",
"""   no se vuelve a pedir hasta la próxima vez.
   Desde el inicio (Mis ajustes, «Pantalla completa», encendido si no se apaga; por dispositivo): la pide 'app' toda la
   visita, con el primer toque o tecla (el navegador no la da sin eso). Instalada como app ya abre así (el manifiesto). Si
   la persona sale, vale hasta que vuelva a abrir la página. */
const FS = { want: new Set(), mine: false, pend: false }, FS_KEY = 'conexiones-biblia-pantalla-completa';
function fsAppOn() { try { return localStorage.getItem(FS_KEY) !== '0'; } catch (_) { return true; } }
function fsInApp() { try { return matchMedia('(display-mode: fullscreen)').matches; } catch (_) { return false; } }""")
rep("""  document.addEventListener('keydown', (e) => { if (FS.pend && FS.want.size && e.key !== 'Escape') fsApply(); }, true);
}""", """  document.addEventListener('keydown', (e) => { if (FS.pend && FS.want.size && e.key !== 'Escape') fsApply(); }, true);
  if (fsCan() && fsAppOn() && !fsInApp() && !document.fullscreenElement) { FS.want.add('app'); FS.pend = true; }   /* al primer toque */
  const sw = document.getElementById('cfgFs'), row = document.getElementById('cfgFsRow');
  if (!sw || !row || !fsCan()) return;                  /* iPhone, o dentro de otra página: no se puede */
  row.hidden = false; sw.checked = fsAppOn();
  sw.addEventListener('change', () => {
    try { if (sw.checked) localStorage.removeItem(FS_KEY); else localStorage.setItem(FS_KEY, '0'); } catch (_) { /* solo por ahora */ }
    fsWant('app', sw.checked);                          /* el toque del interruptor la pone o la quita ya */
  });
}""")

# 3. Proyectar: si ya hay pantalla completa, no la pide otra vez ni la quita al salir
rep("""  if (on && document.fullscreenElement !== w) w.requestFullscreen({ navigationUI: 'hide' }).then(() => { pj.fs = true; }, () => { /* no se pudo: ocupa la ventana */ });
  else if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => { /* ya había salido */ });
}
const pjFsOn = () => document.fullscreenElement === $('pjIn');""",
"""  if (on && !document.fullscreenElement) w.requestFullscreen({ navigationUI: 'hide' }).then(() => { pj.fs = true; }, () => { /* no se pudo: ocupa la ventana */ });
  else if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => { /* ya había salido */ });
}   /* si ya estaba en pantalla completa (desde antes), no se pide otra vez: la proyección ya la ocupa toda */
const pjFsOn = () => document.fullscreenElement === $('pjIn');
const pjFsAny = () => !!document.fullscreenElement;   /* la suya o la de antes: el botón y F la quitan */""")
rep("""  $('pjFs').addEventListener('click', () => pjFs(!pjFsOn()));""", """  $('pjFs').addEventListener('click', () => pjFs(!pjFsAny()));""")
rep("""    else if (k === 'f' || k === 'F') pjFs(!pjFsOn());""", """    else if (k === 'f' || k === 'F') pjFs(!pjFsAny());""")
rep("""d.addEventListener('close', () => { clearTimeout(pj.hideT); pjWake(false); if (pj.fs) { pj.fs = false; if (document.fullscreenElement) document.exitFullscreen()""",
    """d.addEventListener('close', () => { clearTimeout(pj.hideT); pjWake(false); if (pj.fs) { pj.fs = false; if (pjFsOn()) document.exitFullscreen()""")

# 4. versión y novedades
rep("""  version: 108, fecha: '10 de diciembre de 2026',""", """  version: 109, fecha: '10 de diciembre de 2026',""")
rep("""  consejos: [
    ['Repasados, arriba:',""", """  consejos: [
    ['Pantalla completa:', ' la página pasa a pantalla completa con tu primer toque (donde el navegador lo permite). Si no la quieres, apágala en Mis ajustes, en «Pantalla completa».'],
    ['Proyectar:', ' si ya estás en pantalla completa, la proyección la usa tal cual: no la pide otra vez ni la quita al salir.'],
    ['Repasados, arriba:',""")
open(p, 'w', encoding='utf-8').write(s); print('OK')
