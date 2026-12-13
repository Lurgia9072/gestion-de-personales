#!/usr/bin/env bash
# Genera el informe en dos pasadas: la primera calcula el número de página de cada título,
# figura y tabla (renderizando con LibreOffice) y la segunda rellena los índices.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
PLANTILLA="${1:?Ruta de la plantilla .docx}"
SALIDA="${2:-$DIR/../Informe_Final_Gestion_de_Personales_Grupo5.docx}"
TMP="$(mktemp -d)"
python3 "$DIR/generar_informe.py" "$PLANTILLA" "$TMP/p1.docx"
soffice --headless --convert-to pdf --outdir "$TMP" "$TMP/p1.docx" >/dev/null 2>&1
python3 "$DIR/calcular_paginas.py" "$TMP/p1.pdf" "$TMP/p1.meta.json" "$TMP/paginas.json"
python3 "$DIR/generar_informe.py" "$PLANTILLA" "$TMP/p2.docx" "$TMP/paginas.json"
soffice --headless --convert-to pdf --outdir "$TMP" "$TMP/p2.docx" >/dev/null 2>&1
python3 "$DIR/calcular_paginas.py" "$TMP/p2.pdf" "$TMP/p2.meta.json" "$TMP/paginas2.json"
cmp -s <(python3 -c "import json,sys;print(sorted(json.load(open('$TMP/paginas.json')).items()))") \
       <(python3 -c "import json,sys;print(sorted(json.load(open('$TMP/paginas2.json')).items()))") \
  || { echo "Paginación cambió; tercera pasada"; python3 "$DIR/generar_informe.py" "$PLANTILLA" "$TMP/p2.docx" "$TMP/paginas2.json"; soffice --headless --convert-to pdf --outdir "$TMP" "$TMP/p2.docx" >/dev/null 2>&1; }
cp "$TMP/p2.docx" "$SALIDA"
cp "$TMP/p2.pdf" "${SALIDA%.docx}.pdf"
echo "Generado: $SALIDA"
