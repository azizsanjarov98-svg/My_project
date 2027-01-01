#!/bin/bash
# Финальные рендеры: ./render_all.sh <python с bpy> [spp] [res]
cd "$(dirname "$0")"; PY=${1:-python3}; SPP=${2:-64}; RES=${3:-1920x1080}; mkdir -p renders blend
r(){ out=renders/$1.png; [ -s "$out" ] && return; shift; echo "$(date +%T) $out"; $PY build.py "$@" --spp $SPP --res $RES --out $PWD/$out 2>&1 | grep -E 'rror|^blend|^render'; }
r 01_facade_day ext --cam front --blend blend/exterior_day.blend
r 02_facade_night ext --cam night --night --blend blend/exterior_night.blend
r 05_great_hall hall --cam main --blend blend/great_hall.blend
r 08_spirit_of_collaboration collab --cam main --blend blend/spirit_of_collaboration.blend
r 10_library library --cam main --blend blend/library.blend
r 03_palace_perspective ext --cam hero
r 04_aerial ext --cam aerial
r 06_great_hall_dome hall --cam up
r 09_chandelier collab --cam up
r 07_great_hall_detail hall --cam detail
r 11_arcade ext --cam arcade
r 12_aerial_2 ext --cam aerial2
echo DONE
