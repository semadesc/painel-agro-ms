"""Coleta o Valor Bruto da Produção Agropecuária (VBP) de Mato Grosso do Sul, publicado pelo MAPA.

O MAPA publica todo mês uma planilha regional (AAAAMMVBPREGIONAL.xlsx) com uma aba por
estado. A aba "MS" traz, para cada produto de lavoura e de pecuária, o VBP dos últimos dez
anos em dois blocos: valores corrigidos pelo IGP-DI do mês de referência e valores nominais.

Este coletor localiza a planilha mais recente nas páginas do MAPA, lê a aba de MS e grava:
  - data/mapa/vbp_ms.csv          referencia, base, grupo, produto, nivel, ano, valor (R$)
  - data/mapa/vbp_metadados.json  mês de referência, endereço da planilha e notas da fonte
Os valores são gravados como publicados; a cada nova planilha o arquivo é substituído,
porque o MAPA revisa todos os anos a cada divulgação.
"""
import csv
import io
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import openpyxl
import requests

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "data" / "mapa"
CAB = {"User-Agent": "Painel Agropecuario SEMADESC"}
PAGINAS = [
    "https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/valor-bruto-da-producao-agropecuaria-vbp",
    "https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/arquivos-vbp/",
]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]


def planilha_mais_recente():
    achados = {}
    for url in PAGINAS:
        r = requests.get(url, headers=CAB, timeout=90)
        r.raise_for_status()
        for href in re.findall(r'href="([^"]+?\.xlsx)"', r.text, re.I):
            m = re.search(r"(\d{6})VBPREGIONAL", href, re.I)
            if not m:
                continue
            if href.startswith("/"):
                href = "https://www.gov.br" + href
            ref = m.group(1)
            # entre duas planilhas do mesmo mês, prefere a que não é cópia
            if ref not in achados or "copy" in achados[ref].lower():
                achados[ref] = href
    if not achados:
        raise RuntimeError("nenhuma planilha regional do VBP encontrada nas páginas do MAPA")
    ref = max(achados)
    return ref, achados[ref]


def numero(v):
    if isinstance(v, (int, float)):
        return float(v)
    return None


def ler_aba_ms(conteudo):
    wb = openpyxl.load_workbook(io.BytesIO(conteudo), read_only=True, data_only=True)
    aba = wb["MS"] if "MS" in wb.sheetnames else None
    if aba is None:
        raise RuntimeError(f"a planilha não tem a aba 'MS' (abas: {', '.join(wb.sheetnames[:12])}...)")
    linhas, notas = [], {"corrigido": [], "nominal": []}
    base, anos, grupo = None, None, None
    for row in aba.iter_rows(values_only=True):
        a = row[0] if row else None
        if not isinstance(a, str):
            continue
        texto = a.strip()
        topo = texto.upper()
        if topo.startswith("VALOR BRUTO NOMINAL"):
            base, anos = "nominal", None
            continue
        if topo.startswith("VALOR BRUTO DA PRODU"):
            base, anos = "corrigido", None
            continue
        if base and topo == "LAVOURAS":
            anos = [int(re.match(r"\d{4}", str(c)).group()) for c in row[1:]
                    if c is not None and re.match(r"\d{4}", str(c))]
            grupo = "Lavouras"
            continue
        if base and (texto.startswith("*") or texto.startswith("Fonte") or topo.startswith("PREÇOS")
                     or topo.startswith("OBS")):
            notas[base].append(texto)
            anos = None
            continue
        if not (base and anos):
            continue
        if topo.startswith("TOTAL LAV.+") or topo.startswith("TOTAL LAV +") or topo.startswith("TOTAL GERAL"):
            g, produto, nivel = "Total", "Total (lavouras e pecuária)", "total"
        elif topo.startswith("TOTAL LAVOURAS"):
            g, produto, nivel = "Lavouras", "Total das lavouras", "total"
            grupo = "Pecuária"  # depois do total das lavouras vêm os produtos da pecuária
        elif topo.startswith("TOTAL PECU"):
            g, produto, nivel = "Pecuária", "Total da pecuária", "total"
        else:
            g, produto = grupo, texto
            nivel = "subproduto" if a.startswith((" ", "\t")) else "produto"
        for ano, v in zip(anos, row[1:1 + len(anos)]):
            valor = numero(v)
            if valor is not None:
                linhas.append({"base": base, "grupo": g, "produto": produto, "nivel": nivel, "ano": ano, "valor": round(valor, 2)})
    if not linhas:
        raise RuntimeError("a aba 'MS' não tem o formato esperado; nenhum valor lido")
    return linhas, notas


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    ref, url = planilha_mais_recente()
    print(f"[mapa] VBP: planilha {ref} em {url}")
    r = requests.get(url, headers=CAB, timeout=180)
    r.raise_for_status()
    linhas, notas = ler_aba_ms(r.content)
    with open(SAIDA / "vbp_ms.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["referencia", "base", "grupo", "produto", "nivel", "ano", "valor"])
        w.writeheader()
        for l in linhas:
            w.writerow({"referencia": ref, **l})
    mes = f"{MESES[int(ref[4:]) - 1]}/{ref[:4]}"
    meta = {
        "referencia": ref,
        "mes_referencia": mes,
        "planilha": url,
        "pagina": PAGINAS[0],
        "notas_corrigido": notas["corrigido"],
        "notas_nominal": notas["nominal"],
        "coletado_em": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }
    (SAIDA / "vbp_metadados.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  vbp_ms.csv: {len(linhas)} linhas; referência {mes}")


if __name__ == "__main__":
    try:
        main()
    except Exception as erro:
        print(f"  ERRO no VBP: {erro}")
        sys.exit(1)
