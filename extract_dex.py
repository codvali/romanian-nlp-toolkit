# -*- coding: utf-8 -*-
# extract_dex.py — Definition(lexicon, internalRep, status) -> Q/A jsonl
import gzip, json, hashlib, random, re, sys, os

IN  = os.environ.get('DEX_SQL', 'dex-database.sql.gz')   # dexonline.ro SQL dump
OUT = os.environ.get('OUT', 'dex_qa.jsonl')
random.seed(7)

TPL=['ce inseamna {w}?','ce este {w}?','ce inseamna cuvantul {w}?','definitie: {w}','explica-mi cuvantul {w}']

def clean(t):
    # markup dexonline: @bold $italic %sensuri ^sup _sub ~etim |...| #note
    t=t.replace('**',' ').replace('$$','')
    for m in '@$%^~|#':
        t=t.replace(m,'')
    t=re.sub(r'\s+',' ',t).strip()
    # curatare dubluri de punctuatie/spatii inainte de puncte
    t=re.sub(r'\s+([,.;:!?])',r'\1',t)
    return t

def rows(buf):
    # parse VALUES tuples: (num,..., 'str', 'str', num, ...)
    i=0; n=len(buf)
    while i<n:
        if buf[i]=='(':
            # find matching close, respecting ' escapes
            j=i+1; fields=[]; cur=[]; instr=False
            while j<n:
                c=buf[j]
                if instr:
                    if c==chr(92):
                        cur.append(buf[j+1]); j+=2; continue
                    if c=="'":
                        instr=False; j+=1; continue
                    cur.append(c); j+=1; continue
                if c=="'":
                    instr=True; j+=1; continue
                if c==',':
                    fields.append(''.join(cur).strip()); cur=[]; j+=1; continue
                if c==')':
                    fields.append(''.join(cur).strip()); j+=1
                    yield fields; break
                cur.append(c); j+=1
            i=j
        else:
            i+=1

def to_int(s):
    try: return int(s)
    except: return -1

cnt=0
with open(OUT,'w',encoding='utf-8') as f, \
     gzip.open(IN,'rt',encoding='utf-8',errors='replace') as g:
    for line in g:
        if not line.startswith('INSERT INTO `Definition` VALUES'):
            continue
        for v in rows(line):
            if len(v)<10: continue
            status=to_int(v[5]); lexicon=v[3]; rep=v[4]
            if status!=0: continue
            w=clean(lexicon); d=clean(rep)
            if not w or len(d)<25 or len(w)>60: continue
            q=random.choice(TPL).format(w=w)
            a=f'{w} — {d[0].upper()+d[1:]}'
            k=hashlib.md5((q+'|'+a).encode()).hexdigest()[:12]
            f.write(json.dumps({'k':k,'text':'USER: '+q+'\nNEO: '+a,
                                'src':'dexonline'},ensure_ascii=False)+'\n')
            cnt+=1
print('DEX randuri:',cnt)
