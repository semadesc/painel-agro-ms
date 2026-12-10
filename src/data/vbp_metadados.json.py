"""Metadados da planilha do VBP usada (mês de referência, endereço e notas do MAPA)."""
import sys
from pathlib import Path

arq = Path(__file__).resolve().parents[2] / "data" / "mapa" / "vbp_metadados.json"
sys.stdout.write(arq.read_text(encoding="utf-8") if arq.exists() else "{}")
