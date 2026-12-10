"""Uso temporário: resume a estrutura de arquivos JSON (chaves, tipos, exemplos)."""
import json, sys
def desc(o, n=0, k="", lim=4):
    pad = "  " * n
    if n > 6:
        return
    if isinstance(o, dict):
        ks = list(o.keys())
        print(f"{pad}{k} dict({len(ks)}): {ks[:15]}")
        for kk in ks[:lim]:
            desc(o[kk], n + 1, kk, 2)
    elif isinstance(o, list):
        print(f"{pad}{k} list({len(o)}): {json.dumps(o[:3], ensure_ascii=False)[:300]}")
        if o and isinstance(o[0], (dict, list)):
            desc(o[0], n + 1, "[0]", lim)
    else:
        print(f"{pad}{k} = {json.dumps(o, ensure_ascii=False)[:200]}")
for arq in sys.argv[1:]:
    print("#####", arq)
    desc(json.load(open(arq, encoding="utf-8")))
