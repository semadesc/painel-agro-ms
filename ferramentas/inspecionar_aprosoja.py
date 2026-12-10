import json
c = json.load(open("custo-producao.json", encoding="utf-8"))
s = c["culturas"]["soja"]
for k, v in s.items():
    print("CUSTO", k, type(v).__name__, json.dumps(v, ensure_ascii=False)[:500])
v = json.load(open("vbp.json", encoding="utf-8"))
print("VBP anos estados", sorted({r[2] for r in v["estados"]}), "mensal", sorted({(r[1], r[2]) for r in v["estados_mensal"]}))
print("VBP MS anual", [r for r in v["estados"] if r[0] == "MS"])
print("VBP MS mensal", [r for r in v["estados_mensal"] if r[0] == "MS"])
for k in ["soja_ms", "total_ms"]:
    print("VBP", k, {a: [round(x / 1e9, 2) if x else x for x in l] for a, l in list(v["series"][k].items())[-3:]})
