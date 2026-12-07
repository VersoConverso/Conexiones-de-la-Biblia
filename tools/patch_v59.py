r"""v59: la hoja de un versículo siempre muestra su texto (en el teléfono, la hoja tapa el versículo de la página);
al pie, «Ismael Pérez Valdez» abre un correo para el autor con asunto y un saludo ya escritos."""
import os
W = '..'
s = open(f'{W}/index.v58_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ================= la hoja: siempre el texto =================
rep('''  rdsFillText(v, x, ctx === 'row' || ctx === 'in');      /* en Lectura y en el versículo que se estudia, ya está a la vista */''',
    '''  rdsFillText(v, x, true);                              /* siempre: en el teléfono, la hoja tapa el versículo de la página */''')

# ================= al pie: escribirle al autor =================
rep('''  <footer class="credit">Hecho por Ismael Pérez Valdez</footer>''',
    '''  <footer class="credit">Hecho por <a id="authorMail" href="mailto:isperval@gmail.com" title="Escribirle un correo">Ismael Pérez Valdez</a></footer>''')
rep('''.credit { margin: 0; padding-top: 14px; border-top: 1px solid var(--grid); color: var(--ink-2); font-size: 12px; letter-spacing: 0.01em; text-align: right; }''',
    '''.credit { margin: 0; padding-top: 14px; border-top: 1px solid var(--grid); color: var(--ink-2); font-size: 12px; letter-spacing: 0.01em; text-align: right; }
.credit a { display: inline-block; margin: -8px -2px; padding: 8px 2px; color: inherit; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 2px; }   /* más fácil de tocar */
.credit a:hover { color: var(--ink); }''')
rep('''function wireReport() {
  document.querySelectorAll('[data-rep]').forEach((b) => b.addEventListener('click', openReport));''',
    '''/* el nombre del autor, al pie: un correo con asunto y un saludo ya escritos */
const CONTACT_SUBJ = 'Comentario sobre Conexiones de la Biblia';
const CONTACT_BODY = ['Hola, Ismael:', '', 'Te escribo porque uso Conexiones de la Biblia y quiero compartirte lo siguiente:', '', '', '', 'Bendiciones,', ''].join('\\n');
function wireReport() {
  $('authorMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent(CONTACT_SUBJ) + '&body=' + encodeURIComponent(CONTACT_BODY);
  document.querySelectorAll('[data-rep]').forEach((b) => b.addEventListener('click', openReport));''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
