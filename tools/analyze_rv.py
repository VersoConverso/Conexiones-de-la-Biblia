import csv, re, sys, unicodedata, difflib, collections
import xml.etree.ElementTree as ET
csv_path, usfx_path = sys.argv[1:3]
def norm(t): return re.sub(r'\s+',' ',unicodedata.normalize('NFC',t)).strip()
rows=list(csv.DictReader(open(csv_path,encoding='utf-8',newline='')))
names=[]; keys=[]; texts=[]
for r in rows:
    if not names or names[-1]!=r['Book']: names.append(r['Book'])
    keys.append((len(names)-1,int(r['Chapter']),int(r['Verse']))); texts.append(norm(r['Text']))
data=open(usfx_path,'rb').read(); assert b'<!ENTITY' not in data
root=ET.fromstring(data)
SKIP={'f','x','fe','ef','rq','ide','h','toc','id','cl','mt'}
buf={}; vids={}; st={'b':-1,'c':0,'cur':None}
tags=collections.Counter()
def add(s):
    if s and st['cur'] is not None: buf.setdefault(st['cur'],[]).append(s)
def walk(e):
    t=e.tag; tags[t]+=1
    if t=='book': st['b']+=1; st['c']=0; st['cur']=None
    elif t=='c': st['c']=int(e.get('id')); st['cur']=None
    elif t=='v':
        m=re.match(r'\d+',e.get('id')); st['cur']=(st['b'],st['c'],int(m.group())); vids[st['cur']]=e.get('id')
    elif t=='ve': st['cur']=None
    if t in SKIP: return
    add(e.text)
    for ch in e: walk(ch); add(ch.tail)
for b in root.iter('book'): walk(b)
usfx={k:norm(''.join(v)) for k,v in buf.items()}
print('tags en USFX:',dict(tags))
print('ids de verso con guion (fusionados):',[(names[k[0]],k[1],v) for k,v in vids.items() if not v.isdigit()][:40])
miss=[k for k in keys if k not in usfx]
print('Versiculos vacios/ausentes (%d):'%len(miss))
for k in miss:
    i=keys.index(k); prev=texts[i-1][:70] if i else ''
    print('  ',names[k[0]],'%d:%d'%(k[1],k[2]),'| csv=%r'%texts[i],'| previo:',prev)
# clasificar diferencias
cls=collections.Counter(); ex=collections.defaultdict(list)
for k,t in zip(keys,texts):
    u=usfx.get(k)
    if u is None or u==t: continue
    if t.replace(' ','')==u.replace(' ',''):
        # solo espacios: quien tiene mas espacios
        cls['solo_espacios: CSV tiene mas']+= (t.count(' ')>u.count(' '))
        cls['solo_espacios: USFX tiene mas']+= (u.count(' ')>t.count(' '))
        if u.count(' ')>t.count(' '): ex['usfx_mas'].append((k,t,u))
    else:
        cls['otras diferencias']+=1; ex['otras'].append((k,t,u))
print(dict(cls))
for kind in ('usfx_mas','otras'):
    for k,t,u in ex[kind][:10]:
        print(kind,names[k[0]],k[1],k[2],'\n   CSV :',t[:200],'\n   USFX:',u[:200])
