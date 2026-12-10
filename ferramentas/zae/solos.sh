#!/usr/bin/env bash
# Converte o mapa de solos do ZAE-MS (SOLOS_MS.shp, SIRGAS 2000) para os arquivos do site.
# Uso: bash ferramentas/zae/solos.sh caminho/SOLOS_MS.shp
# Requer mapshaper (npm) e pyshp (pip). Área de cada polígono calculada na cônica equivalente de Albers.
set -euo pipefail
ENTRADA="${1:?informe o caminho do SOLOS_MS.shp}"
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
mapshaper -i "$ENTRADA" encoding=utf8 name=solos \
  -proj '+proj=aea +lat_0=-17 +lon_0=-54.5 +lat_1=-18 +lat_2=-22 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs' \
  -require "$AQUI/campos_solos.js" alias=C \
  -each 'a = Math.round(this.area / 10000); c = C.ESP[Simbolo] || Classe_dom; s = Simbolo' \
  -filter 'a >= 1' \
  -filter-fields c,s,a \
  -simplify interval=120 keep-shapes planar \
  -dissolve + name=contorno \
  -proj wgs84 target=* \
  -o "$RAIZ/src/data/zae_solos.json" format=topojson target=* quantization=100000
python3 "$AQUI/legenda_solos.py" "$ENTRADA" "$RAIZ/src/data/zae_solos_legenda.json"
