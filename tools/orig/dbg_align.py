import align as A, numpy as np, sys, pickle
ver='rv'
lines=open(f'{A.D}/rv1909.txt',encoding='utf-8').read().split('\n')
units=A.units_for(lines,True)
skey,tkey={'∅':0},{'∅':0}; U=[]
for s,e in units:
    src=[]
    for v in range(s,e+1):
        for k,b in A.src_v[v]:
            if k not in skey: skey[k]=len(skey)
            src.append((skey[k],b,v))
    toks=A.TOK.findall(lines[s]); tg=[];st_=[]
    for w in toks:
        st=A.stem(w)
        if st not in tkey: tkey[st]=len(tkey)
        tg.append(tkey[st]); st_.append(st)
    U.append((s,e,src,tg,st_,toks))
NS,NT=len(skey),len(tkey)
f=A.em(*A.pairs(U,lambda u:[x[0] for x in u[2]],lambda u:u[3]),NS,NT)
r=A.em(*A.pairs(U,lambda u:u[3],lambda u:[x[0] for x in u[2]]),NT,NS)
pickle.dump((U,f,r),open('/tmp/dbg_rv.pkl','wb'))
