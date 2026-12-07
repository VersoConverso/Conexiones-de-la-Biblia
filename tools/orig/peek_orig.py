import json, sys
W='..'
kjv=json.load(open(f'{W}/kjv/en_kjv.json',encoding='utf-8-sig'))
NAMES=['gen','exo','lev','num','deu','jos','jdg','rut','1sa','2sa','1ki','2ki','1ch','2ch','ezr','neh','est','job','psa','pro','ecc','sng','isa','jer','lam','ezk','dan','hos','jol','amo','oba','jon','mic','nam','hab','zep','hag','zec','mal','mat','mrk','luk','jhn','act','rom','1co','2co','gal','eph','php','col','1th','2th','1ti','2ti','tit','phm','heb','jas','1pe','2pe','1jn','2jn','3jn','jud','rev']
L={t:json.load(open(f'{W}/build/data/orig/lex{t}.json',encoding='utf-8')) for t in 'HG'}
def show(ref):
    bk,cv=ref.split(' '); c,v=map(int,cv.split(':')); bi=NAMES.index(bk)
    k=sum(len(ch) for ch in kjv[bi]['chapters'][:c-1])+v-1
    line=open(f'{W}/build/data/orig/b{bi+1:02d}.txt',encoding='utf-8').read().split('\n')[k]
    t='H' if bi<39 else 'G'; lx=L[t]
    print('==',ref)
    for w in line.split('\t'):
        surf,tr,gl,gi,ids=w.split('|')
        main=[x for x in ids.split(',') if x.startswith('*')] if t=='H' else [ids]
        mi=int(main[0].strip('*'),36)
        e=lx['e'][mi]
        lab=lx['gram'][int(gi,36)]
        print(f'  {surf:16} {tr:14} {gl:26} | {e[0]} {e[1]} «{e[2]}» [{lx["pos"][e[3]]}] | {lab}')
for r in sys.argv[1:]: show(r)
