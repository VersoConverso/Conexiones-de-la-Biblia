r"""v65 (sin publicar todavía): «Reportar un error» por WhatsApp abre el WhatsApp de siempre en Android, aunque el
teléfono tenga también WhatsApp Business como app para los enlaces de wa.me; si no está, usa wa.me como antes."""
import os
W = '..'
s = open(f'{W}/index.v64_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''  $('repWa').href = 'https://wa.me/' + REP_WA + '?text=' + encodeURIComponent(repText(true));''',
    '''  $('repWa').href = repWaHref(repText(true));''')
rep('''function openReport() {''', '''/* en Android, el enlace pide el WhatsApp de siempre (com.whatsapp): si el teléfono también tiene WhatsApp Business y
   este se queda con los enlaces de wa.me, se abriría ahí aunque no se use. Si no está WhatsApp, el navegador sigue a wa.me.
   Dentro de otra app (vista web) o en otros sistemas, wa.me como siempre. */
function repWaHref(text) {
  const t = encodeURIComponent(text), web = 'https://wa.me/' + REP_WA + '?text=' + t, ua = navigator.userAgent || '';
  if (!/Android/i.test(ua) || /; wv\\)/.test(ua)) return web;
  return 'intent://send?phone=' + REP_WA + '&text=' + t + '#Intent;scheme=whatsapp;package=com.whatsapp;S.browser_fallback_url=' + encodeURIComponent(web) + ';end';
}
function openReport() {''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
