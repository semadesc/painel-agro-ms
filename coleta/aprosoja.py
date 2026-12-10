"""Coleta os dados dos painéis da Aprosoja/MS (SIGA-MS, preços e custo de produção), com autorização da entidade.

Fontes (arquivos de dados que os próprios painéis carregam):
  - produtividade (SIGA-MS): https://paineis.aprosojams.org.br/produtividade/dados.js
  - preço diário:            https://paineis.aprosojams.org.br/preco-diario/dados.json
  - custo de produção:       https://paineis.aprosojams.org.br/custo-producao/dados.json
  - uso e ocupação do solo:  https://paineis.aprosojams.org.br/sigaweb/municipal.js (SIGA-WEB, licença CC BY-NC 4.0)

Saída em data/aprosoja/:
  - siga_municipios.csv     safra, estimativa, cod_ibge, municipio, cultura, variavel, unidade, valor
  - siga_estado.csv         safra, estimativa, cultura, variavel, unidade, valor
  - precos_medias.csv       data, cod_ibge, praca, produto, preco   (média das fontes, como publicada)
  - precos_fontes.csv       data, cod_ibge, praca, produto, fonte, preco
  - custo_composicao.csv    cultura, safra, grupo, item, valor      (R$ por hectare)
  - custo_total.csv         cultura, safra, valor                   (R$ por hectare)
  - custo_indicadores.csv   cultura, safra, indicador, valor, unidade, referencia
  - uso_solo_municipios.csv safra, periodo, cod_ibge, municipio, classe, area_ha (1ª e 2ª safra)
Preços, custos e uso do solo são acumulados: valores antigos que saírem do arquivo da fonte são mantidos.
Nenhum valor é recalculado; apenas a estrutura é convertida para tabela.
"""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "data" / "aprosoja"
BASE = "https://paineis.aprosojams.org.br"
CAB = {"User-Agent": "Painel Agropecuario SEMADESC (coleta autorizada)"}

VARIAVEIS = {"area": ("Área plantada", "Hectares"),
             "producao": ("Produção", "Toneladas"),
             "produtividade": ("Produtividade", "Sacas por hectare")}
CULTURAS = {"soja": "Soja", "milho": "Milho"}
# nomes abreviados usados pela fonte
APELIDOS = {"guialopes": "guialopesdalaguna"}
# nomes das classes de uso do solo no SIGA-WEB -> nomes exibidos (os mesmos da legenda do SIGA-WEB)
CLASSES_USO = {"Cana-de-Açúcar": "Cana-de-açúcar", "Pasto": "Pastagem", "Remanescente": "Vegetação remanescente",
               "Outros": "Outros usos"}


def chave(nome):
    t = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z]", "", t)
    return APELIDOS.get(t, t)


def codigos():
    geo = json.loads((RAIZ / "src" / "data" / "ms_municipios.json").read_text(encoding="utf-8"))
    return {chave(f["properties"]["name"]): f["properties"]["id"] for f in geo["features"]}


def baixar(caminho):
    r = requests.get(f"{BASE}/{caminho}", headers=CAB, timeout=120)
    r.raise_for_status()
    r.encoding = "utf-8"
    return r.text


def objetos_js(texto):
    """Lê as declarações 'const NOME = {...};' de um arquivo .js de dados."""
    dec, objs = json.JSONDecoder(), {}
    for m in re.finditer(r"(?:const|var|let)\s+(\w+)\s*=\s*", texto):
        objs[m.group(1)], _ = dec.raw_decode(texto, m.end())
    return objs


def safra_curta(s):
    a, b = re.search(r"(\d{4})/(\d{4})", s).groups()
    return f"{a}/{b[2:]}"


def gravar(nome, campos, linhas):
    with open(SAIDA / nome, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    print(f"  {nome}: {len(linhas)} linhas")


def acumular(nome, campos, chaves, novas):
    arq = SAIDA / nome
    atuais = {}
    if arq.exists():
        with open(arq, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                atuais[tuple(r[k] for k in chaves)] = r
    for r in novas:
        atuais[tuple(str(r[k]) for k in chaves)] = r
    linhas = sorted(atuais.values(), key=lambda r: tuple(str(r[k]) for k in chaves))
    gravar(nome, campos, linhas)


def produtividade(cods):
    print("[aprosoja] produtividade (SIGA-MS)")
    o = objetos_js(baixar("produtividade/dados.js"))
    estimativas = set(o.get("ESTIMATIVAS", []))
    sem_codigo = set()
    mun, est = [], []

    def linhas_de(registro, safra):
        for k, v in registro.items():
            var, cult = k.rsplit("_", 1)
            if v is None or var not in VARIAVEIS or cult not in CULTURAS:
                continue
            yield {"safra": safra_curta(safra), "estimativa": "sim" if safra in estimativas else "não",
                   "cultura": CULTURAS[cult], "variavel": VARIAVEIS[var][0], "unidade": VARIAVEIS[var][1], "valor": v}

    for municipio, safras in o["ALL"].items():
        cod = cods.get(chave(municipio))
        if not cod:
            sem_codigo.add(municipio)
        for safra, reg in safras.items():
            for l in linhas_de(reg, safra):
                mun.append({**l, "cod_ibge": cod or "", "municipio": municipio})
    for safra, reg in o.get("ESTADO", {}).items():
        est.extend(linhas_de(reg, safra))
    if sem_codigo:
        print("  AVISO: municípios sem código IBGE:", ", ".join(sorted(sem_codigo)))
    gravar("siga_municipios.csv", ["safra", "estimativa", "cod_ibge", "municipio", "cultura", "variavel", "unidade", "valor"], mun)
    gravar("siga_estado.csv", ["safra", "estimativa", "cultura", "variavel", "unidade", "valor"], est)


def precos(cods):
    print("[aprosoja] preço diário")
    p = json.loads(baixar("preco-diario/dados.json"))
    datas, pracas, fontes = p["datas"], p["pracas"], p["fontes"]
    cod = {pr: cods.get(chave(pr), "") for pr in pracas}
    medias, por_fonte = [], []
    # hist: [data, praça, ?, ?, média soja, média milho]; usamos só as médias das fontes
    for r in p.get("hist", []):
        for produto, v in (("Soja", r[4]), ("Milho", r[5])):
            if v is not None:
                medias.append({"data": datas[r[0]], "cod_ibge": cod[pracas[r[1]]], "praca": pracas[r[1]],
                               "produto": produto, "preco": round(v, 4)})
    # atual: [data, praça, [soja por fonte], [milho por fonte]]
    for r in p.get("atual", []):
        for produto, valores in (("Soja", r[2]), ("Milho", r[3])):
            for fonte, v in zip(fontes, valores):
                if v is not None:
                    por_fonte.append({"data": datas[r[0]], "cod_ibge": cod[pracas[r[1]]], "praca": pracas[r[1]],
                                      "produto": produto, "fonte": fonte, "preco": v})
    acumular("precos_medias.csv", ["data", "cod_ibge", "praca", "produto", "preco"], ["data", "praca", "produto"], medias)
    acumular("precos_fontes.csv", ["data", "cod_ibge", "praca", "produto", "fonte", "preco"],
             ["data", "praca", "produto", "fonte"], por_fonte)


def custo():
    print("[aprosoja] custo de produção")
    c = json.loads(baixar("custo-producao/dados.json"))
    data_preco = c.get("data_preco", "")
    composicao, totais, indicadores = [], [], []
    for chave_cult, d in c["culturas"].items():
        cultura = CULTURAS.get(chave_cult, chave_cult.capitalize())
        at, ant = d["safra_at"], d["safra_ant"]
        for item, v_at, v_ant in zip(d["cats"], d["v_at"], d["v_ant"]):
            if v_at is not None:
                composicao.append({"cultura": cultura, "safra": at, "grupo": "Composição do custo", "item": item, "valor": v_at})
            if v_ant is not None:
                composicao.append({"cultura": cultura, "safra": ant, "grupo": "Composição do custo", "item": item, "valor": v_ant})
        for item, v in d.get("outros_vars", []):
            if v is not None:
                composicao.append({"cultura": cultura, "safra": at, "grupo": "Detalhe de outros variáveis", "item": item, "valor": v})
        h = d.get("historico", {})
        for safra, v in zip(h.get("safras", []), h.get("custos", [])):
            if v is not None:
                totais.append({"cultura": cultura, "safra": safra, "valor": v})
        k = d.get("kpis", {})
        for indicador, campo, unidade, ref in [
            ("Custo total", "custo_ha", "R$ por hectare", ""),
            ("Custo por saca", "custo_sc", "R$ por saca de 60 kg", ""),
            ("Produtividade de referência", "prod", "Sacas por hectare", ""),
            ("Preço de referência (média das praças de MS)", "preco", "R$ por saca de 60 kg", data_preco),
        ]:
            if k.get(campo) is not None:
                indicadores.append({"cultura": cultura, "safra": at, "indicador": indicador,
                                    "valor": round(k[campo], 4), "unidade": unidade, "referencia": ref})
    acumular("custo_composicao.csv", ["cultura", "safra", "grupo", "item", "valor"], ["cultura", "safra", "grupo", "item"], composicao)
    acumular("custo_total.csv", ["cultura", "safra", "valor"], ["cultura", "safra"], totais)
    acumular("custo_indicadores.csv", ["cultura", "safra", "indicador", "valor", "unidade", "referencia"],
             ["cultura", "safra", "indicador"], indicadores)


def uso_solo(cods):
    print("[aprosoja] uso e ocupação do solo (SIGA-WEB)")
    o = objetos_js(baixar("sigaweb/municipal.js"))
    nomes = {cod: nome for nome, cod in nomes_por_codigo().items()}
    linhas = []
    for cod, d in o["MUNI"].items():
        for periodo, chave_uso, chave_anos in [("1ª safra", "uso1", "anos1"), ("2ª safra", "uso2", "anos2")]:
            anos = d.get(chave_anos) or []
            for classe, valores in (d.get(chave_uso) or {}).items():
                for safra, v in zip(anos, valores):
                    if v is None:
                        continue
                    linhas.append({"safra": safra_curta(safra), "periodo": periodo, "cod_ibge": cod,
                                   "municipio": nomes.get(cod, d.get("nome", "")), "classe": CLASSES_USO.get(classe, classe),
                                   "area_ha": v})
    if not linhas:
        raise RuntimeError("municipal.js sem dados de uso do solo")
    acumular("uso_solo_municipios.csv", ["safra", "periodo", "cod_ibge", "municipio", "classe", "area_ha"],
             ["safra", "periodo", "cod_ibge", "classe"], linhas)


def nomes_por_codigo():
    geo = json.loads((RAIZ / "src" / "data" / "ms_municipios.json").read_text(encoding="utf-8"))
    return {f["properties"]["name"]: str(f["properties"]["id"]) for f in geo["features"]}


if __name__ == "__main__":
    SAIDA.mkdir(parents=True, exist_ok=True)
    cods = codigos()
    partes = sys.argv[1:] or ["produtividade", "precos", "custo", "uso"]
    falhas = []
    for parte, funcao in [("produtividade", lambda: produtividade(cods)), ("precos", lambda: precos(cods)), ("custo", custo),
                          ("uso", lambda: uso_solo(cods))]:
        if parte in partes:
            try:
                funcao()
            except Exception as erro:  # uma parte com problema não impede as outras
                print(f"  ERRO em {parte}: {erro}")
                falhas.append(parte)
    if falhas:
        sys.exit(1)
