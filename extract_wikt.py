# -*- coding: utf-8 -*-
# extract_wikt.py v2 — rowiktionary -> randuri definitii + tabele de flexiune
import bz2, json, hashlib, re, random, os

IN  = os.environ.get('WIKT_XML', 'rowiktionary-pages.xml.bz2')
OUT = os.environ.get('OUT', 'wikt_qa.jsonl')
random.seed(5)
MAX_ROWS=150000

def cl(t):
    t=re.sub(r'\[\[([^\]|]*)\|([^\]]*)\]\]',r'\2',t)
    t=re.sub(r'\[\[([^\]]*)\]\]',r'\1',t)
    t=re.sub(r"'''?",'',t)
    t=re.sub(r'\{\{[^{}]*\}\}','',t)
    t=re.sub(r'(?s)<[^>]+>',' ',t)
    t=re.sub(r'&quot;','"',t)
    t=re.sub(r'\s+',' ',t).strip()
    return t

LABEL={'nom-sg':'nominativ singular','nom-pl':'nominativ plural',
       'art-sg':'articulat singular','art-pl':'articulat plural',
       'dat-sg':'genitiv-dativ singular','dat-pl':'genitiv-dativ plural',
       'voc-sg':'vocativ singular','voc-pl':'vocativ plural',
       'pers1-sg':'eu','pers2-sg':'tu','pers3-sg':'el/ea',
       'pers1-pl':'noi','pers2-pl':'voi','pers3-pl':'ei/ele'}

pat=re.compile(r'(?s)<page>.*?<title>(.*?)</title>.*?<ns>(\d+)</ns>.*?<text[^>]*>(.*?)</text>')
infl=re.compile(r'\{\{([a-z]+-ron)\s*\n((?:\|[^\n]+\n?)+)\}\}')
cnt=0
with open(OUT,'w',encoding='utf-8') as f, \
     bz2.open(IN,'rt',encoding='utf-8',errors='replace') as g:
    buf=''
    for chunk in iter(lambda:g.read(1<<20),''):
        buf+=chunk
        last=buf.rfind('</page>')
        if last<0: continue
        work,buf=buf[:last+7],buf[last+7:]
        for m in pat.finditer(work):
            title,ns,txt=m.group(1).strip(),m.group(2),m.group(3)
            if ns!='0' or ':' in title or not txt: continue
            mo=re.search(r'(?s)==\s*\{\{limba\|ro[nm]?\}\}\s*==(.*?)(?=\n==|$)',txt)
            if not mo: continue
            sec=mo.group(1)
            rows=[]
            # 1) tabel de flexiune
            im=infl.search(sec)
            if im:
                fields=dict(re.findall(r'\|\s*([\w-]+)\s*=\s*([^\n|]+)',im.group(2)))
                good={LABEL[k]:cl(v) for k,v in fields.items()
                      if k in LABEL and v.strip() and '{{' not in v}
                if len(good)>=4:
                    a='; '.join(k+': '+v for k,v in good.items())
                    rows.append(('cum se declina sau se conjugueaza '+title,
                                 'Formele lui «'+title+'» — '+a))
            # 2) definitii: linii care incep cu #
            defs=[cl(d) for d in re.findall(r'(?m)^#\s*([^:#].+)$',sec)]
            defs=[d for d in defs if len(d)>30]
            if defs:
                a=' / '.join(defs[:3])[:700]
                rows.append((random.choice(
                    ['ce inseamna '+title,'ce este '+title,
                     'explica cuvantul '+title,'definitie '+title]),
                    title+' — '+a))
            # 3) sinonime
            ms=re.search(r'(?s)\{\{-sin-\}\}(.*?)(?=\{\{-|\Z)',sec)
            if ms:
                syn=[cl(s) for s in ms.group(1).split('\n') if cl(s)]
                if syn:
                    s=', '.join(syn[:8])
                    rows.append(('ce sinonime are '+title,
                                 'Sinonime pentru «'+title+'»: '+s))
            for q,a in rows:
                if len(a)<40: continue
                k=hashlib.md5((q+'|'+a[:160]).encode()).hexdigest()[:12]
                f.write(json.dumps({'k':k,'text':'USER: '+q+'\nNEO: '+a,
                                    'src':'wiktionary_ro'},ensure_ascii=False)+'\n')
                cnt+=1
            if cnt>=MAX_ROWS: break
        if cnt>=MAX_ROWS: break
print('WIKT randuri:',cnt)
