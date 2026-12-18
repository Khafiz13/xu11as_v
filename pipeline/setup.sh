#!/bin/bash
# Prepares a work dir: Natural Earth data + fonts check. usage: setup.sh WORKDIR
set -e; W="$1"; mkdir -p "$W/ne" "$W/out" /tmp/ne_cache; cd /tmp/ne_cache
for f in cultural/ne_10m_admin_0_countries cultural/ne_10m_admin_1_states_provinces physical/ne_10m_lakes physical/ne_10m_lakes_historic physical/ne_10m_rivers_lake_centerlines; do
  b=$(basename $f); [ -f $b.shp ] || { curl -sL -o x.zip https://naciscdn.org/naturalearth/10m/$f.zip && unzip -oq x.zip; }
done; cp -n /tmp/ne_cache/ne_10m_* "$W/ne/" 2>/dev/null || true
ls /usr/share/fonts/opentype/inter/Inter-Black.otf >/dev/null && echo "setup ok: $W"
