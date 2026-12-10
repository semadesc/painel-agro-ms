"""Abre cada página do site montado (dist/) num navegador e salva capturas e erros.

Uso (com o site servido em http://localhost:8000): python ferramentas/previa.py previa/
Também testa interações básicas (clique no mapa, troca de controles) e registra erros.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGINAS = ["index", "municipio", "uso-solo", "siga", "precos", "custo", "lavouras", "pecuaria", "florestas", "lspa", "conab", "vbp", "zae-zoneamento", "zae-solos", "zae-irrigacao", "dados"]
saida = Path(sys.argv[1])
saida.mkdir(parents=True, exist_ok=True)
log = []


def coletar_erros(pg, nome, erros):
    erros_tela = pg.eval_on_selector_all(".observablehq--error", "els => els.map(e => e.textContent)")
    log.append(f"== {nome}")
    log.extend(erros)
    log.extend(f"erro na célula: {t}" for t in erros_tela)


with sync_playwright() as p:
    nav = p.chromium.launch()
    for largura, sufixo in [(1366, ""), (390, "_celular")]:
        pg = nav.new_page(viewport={"width": largura, "height": 900})
        erros = []
        pg.on("pageerror", lambda e: erros.append(f"pageerror: {e}"))
        pg.on("console", lambda m: erros.append(f"console.{m.type}: {m.text}") if m.type in ("error", "warning") else None)
        for nome in PAGINAS:
            erros.clear()
            pg.goto(f"http://localhost:8000/{nome}.html", wait_until="networkidle")
            pg.wait_for_timeout(6000)
            pg.screenshot(path=str(saida / f"{nome}{sufixo}.png"), full_page=True)
            coletar_erros(pg, f"{nome}{sufixo}", erros)
        # interações na página do SIGA-MS (só no computador)
        if not sufixo:
            try:
                erros.clear()
                pg.goto("http://localhost:8000/siga.html", wait_until="networkidle")
                pg.wait_for_timeout(5000)
                pg.click(".segmentado-opcoes button:has-text('Milho')")
                pg.wait_for_timeout(1500)
                pg.click(".segmentado-opcoes button:has-text('Produtividade')")
                pg.wait_for_timeout(1500)
                caminhos = pg.query_selector_all(".mapa svg path")
                if len(caminhos) > 20:
                    caminhos[20].click()
                    pg.wait_for_timeout(2000)
                pg.screenshot(path=str(saida / "siga_interacao.png"), full_page=True)
                coletar_erros(pg, "siga_interacao", erros)
            except Exception as e:
                log.append(f"== siga_interacao: falhou {e}")
            try:
                erros.clear()
                pg.goto("http://localhost:8000/index.html", wait_until="networkidle")
                pg.wait_for_timeout(5000)
                pg.click(".explorador-controles .segmentado-opcoes button:has-text('2ª safra')")
                pg.wait_for_timeout(1500)
                pg.select_option(".explorador-controles label.selecao:nth-of-type(2) select", label="Sorgo")
                pg.wait_for_timeout(2000)
                pg.screenshot(path=str(saida / "index_sorgo.png"), full_page=False)
                coletar_erros(pg, "index_sorgo", erros)
            except Exception as e:
                log.append(f"== index_sorgo: falhou {e}")
            try:
                erros.clear()
                pg.goto("http://localhost:8000/municipio.html?municipio=5005400", wait_until="networkidle")
                pg.wait_for_timeout(6000)
                pg.screenshot(path=str(saida / "municipio_maracaju.png"), full_page=True)
                coletar_erros(pg, "municipio_maracaju", erros)
            except Exception as e:
                log.append(f"== municipio_maracaju: falhou {e}")
        pg.close()
    nav.close()
(saida / "log.txt").write_text("\n".join(log), encoding="utf-8")
print("\n".join(log))
