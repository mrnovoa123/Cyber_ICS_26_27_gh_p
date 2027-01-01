#!/usr/bin/env bash
# Busca en un servidor PROPIO lo que un buscador podría acabar indexando.
# Uso: ./revisa_exposicion.sh http://172.21.10.30
set -u
base=${1:?Falta la dirección, p. ej. http://172.21.10.30}
case "$base" in
  http://172.21.10.*|http://127.0.0.1*) ;;
  *) echo "Solo para el laboratorio (172.21.10.0/24)"; exit 2 ;;
esac

# ruta | texto que demuestra que es el fichero real y no una página de error
pruebas='/.env|PASSWORD
/.git/HEAD|ref:
/copia.sql|CREATE TABLE
/debug.log|ERROR
/docs/|Index of'

while IFS='|' read -r ruta senal; do
  cuerpo=$(mktemp)
  codigo=$(curl -s -m 5 -o "$cuerpo" -w '%{http_code}' "$base$ruta")
  if [ "$codigo" = 200 ] && grep -aqi -- "$senal" "$cuerpo"; then estado="EXPUESTO"; else estado="ok"; fi
  printf '%-9s %s  %s\n' "$estado" "$codigo" "$ruta"
  rm -f "$cuerpo"
done <<< "$pruebas"
