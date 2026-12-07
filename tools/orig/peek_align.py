import json, re, sys, random
D='../build/data'
TOK=re.compile(r'[^\W_]+')
ver=sys.argv[1]; strongs=sys.argv[2].split(','); n=int(sys.argv[3]) if len(sys.argv)>3 else 8
lines=open(f'{D}/{"rv1909" if ver=="rv" else "bes"}.txt',encoding='utf-8').read().split('\n')
def row_start(v):
    while v>0 and not lines[v]: v-=1
    return v
for s in strongs:
    t=s[0]
    lex=json.load(open(f'{D}/orig/lex{t}.json',encoding='utf-8'))
    conc=open(f'{D}/orig/conc{t}.txt',encoding='utf-8').read().split('\n')
    al=open(f'{D}/orig/al{t}-{ver}.txt',encoding='utf-8').read().split('\n')
    k=[i for i,b in enumerate(lex['base']) if b[0]==s][0]
    vs=[];acc=0
    for d in conc[k].split(','): acc+=int(d,36); vs.append(acc)
    ents=al[k].split(',')
    assert len(ents)==len(vs),(len(ents),len(vs))
    hit=sum(1 for e in ents if e)
    # recuento de palabras resaltadas
    from collections import Counter
    c=Counter()
    for v,e in zip(vs,ents):
        if not e: continue
        toks=TOK.findall(lines[row_start(v)])
        for j in e.split('.'): c[toks[int(j,36)].lower()]+=1
    print(f'== {s} {len(vs)} vers., {hit} con resaltado · {c.most_common(14)}')
    random.seed(1)
    pick=sorted(random.sample(range(len(vs)),min(n,len(vs))))
    for i in pick:
        v=vs[i]; r=row_start(v); toks=TOK.findall(lines[r]); hl=set(int(j,36) for j in ents[i].split('.')) if ents[i] else set()
        out=[]; j=0
        for m in re.finditer(r'[^\W_]+|[\W_]+',lines[r]):
            w=m.group()
            if TOK.fullmatch(w):
                out.append(f'[{w}]' if j in hl else w); j+=1
            else: out.append(w)
        print(f'  {v}: {"".join(out)[:220]}')
