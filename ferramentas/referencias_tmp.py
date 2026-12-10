"""Uso temporário: estrutura do bloco de MS na planilha regional do VBP (MAPA)."""
import io, re, sys
from pathlib import Path
import requests, openpyxl
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
log = []
URL = "https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/valor-bruto-da-producao-agropecuaria-vbp/202610VBPREGIONAL.xlsx"
r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=180)
log.append(f"{r.status_code} {len(r.content)}")
wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=False, data_only=True)
log.append("abas: " + " | ".join(ws.title for ws in wb.worksheets))
ws = wb["VBP UFs"]
log.append(f"VBP UFs {ws.max_row}x{ws.max_column}")
pos = [(c.row, c.column) for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.strip().upper() == "MATO GROSSO DO SUL"]
log.append(f"MS em {pos}")
for (lin, col) in pos[:1]:
    for rr in range(max(1, lin - 2), lin + 48):
        vals = [ws.cell(rr, cc).value for cc in range(col - 1, col + 13)]
        log.append(f"{rr}: " + " | ".join("" if v is None else str(v)[:18] for v in vals))
notas = set()
for row in ws.iter_rows():
    for c in row:
        if isinstance(c.value, str) and ("*" in c.value or "IGP" in c.value.upper() or "fonte" in c.value.lower()):
            notas.add(c.value.strip()[:200])
log.append("NOTAS: " + " || ".join(sorted(notas)[:12]))
for nome in wb.sheetnames:
    if nome.startswith("Resumo"):
        w = wb[nome]
        for row in w.iter_rows(values_only=True):
            if row and row[0] in ("REGIÃO-UF's / Produto", "MS") or (row and isinstance(row[0], str) and "Produto" in row[0]):
                log.append(f"{nome}: " + " | ".join("" if v is None else str(v)[:16] for v in row[:40]))
(OUT / "log.txt").write_text("\n".join(log), encoding="utf-8")
