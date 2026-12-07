"""Ícono de Conexiones de la Biblia: un libro abierto y tres arcos con los colores de los tres tipos de conexión."""
import subprocess, sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else '../icons_wip'
PAL = sys.argv[2] if len(sys.argv) > 2 else 'dark'
VAR = sys.argv[3] if len(sys.argv) > 3 else 'v4'
os.makedirs(OUT, exist_ok=True)
BG, PAPER = '#191919', '#f1ede4'
COL = {'dark': ('#338ced', '#e76624', '#00a888'), 'light': ('#257de0', '#f47230', '#00b894')}[PAL]

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))

def x_to_t(curve, x):        # el punto del borde superior que cae en esa x
    lo, hi = 0.0, 1.0
    f = lambda t: bez(*curve, t)[0]
    inc = f(1) > f(0)
    for _ in range(60):
        m = (lo + hi) / 2
        if (f(m) < x) == inc: lo = m
        else: hi = m
    return bez(*curve, (lo + hi) / 2)

def drawing():
    S, Sb = (256, 352), (256, 414)          # lomo: arriba y abajo
    Lt, Lb = (100, 328), (100, 392)          # esquina exterior izquierda
    top_l = (S, (228, 333), (158, 322), Lt)
    bot_l = (Lb, (158, 386), (228, 394), Sb)
    mir = lambda p: (512 - p[0], p[1])
    top_r = tuple(mir(p) for p in top_l)
    bot_r = tuple(mir(p) for p in bot_l)
    def page(top, bot, outer_top, outer_bot):
        (a, b, c, d), (e, f, g, h) = top, bot
        return (f'M{a[0]:.1f},{a[1]:.1f} C{b[0]:.1f},{b[1]:.1f} {c[0]:.1f},{c[1]:.1f} {d[0]:.1f},{d[1]:.1f} '
                f'L{e[0]:.1f},{e[1]:.1f} C{f[0]:.1f},{f[1]:.1f} {g[0]:.1f},{g[1]:.1f} {h[0]:.1f},{h[1]:.1f} Z')
    left = page(top_l, bot_l, Lt, Lb)
    right = page(top_r, (mir(Lb), mir((158, 386)), mir((228, 394)), Sb), None, None)
    def foot(x):
        cur = top_l if x < 256 else top_r
        return x_to_t(cur, x)
    def arc(x1, x2, h, col, w=24):
        p1, p2 = foot(x1), foot(x2)
        rx = (x2 - x1) / 2
        return (f'<path d="M{p1[0]:.1f},{p1[1] - 2:.1f} A{rx:.1f},{h:.1f} 0 0 1 {p2[0]:.1f},{p2[1] - 2:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
    blue, orange, green = COL
    ARCS = {
        'v1': ((122, 390, 150, blue), (152, 232, 52, orange), (280, 360, 52, green)),
        'v2': ((112, 236, 50, orange), (300, 380, 34, green), (176, 404, 132, blue)),
        'v3': ((108, 214, 62, orange), (298, 400, 50, green), (150, 372, 140, blue)),
        'v4': ((118, 246, 44, orange), (150, 398, 150, blue), (300, 370, 32, green)),
    }[VAR]
    arcs = ''.join(arc(*a) for a in ARCS)
    book = (f'<path d="{left}" fill="{PAPER}"/><path d="{right}" fill="{PAPER}"/>'
            f'<path d="M256,352 L256,414" stroke="{BG}" stroke-width="5"/>')
    return book + arcs

def svg(kind):
    body = drawing()
    # el dibujo ocupa y = 168..414 → se centra en el lienzo
    if kind == 'any':
        g = f'<g transform="translate(256,256) scale(1.08) translate(-256,-291)">{body}</g>'
        bg = f'<rect width="512" height="512" rx="114" fill="{BG}"/>'
    else:   # maskable y Apple: fondo completo; el dibujo cabe en la zona segura (círculo de radio 0.4)
        g = f'<g transform="translate(256,256) scale(0.9) translate(-256,-291)">{body}</g>'
        bg = f'<rect width="512" height="512" fill="{BG}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{bg}{g}</svg>'

for kind in ('any', 'full'):
    open(f'{OUT}/{kind}.svg', 'w').write(svg(kind))
for kind, sizes in (('any', (512, 192, 96, 48, 32, 16)), ('full', (512, 180, 96))):
    for s in sizes:
        subprocess.run(['rsvg-convert', '-w', str(s), '-h', str(s), f'{OUT}/{kind}.svg', '-o', f'{OUT}/{kind}-{s}.png'], check=True)
print('ok', OUT)
