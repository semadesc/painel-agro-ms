"""Monta a legenda do mapa de solos do ZAE-MS (subordens com as cores oficiais, classes e descrição das unidades).
Uso: python3 legenda_solos.py caminho/SOLOS_MS.shp saida.json"""
import json, re, sys, collections
import shapefile

# cores da legenda oficial (PDF do mapa de solos do ZAE-MS), uma por subordem
CORES = {"ARGISSOLO AMARELO": "#f1ccc8", "ARGISSOLO VERMELHO": "#f07f7f", "ARGISSOLO VERMELHO-AMARELO": "#ffa77f",
 "CAMBISSOLO HÁPLICO": "#d7c5a5", "CHERNOSSOLO RÊNDZICO": "#8e6856", "CHERNOSSOLO ARGILÚVICO": "#9c4a4e", "CHERNOSSOLO HÁPLICO": "#9c5f5f",
 "GLEISSOLO MELÂNICO": "#78fcfa", "GLEISSOLO HÁPLICO": "#b6d8ee", "PLINTOSSOLO ARGILÚVICO": "#ec87cb", "PLINTOSSOLO HÁPLICO": "#d6bac9",
 "LATOSSOLO AMARELO": "#fecc5c", "LATOSSOLO VERMELHO": "#f4b980", "LATOSSOLO VERMELHO-AMARELO": "#f7d1a6", "LUVISSOLO CRÔMICO": "#d49616",
 "NEOSSOLO LITÓLICO": "#969595", "NEOSSOLO REGOLÍTICO": "#cfcece", "NEOSSOLO QUARTZARÊNICO": "#fffe73", "NITOSSOLO VERMELHO": "#a83800",
 "PLANOSSOLO NÁTRICO": "#89cac7", "PLANOSSOLO HÁPLICO": "#b5d6ae", "VERTISSOLO HIDROMÓRFICO": "#9eaa85", "VERTISSOLO EBÂNICO": "#868f72",
 "VERTISSOLO HÁPLICO": "#c0c091", "AFLORAMENTOS DE ROCHA": "#b4b4b4"}
# ordem da legenda oficial
ORDEM = ("PAd PAe PVd PVef PVe PVAvd PVAva PVAd PVAe CXvd CXve CXbd CXbe MDo MTf MTo MXo GMba GMve GMbd GXk GXn GXvd GXve "
         "GXbd GXbe FTe FXd FXe LAw LAd LAe LVw LVdf LVd LVef LVe LVAw LVAd LVAe TCp RLm RLd RLe RRq RRd RRe RQg RQo NVdf NVd "
         "NVef NVe SNo SXd SXe VGk VGo VEo VXo AR").split()

def titulo(t):
    return " ".join(p.capitalize() if p.upper() == p else p for p in t.split()).replace("Vermelho-amarelo", "Vermelho-Amarelo")

def descricao(d):
    """Texto da legenda da unidade; se veio cortado pelo limite do .dbf, monta pelos componentes."""
    leg = d["Legenda"].strip()
    texto = leg.split(" - ", 1)[1] if " - " in leg else leg
    if len(leg.encode("utf-8")) >= 250:
        comp = [d[f"Solo_{i}"].strip() for i in range(1, 6) if d.get(f"Solo_{i}", "").strip()]
        texto = ("Associação de " + " + ".join(comp)) if len(comp) > 1 else comp[0]
    return " ".join(texto.split())

recs = [x.as_dict() for x in shapefile.Reader(sys.argv[1][:-4]).records()]
por = collections.defaultdict(list)
for d in recs:
    if d["Classe_dom"]:
        por[d["Classe_dom"]].append(d)
assert set(por) == set(ORDEM), set(por) ^ set(ORDEM)
subordens, classes, vistos = [], [], {}
for cod in ORDEM:
    d0 = por[cod][0]
    sub = "AFLORAMENTOS DE ROCHA" if cod == "AR" else f"{d0['C1_Nivel1']} {d0['C1_Nivel2']}"
    if sub not in vistos:
        vistos[sub] = len(subordens)
        subordens.append({"codigo": f"S{len(subordens) + 1}", "nome": "Afloramentos de rocha" if cod == "AR" else titulo(sub),
                          "cor": CORES[sub], "classes": []})
    subordens[vistos[sub]]["classes"].append(cod)
    nums = sorted({int(m.group(1)) for x in por[cod] for m in [re.match(rf"^{cod}(\d+)$", x["Simbolo"])] if m})
    unidades = f"{cod}{nums[0]} a {nums[-1]}" if len(nums) > 1 else (f"{cod}{nums[0]}" if nums else cod)
    nome = "AFLORAMENTOS DE ROCHA" if cod == "AR" else f"{d0['C1_Nivel1']} {d0['C1_Nivel2']} {d0['C1_Nivel3']}"
    classes.append({"codigo": cod, "nome": nome, "unidades": unidades, "subordem": subordens[vistos[sub]]["codigo"]})
unidades = {}
for d in recs:
    if d["Classe_dom"] and d["Simbolo"] not in unidades:
        unidades[d["Simbolo"]] = descricao(d)
json.dump({"subordens": subordens, "classes": classes, "unidades": dict(sorted(unidades.items()))},
          open(sys.argv[2], "w"), ensure_ascii=False, separators=(",", ":"))
print(len(subordens), "subordens,", len(classes), "classes,", len(unidades), "unidades")
