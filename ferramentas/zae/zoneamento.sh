#!/usr/bin/env bash
# Converte o mapa do zoneamento agroecológico do ZAE-MS para blocos de imagem (XYZ) do site.
# Uso: bash ferramentas/zae/zoneamento.sh "caminho/ZONEAMENTO AGROECOLOGICO.shp"
# Requer GDAL (gdal_rasterize, gdaldem, gdal2tiles.py), pngquant, Python com pyshp, numpy e Pillow.
# O mapa veio de uma grade de cerca de 30 m (célula de 0,000283357572364°); ela é refeita aqui, exatamente,
# e os blocos vão do nível 6 ao 11. As APPs são faixas estreitas demais para polígonos leves na web.
set -euo pipefail
ENTRADA="${1:?informe o caminho do shapefile do zoneamento}"
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
TMP="$(mktemp -d)"
gdal_rasterize -q -a DN -te -58.168728169170556 -24.068460517298455 -50.92299168631875 -17.166720127293317 \
  -ts 25571 24357 -ot Byte -a_nodata 0 -init 0 -co COMPRESS=DEFLATE -co TILED=YES -co BIGTIFF=IF_SAFER "$ENTRADA" "$TMP/zon.tif"
gdaldem color-relief -q -of VRT -alpha -exact_color_entry "$TMP/zon.tif" "$AQUI/cores_zoneamento.txt" "$TMP/zon_rgba.vrt"
SAIDA="$RAIZ/estatico/blocos/zae-zoneamento"
rm -rf "$SAIDA"
gdal2tiles.py --xyz -z 6-11 -r average -w none -x --processes=2 -q "$TMP/zon_rgba.vrt" "$SAIDA"
python3 "$AQUI/despremultiplicar.py" "$SAIDA"
find "$SAIDA" -name "*.png" -print0 | xargs -0 -P 2 -n 64 pngquant --quality=60-95 --speed 1 --nofs --force --ext .png --skip-if-larger || true
# índice dos blocos e área de cada classe (campo AREA do arquivo original, em hectares)
python3 - "$ENTRADA" "$SAIDA" "$RAIZ/src/data/zae_zoneamento.json" <<'PY'
import glob, json, os, sys, shapefile
r = shapefile.Reader(sys.argv[1][:-4], encoding="cp1252")
area = {str(x["DN"]): round(x["AREA"]) for x in r.records()}
blocos = sorted(os.path.relpath(f, sys.argv[2])[:-4] for f in glob.glob(f"{sys.argv[2]}/*/*/*.png"))
json.dump({"zMin": 6, "zMax": 11, "area": area, "blocos": blocos}, open(sys.argv[3], "w"), separators=(",", ":"))
print(len(blocos), "blocos")
PY
rm -rf "$TMP"
