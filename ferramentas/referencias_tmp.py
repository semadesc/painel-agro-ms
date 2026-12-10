"""Uso temporário: capturas de referência e inspeção das fontes novas."""
import json, re, sys, traceback
from pathlib import Path
import requests
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
log = []
UA = {"User-Agent": "Mozilla/5.0 (painel SEMADESC)"}

# 1) Capturas dos painéis da Aprosoja/MS (referência de qualidade)
with sync_playwright() as p:
    nav = p.chromium.launch()
    for nome in ["produtividade", "preco-diario", "custo-producao", "vbp"]:
        for larg, suf in [(1366, ""), (390, "_celular")]:
            try:
                pg = nav.new_page(viewport={"width": larg, "height": 900})
                pg.goto(f"https://paineis.aprosojams.org.br/{nome}/", wait_until="networkidle", timeout=90000)
                pg.wait_for_timeout(5000)
                pg.screenshot(path=str(OUT / f"aprosoja_{nome}{suf}.png"), full_page=True)
                pg.close()
            except Exception as e:
                log.append(f"captura {nome}{suf}: {e}")
    nav.close()

# 2) Dados de custo e VBP da Aprosoja (estrutura completa)
for nome in ["custo-producao", "vbp"]:
    try:
        r = requests.get(f"https://paineis.aprosojams.org.br/{nome}/dados.json", headers=UA, timeout=60)
        (OUT / f"{nome}.json").write_bytes(r.content)
    except Exception as e:
        log.append(f"json {nome}: {e}")

# 3) VBP no MAPA: links e estrutura das planilhas
paginas = [
    "https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/valor-bruto-da-producao-agropecuaria-vbp",
    "https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/arquivos-vbp/",
]
links = set()
for url in paginas:
    try:
        r = requests.get(url, headers=UA, timeout=60)
        log.append(f"== pagina {url} {r.status_code} {len(r.content)}")
        (OUT / ("mapa_" + re.sub(r"\W+", "_", url)[-60:] + ".html")).write_bytes(r.content)
        for h in re.findall(r'href="([^"]+)"', r.text):
            if re.search(r"vbp|\.xls|arquivos", h, re.I):
                if h.startswith("/"):
                    h = "https://www.gov.br" + h
                links.add(h)
    except Exception as e:
        log.append(f"pagina {url}: {e}")
for h in sorted(links):
    log.append(f"link {h}")
import openpyxl, io
planilhas = [h for h in sorted(links) if re.search(r"\.xlsx?($|\?|/view|/@@download)", h, re.I)]
for h in planilhas[:12]:
    try:
        r = requests.get(h, headers=UA, timeout=120)
        log.append(f"== planilha {h} {r.status_code} {r.headers.get('content-type')} {len(r.content)}")
        if r.status_code != 200 or len(r.content) < 1000:
            continue
        wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=True, data_only=True)
        for ws in wb.worksheets[:8]:
            log.append(f"  aba '{ws.title}' {ws.max_row}x{ws.max_column}")
            for i, row in enumerate(ws.iter_rows(values_only=True)):
                if i >= 14: break
                vals = [str(v)[:22] for v in row[:16] if v is not None]
                if vals: log.append("    " + " | ".join(vals))
    except Exception as e:
        log.append(f"planilha {h}: {e}")
(OUT / "log.txt").write_text("\n".join(log), encoding="utf-8")
