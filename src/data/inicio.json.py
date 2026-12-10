"""Resumo para a página inicial: valores publicados pelas fontes, sem cálculo.

- ficha da safra (SIGA-MS): total do estado na safra mais recente de cada cultura e na estimativa
- valores municipais da safra mais recente de soja e de milho, para o mapa da página inicial
- preço de referência e custo de produção mais recentes (Aprosoja/MS)
- período mais recente das demais fontes (IBGE, CONAB e MAPA)
"""
import csv
import glob
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

DADOS = Path(__file__).resolve().parents[2] / "data"


def ler(caminho):
    arq = DADOS / caminho
    if not arq.exists():
        return []
    with open(arq, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


VAR = {"Área plantada": "area", "Produção": "producao", "Produtividade": "produtividade"}

# ---- SIGA-MS: ficha do estado ----
estado = ler("aprosoja/siga_estado.csv")
ficha = []
for cultura in ["Soja", "Milho"]:
    linhas = [l for l in estado if l["cultura"] == cultura and num(l["valor"]) is not None]
    for estimativa in ["não", "sim"]:
        safras = sorted({l["safra"] for l in linhas if l["estimativa"] == estimativa})
        if not safras:
            continue
        safra = safras[-1]
        reg = {"cultura": cultura, "safra": safra, "estimativa": estimativa == "sim"}
        for l in linhas:
            if l["safra"] == safra and l["estimativa"] == estimativa:
                reg[VAR[l["variavel"]]] = num(l["valor"])
        ficha.append(reg)
# ordem: safras com levantamento primeiro, depois as estimativas
ficha.sort(key=lambda r: (r["estimativa"], ["Soja", "Milho"].index(r["cultura"])))

# ---- SIGA-MS: valores municipais da safra mais recente (sem estimativa) ----
municipios = ler("aprosoja/siga_municipios.csv")
mapa = {}
for cultura in ["Soja", "Milho"]:
    linhas = [l for l in municipios if l["cultura"] == cultura and l["estimativa"] == "não" and num(l["valor"]) is not None]
    if not linhas:
        continue
    safra = max(l["safra"] for l in linhas)
    valores = {}
    for l in linhas:
        if l["safra"] == safra:
            valores.setdefault(l["cod_ibge"], {})[VAR[l["variavel"]]] = num(l["valor"])
    mapa[cultura] = {"safra": safra, "valores": valores}
safras_siga = sorted({l["safra"] for l in municipios})

# ---- SIGA-MS: uso e ocupação do solo (1ª e 2ª safra) para o mapa da página inicial ----
uso = ler("aprosoja/uso_solo_municipios.csv")
safras_uso = sorted({l["safra"] for l in uso})
cods = sorted({l["cod_ibge"] for l in uso})
pos = {c: i for i, c in enumerate(cods)}
valores_uso = {}
for l in uso:
    chave = f'{l["safra"]}|{l["periodo"]}|{l["classe"]}'
    valores_uso.setdefault(chave, [None] * len(cods))[pos[l["cod_ibge"]]] = num(l["area_ha"])
# produção e produtividade de soja (1ª safra) e milho (2ª safra), nas mesmas safras
producao_uso = {}
for l in municipios:
    if l["estimativa"] == "não" and l["safra"] in safras_uso and l["variavel"] in ("Produção", "Produtividade") and l["cod_ibge"] in pos:
        chave = f'{l["safra"]}|{l["cultura"]}|{VAR[l["variavel"]]}'
        producao_uso.setdefault(chave, [None] * len(cods))[pos[l["cod_ibge"]]] = num(l["valor"])
# totais do estado publicados pelo SIGA-MS (soja e milho 2ª safra)
estado_uso = {}
for l in estado:
    if l["estimativa"] == "não" and l["safra"] in safras_uso:
        estado_uso.setdefault(f'{l["safra"]}|{l["cultura"]}', {})[VAR[l["variavel"]]] = num(l["valor"])

# ---- Aprosoja/MS: preço de referência e custo ----
indicadores = ler("aprosoja/custo_indicadores.csv")
precos, custos = {}, {}
for l in indicadores:
    if l["indicador"].startswith("Preço de referência"):
        precos[l["cultura"]] = {"valor": num(l["valor"]), "data": l["referencia"], "safra": l["safra"]}
    if l["indicador"] == "Custo total":
        atual = custos.get(l["cultura"])
        if atual is None or l["safra"] > atual["safra"]:
            custos[l["cultura"]] = {"valor": num(l["valor"]), "safra": l["safra"]}
medias = ler("aprosoja/precos_medias.csv")
ultima_cotacao = max((l["data"] for l in medias), default=None)


# ---- IBGE, CONAB e MAPA ----
def ultimo(pasta):
    arqs = sorted(glob.glob(str(DADOS / pasta / "*.csv")))
    return Path(arqs[-1]).stem.rsplit("_", 1)[-1] if arqs else None


conab = ler("conab/serie_historica_graos.csv")
anos_conab = sorted({l.get("ano_agricola", "") for l in conab if l.get("ano_agricola")})
meta_vbp = DADOS / "mapa" / "vbp_metadados.json"
vbp = json.loads(meta_vbp.read_text(encoding="utf-8")) if meta_vbp.exists() else {}
lspa = ultimo("ibge/lspa/estimativa_safra")

ms = timezone(timedelta(hours=-4))
print(json.dumps({
    "gerado_em": datetime.now(ms).strftime("%d/%m/%Y"),
    "siga": {"ficha": ficha, "mapa": mapa, "primeira_safra": safras_siga[0] if safras_siga else None,
             "ultima_safra": safras_siga[-1] if safras_siga else None},
    "uso": {"safras": safras_uso, "municipios": cods, "area": valores_uso, "producao": producao_uso, "estado": estado_uso},
    "precos": precos,
    "ultima_cotacao": ultima_cotacao,
    "custos": custos,
    "outras": {
        "pam": ultimo("ibge/pam/lavouras"),
        "ppm": ultimo("ibge/ppm/rebanhos"),
        "pevs": ultimo("ibge/pevs/area_silvicultura"),
        "lspa": f"{lspa[4:]}/{lspa[:4]}" if lspa else None,
        "conab": anos_conab[-1] if anos_conab else None,
        "vbp": vbp.get("mes_referencia"),
    },
}, ensure_ascii=False))
