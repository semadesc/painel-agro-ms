"""Uso temporário: localiza o painel de uso e ocupação do solo da Aprosoja/MS e seus arquivos de dados."""
import re
import sys
from pathlib import Path

import requests

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (painel SEMADESC)"}
B = "https://paineis.aprosojams.org.br"
log = []


def get(url):
    try:
        return requests.get(url, headers=UA, timeout=90)
    except Exception as e:
        log.append(f"  falha {url}: {e}")
        return None


r = get(B + "/")
log.append(f"raiz {r.status_code if r else '-'} {len(r.content) if r else 0}")
hrefs = sorted(set(re.findall(r'href="([^"]+)"', r.text))) if r else []
(OUT / "raiz.html").write_bytes(r.content if r else b"")
log += ["href " + h for h in hrefs]
paineis = set()
for h in hrefs:
    m = re.match(r'(?:https://paineis\.aprosojams\.org\.br)?/?([a-z0-9-]+)/?(?:index\.html)?$', h)
    if m:
        paineis.add(m.group(1))
paineis |= {"uso-solo", "uso-do-solo", "uso-ocupacao", "uso-e-ocupacao", "uso-ocupacao-solo", "sigaweb", "siga", "mapeamento"}
for p in sorted(paineis):
    r = get(f"{B}/{p}/")
    if not r:
        continue
    log.append(f"== painel {p} {r.status_code} {len(r.content)}")
    if r.status_code != 200 or len(r.content) < 500:
        continue
    t = re.search(r"<title>(.*?)</title>", r.text, re.S)
    log.append("  titulo " + (t.group(1).strip() if t else ""))
    if len(r.content) < 20_000_000:
        (OUT / f"{p}__index.html").write_bytes(r.content)
    refs = sorted(set(re.findall(r'(?:src|href)="([^"]+\.(?:js|json|csv|geojson|xlsx|pdf)[^"]*)"', r.text)))
    log += ["  ref " + x for x in refs]
    externos = sorted(set(re.findall(r'https?://[a-zA-Z0-9./_?=&%-]+', r.text)))
    log += ["  url " + x for x in externos if "aprosojams" not in x or "paineis" not in x][:40]
    for x in refs:
        if x.startswith("http"):
            continue
        rr = get(f"{B}/{p}/{x}")
        if rr is None:
            continue
        log.append(f"  get {x} {rr.status_code} {len(rr.content)}")
        if rr.status_code == 200 and len(rr.content) < 20_000_000:
            (OUT / f"{p}__{Path(x.split('?')[0]).name}").write_bytes(rr.content)
    for f in list(OUT.glob(f"{p}__*.js")):
        txt = f.read_text(errors="ignore")
        for m in sorted(set(re.findall(r'fetch\(\s*[\'"`]([^\'"`]+)[\'"`]', txt))):
            log.append(f"  fetch {m}")
            if not m.startswith("http"):
                rr = get(f"{B}/{p}/{m}")
                if rr is None:
                    continue
                log.append(f"  get {m} {rr.status_code} {len(rr.content)}")
                if rr.status_code == 200 and len(rr.content) < 20_000_000:
                    (OUT / f"{p}__{Path(m.split('?')[0]).name}").write_bytes(rr.content)
        for m in sorted(set(re.findall(r"(safrinha|2ª safra|1ª safra|segunda safra|primeira safra|Milho[^\"'<]{0,30})", txt, re.I)))[:20]:
            log.append(f"  termo {m}")

# capturas dos painéis de uso do solo e de produtividade
try:
    from playwright.sync_api import sync_playwright
    alvos = [p for p in sorted(paineis) if (OUT / f"{p}__index.html").exists() and re.search(r"uso|solo|ocupa|siga|produtividade", p)]
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        for p in alvos:
            pg = nav.new_page(viewport={"width": 1366, "height": 900})
            try:
                pg.goto(f"{B}/{p}/", wait_until="networkidle", timeout=90000)
                pg.wait_for_timeout(6000)
                pg.screenshot(path=str(OUT / f"tela_{p}.png"), full_page=True)
                textos = pg.evaluate("() => document.body.innerText")
                (OUT / f"texto_{p}.txt").write_text(textos, encoding="utf-8")
            except Exception as e:
                log.append(f"captura {p}: {e}")
            pg.close()
        nav.close()
except Exception as e:
    log.append(f"capturas: {e}")
(OUT / "log.txt").write_text("\n".join(log), encoding="utf-8")
