"""v114 (revisión): colores alineados con los íconos, renglón «Conexiones» más fácil de tocar, comentario repetido."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaba {n} y hay {c}: {old[:70]!r}')
    s = s.replace(old, new)
rep('.mk-row { display: flex; flex-wrap: wrap; justify-content: flex-start; gap: 16px; padding: 0 2px; }',
    '.mk-row { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); justify-items: center; gap: 2px; }   /* cada color sobre un ícono de la fila de abajo */')
rep('.rds-row { display: flex; align-items: baseline; gap: 8px; width: 100%; margin: 14px 0 0; padding: 0 0 6px;',
    '.rds-row { display: flex; align-items: baseline; gap: 8px; width: 100%; min-height: 40px; margin: 0; padding: 18px 0 6px;')
rep('.rds-chev { flex: none; align-self: center;', '.rds-chev { flex: none; align-self: flex-end;')
rep("$('rdsRefsSec').hidden = ctx === 'head' && !rd.on;\n  $('rdsRefsSec').classList.toggle('no-lab', rd.on);   /* en Lectura, el renglón «Conexiones» ya es su título */    /* en Estudio, sus conexiones ya están abajo */",
    "$('rdsRefsSec').hidden = ctx === 'head' && !rd.on;   /* en Estudio, sus conexiones ya están abajo */\n  $('rdsRefsSec').classList.toggle('no-lab', rd.on);   /* en Lectura, el renglón «Conexiones» ya es su título */")
open(F, 'w', encoding='utf-8').write(s)
print('ok v114r')
