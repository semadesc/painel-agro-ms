#!/usr/bin/env bash
# Converte o shapefile do mapa de Potencial de Terras para Irrigação (ZAE-MS) para o arquivo do site.
# Uso: bash ferramentas/zae/irrigacao.sh caminho/IRRIGACAO_MS.shp
# Requer o mapshaper (npm install -g mapshaper). O shapefile original (154 MB) não fica no repositório.
#
# Observações sobre o arquivo recebido:
# - O .prj diz WGS 84 World Mercator, mas as coordenadas estão numa cônica equivalente de Albers centrada em MS
#   (meridiano -54,5°, origem -17°, paralelos -18° e -22°). Os parâmetros foram ajustados pelo contorno do estado
#   (erro em torno de 100 m) e por isso a projeção é declarada abaixo, no lugar do .prj.
# - Classes conforme a legenda oficial do mapa (ver campos.js). Médio⁻: POT_GERAL "Médio", composição 4+3
#   e textura arenosa no 1º componente. Pantanal e ilhas não foram levantados (POT_GERAL "#VALOR!").
# - Polígonos com menos de 0,5 ha (resíduos de digitalização) são descartados; a simplificação usa 120 m.
set -euo pipefail
ENTRADA="${1:?informe o caminho do IRRIGACAO_MS.shp}"
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
mapshaper -i "$ENTRADA" encoding=utf8 name=solos \
  -proj init='+proj=aea +lat_0=-17 +lon_0=-54.5 +lat_1=-18 +lat_2=-22 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs' \
  -filter 'AREA >= 0.5' \
  -require "$AQUI/campos.js" alias=C \
  -each 'esp = Unidade == "Pantanal" ? 8 : Unidade == "Ilha" ? 9 : Unidade == "Água" ? 10 : Unidade == "Área urbana" ? 11 : null; p = esp != null ? esp : (C.medioMenos(POT_GERAL, CT_UM, this.properties["1_Comp_Tex"]) ? 4 : (C.POT[POT_GERAL] != null ? C.POT[POT_GERAL] : 0)); r = C.REL[FASE_DECLI] != null ? C.REL[FASE_DECLI] : 0; u = Unidade == "Área urbana" ? "Área urbana de " + Descricao : Unidade; a = Math.round(AREA)' \
  -filter-fields p,r,u,a \
  -simplify interval=120 keep-shapes planar \
  -dissolve + name=contorno \
  -proj wgs84 target=* \
  -o "$RAIZ/src/data/zae_irrigacao.json" format=topojson target=* quantization=100000
# descrição de cada unidade de mapeamento de solos
python3 - "$ENTRADA" "$RAIZ/src/data/zae_unidades.json" <<'PY'
import json, sys, shapefile
r = shapefile.Reader(sys.argv[1][:-4], encoding="utf-8")
especiais = {"Água", "Área urbana", "Pantanal", "Ilha"}
d = {}
for x in r.records():
    x = x.as_dict()
    if x["Unidade"] not in especiais:
        d.setdefault(x["Unidade"], " ".join(x["Descricao"].split()))
json.dump(dict(sorted(d.items())), open(sys.argv[2], "w"), ensure_ascii=False, separators=(",", ":"))
PY
