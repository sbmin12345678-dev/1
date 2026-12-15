#!/usr/bin/env bash
# 모든 부품을 stl/ 폴더에 STL로 뽑기 (OpenSCAD 필요)
set -e
cd "$(dirname "$0")"
mkdir -p stl
for p in servo_test base_plate leg foot body_front body_back shelf beak_head beak_jaw beak_guide mg90s_mount flipper eye; do
  echo "▶ $p"
  openscad -q -o "stl/$p.stl" -D "part=\"$p\"" penguin.scad
done
echo "완료! stl/ 폴더를 슬라이서(Cura, PrusaSlicer, Bambu Studio)로 여세요."
