# romanian-nlp-toolkit

> Extract clean Romanian NLP data from public sources — DEX dictionary,
> Wikipedia, Wiktionary — into ready-to-train JSONL.

**Author / Owner:** Condei Valentin · **License:** PROPRIETARY — permission required + attribution (see LICENSE)
**Contact:** valentincondei@yahoo.com

---

## What it does

Three extractors + one cleaner that turn raw public dumps into
`{"text","out"}` JSONL rows for LLM training:

| script | source | rows produced (our run) |
|---|---|---|
| `extract_dex.py` | dexonline.ro SQL dump (`dex-database.sql.gz`) | 61,298 definition Q/A |
| `clean_dex.py` | post-cleans DEX markup residue | polishing pass |
| `extract_wiki.py` | `rowiki-pages-articles.xml.bz2` (dumps.wikimedia.org) | 119,951 encyclopedic Q/A |
| `extract_wikt.py` | `rowiktionary-pages.xml.bz2` | 135,374 inflection/conjugation rows |

Total: **~316k clean Romanian rows** — used in production to train a
1.9B Romanian-first conversational model.

## Why it's hard (and solved here)

- **DEX markup**: `@bold $italic %senses ^sup` etc. — the parser
  understands dexonline's custom SQL-dump escaping, not just text.
- **Wiki templates**: nested `{{...}}` with multiline refs — needs a
  real depth-aware stripper, not a regex hack.
- **Wiktionary**: inflection tables + Romanian diacritics (UTF-8
  throughout, `ăîșțâ` preserved byte-perfect).
- **Templates**: answers are phrased naturally (multiple question
  templates per source) so the model learns variety, not one pattern.

## Usage

```bash
# DEX (dexonline SQL dump)
DEX_SQL=dex-database.sql.gz OUT=dex_qa.jsonl python extract_dex.py
IN=dex_qa.jsonl OUT=dex_qa_clean.jsonl python clean_dex.py

# Wikipedia RO
WIKI_XML=rowiki-pages-articles.xml.bz2 OUT=wiki_qa.jsonl python extract_wiki.py

# Wiktionary RO
WIKT_XML=rowiktionary-pages.xml.bz2 OUT=wikt_qa.jsonl python extract_wikt.py
```

Sources: dexonline.ro (CC-BY-SA data), Wikimedia dumps (CC-BY-SA).
Respect their licenses when redistributing derived data.

## Output format

```json
{"text":"USER: ce inseamna dor?\nNEO:","out":"DOR s.n. ...","meta":"dex"}
```

`text` carries the prompt (including the assistant marker your
trainer uses — adapt the `NEO:` marker to your format), `out` the
answer.

---

© 2026 Valentin Condei — all rights reserved.
Use requires written permission; usage must credit the author
in the training/model description. Contact: valentincondei@yahoo.com
