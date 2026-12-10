import json, re
c = json.load(open("custo-producao.json", encoding="utf-8"))
print("CAPA", json.dumps(c["capa"], ensure_ascii=False)[:1500])
print("LBL", c["lbl_at"], c["lbl_ant"], c["regioes"])
cu = c["culturas"]
print("CULTURAS tipo", type(cu).__name__, list(cu)[:10] if isinstance(cu, dict) else len(cu))
primeiro = cu[list(cu)[0]] if isinstance(cu, dict) else cu[0]
print("PRIMEIRA", json.dumps(primeiro, ensure_ascii=False)[:3500])
v = json.load(open("vbp.json", encoding="utf-8"))
print("VBP soja_ms", json.dumps(v["series"]["soja_ms"], ensure_ascii=False)[:1200])
print("VBP estados ex", v["estados"][:2], "mensal ex", v["estados_mensal"][:2])
for nome in ["vbp.js", "custo-producao.js"]:
    t = open(nome, encoding="utf-8").read()
    print("=====", nome)
    for m in re.finditer(r"(IGP|deflac|corrigid|nominal|mensal|levantamento|Fonte|fonte:|CONAB|Conab|IMEA|metodologia|R\$/ha|R\$/sc|COE|COT)", t):
        i = m.start(); print("..", t[max(0,i-90):i+110].replace("\n"," "))
