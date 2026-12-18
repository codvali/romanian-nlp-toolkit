# -*- coding: utf-8 -*-
# clean_dex.py — curata reziduurile de markup din dex_qa.jsonl
import json, re, os

IN  = os.environ.get('IN', 'dex_qa.jsonl')
OUT = os.environ.get('OUT', 'dex_qa_clean.jsonl')

HEAD=re.compile(r"^([A-ZĂÂÎȘȚÉ' ʼ'/-]{2,})\s*")
BRACKET=re.compile(r'\[[^\]]{0,30}\]')
HEAD2=re.compile(r"^(s\.f\.|s\.n\.|s\.m\.|adv\.|adj\.|prep\.|conj\.|interj\.|pron\.|num\.|v\.|expr\.|loc\.|art\.|dem\.|vb\.|part\.|pref\.|suf\.)\s*(,\s*\w+\.?)*\s*")

n=0
with open(OUT,'w',encoding='utf-8') as f:
    for l in open(IN,encoding='utf-8'):
        try: r=json.loads(l)
        except: continue
        t=r['text']
        q,a=t.split('\nNEO: ',1)
        # 'w — DEF' ; DEF incepe de obicei cu CUVANTUL in CAPS
        word,_,defn=a.partition(' — ')
        defn=HEAD.sub('',defn).strip()
        # daca dupa cap ramane inca o varianta a cuvantului (ex "a fortiori" -> "FORTI'ORI")
        defn=HEAD.sub('',defn).strip() if defn[:1].isupper() and defn.split(' ',1)[0].replace(chr(39),'').isupper() else defn
        defn=BRACKET.sub('',defn)
        defn=re.sub(r"\s+([,.;:!?])",r'\1',defn)
        defn=re.sub(r'\s+',' ',defn).strip()
        # taie cuvantul-titlu daca e repetat la inceput (ex "adv., adj.")
        if len(defn)<30: continue
        newtext=q+'\nNEO: '+a.split(' — ')[0]+' — '+defn
        r['text']=newtext
        f.write(json.dumps(r,ensure_ascii=False)+'\n')
        n+=1
print('curate:',n)
