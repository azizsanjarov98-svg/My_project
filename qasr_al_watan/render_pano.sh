#!/bin/bash
# 360°-панорамы: ./render_pano.sh <python с bpy> [spp] [res]
cd "$(dirname "$0")"; PY=${1:-python3}; SPP=${2:-40}; RES=${3:-4096x2048}; mkdir -p renders/pano
for p in hall collab library night day; do sc=$p; n=; case $p in day) sc=ext;; night) sc=ext; n=--night;; esac; [ -s renders/pano/$p.png ] && continue
echo "$(date +%T) $p"; $PY build.py $sc --pano $p $n --cam main --res $RES --spp $SPP --out $PWD/renders/pano/$p.png 2>&1 | grep -E 'rror|^render'; done; echo DONE
