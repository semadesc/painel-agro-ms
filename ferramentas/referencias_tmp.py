"""Uso temporário: estrutura do bloco de MS na planilha regional do VBP (MAPA)."""
import io, sys
from pathlib import Path
import requests, openpyxl
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
log = []
try:
    URL = "https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/valor-bruto-da-producao-agropecuaria-vbp/202610VBPREGIONAL.xlsx"
    r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=180)
    log.append(f"{r.status_code} {len(r.content)}")
    wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=False, data_only=True)
    log.append("abas: " + " | ".join(f"{ws.title} ({ws.max_row}x{ws.max_column})" for ws in wb.worksheets))
    for ws in wb.worksheets:
        pos = [(c.row, c.column) for row in ws.iter_rows() for c in row
               if isinstance(c.value, str) and c.value.strip().upper() in ("MATO GROSSO DO SUL", "MS")]
        if not pos:
            continue
        log.append(f"== aba {ws.title}: MS em {pos[:6]}")
        lin, col = pos[0]
        if ws.title.upper().startswith("VBP UF") or "UF" in ws.title.upper() and ws.max_row > 300:
            for rr in range(max(1, lin - 3), lin + 50):
                vals = [ws.cell(rr, cc).value for cc in range(max(1, col - 1), col + 14)]
                log.append(f"{rr}: " + " | ".join("" if v is None else str(v)[:16] for v in vals))
        else:
            for rr in sorted({max(1, lin - 6), max(1, lin - 5), max(1, lin - 4), max(1, lin - 3), lin}):
                vals = [ws.cell(rr, cc).value for cc in range(1, min(ws.max_column, 30) + 1)]
                log.append(f"{rr}: " + " | ".join("" if v is None else str(v)[:14] for v in vals))
    notas = set()
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for v in row:
                if isinstance(v, str) and (v.strip().startswith("*") or "IGP" in v.upper() or "Fonte" in v):
                    notas.add(f"[{ws.title}] {v.strip()[:220]}")
    log.append("NOTAS:\n" + "\n".join(sorted(notas)[:25]))
except Exception as e:
    import traceback; log.append(traceback.format_exc())
finally:
    (OUT / "log.txt").write_text("\n".join(log), encoding="utf-8")
