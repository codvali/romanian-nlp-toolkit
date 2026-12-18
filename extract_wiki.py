# -*- coding: utf-8 -*-
# extract_wiki.py — rowiki pages-articles -> Q/A jsonl (enciclopedic)
import bz2, json, hashlib, re, random, sys, os

IN  = os.environ.get('WIKI_XML', 'rowiki-pages.xml.bz2') # dumps.wikimedia.org
OUT = os.environ.get('OUT', 'wiki_qa.jsonl')
random.seed(7)
MAX_ROWS=120000

TPL=['ce este {t}?','povesteste-mi despre {t}','ce stii despre {t}?','explica-mi {t}','spune-mi despre {t}']

def clean(t):
    t=re.sub(r'(?s)<ref.*?</ref>','',t)
    t=re.sub(r'(?s)<ref[^>]*/>','',t)
    t=re.sub(r'(?s)\{\{[^{}]*(\{\{[^{}]*\}\}[^{}]*)*\}\}','',t)
    t=re.sub(r'(?s)\{\|.*?\|\}','',t)
    t=re.sub(r'(?s)<!--.*?-->','',t)
    t=re.sub(r'\[\[(?:Fișier|File|Imagine|Categorie|Category):[^\]]*\]\]','',t)
    t=re.sub(r'\[\[([^\]|]*)\|([^\]]*)\]\]',r'\2',t)
    t=re.sub(r'\[\[([^\]]*)\]\]',r'\1',t)
    t=re.sub(r'\[https?://[^\s\]]*\s*([^\]]*)\]',r'\1',t)
    t=re.sub(r"'''?",'',t)
    t=re.sub(r'(?m)^=+\s*[^=]+\s*=+\s*$','',t)
    t=re.sub(r'(?m)^[*#:;]+\s*','',t)
    t=re.sub(r'(?s)<[^>]+>','',t)
    t=re.sub(r'[ \t]+',' ',t)
    t=re.sub(r'\n\s*\n+','\n',t)
    return t.strip()

def paragraphs(txt):
    out=[]
    for p in txt.split('\n'):
        p=p.strip()
        if len(p)>80 and not p.startswith(('{','|','!','}')):
            out.append(p)
        if len(out)>=3: break
    return out

cnt=0
pat=re.compile(r'(?s)<page>.*?<title>(.*?)</title>.*?<ns>(\d+)</ns>.*?<text[^>]*>(.*?)</text>',re.S)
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
            if ns!='0' or not txt or txt.lstrip().startswith('#REDIRECT'): continue
            body=clean(txt)
            ps=paragraphs(body)
            if len(ps)<2 or len(body)<400: continue
            a=title+' — '+' '.join(ps)[:1400]
            q=random.choice(TPL).format(t=title)
            k=hashlib.md5((q+'|'+a[:200]).encode()).hexdigest()[:12]
            f.write(json.dumps({'k':k,'text':'USER: '+q+'\nNEO: '+a,
                                'src':'wikipedia_ro'},ensure_ascii=False)+'\n')
            cnt+=1
            if cnt>=MAX_ROWS: break
        if cnt>=MAX_ROWS: break
print('WIKI randuri:',cnt)
