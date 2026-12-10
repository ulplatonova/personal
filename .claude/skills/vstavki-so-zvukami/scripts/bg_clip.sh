#!/usr/bin/env bash
# Фоновое видео бренда для отрезка «видео на фоне + вырезанная Ульяна».
# Куски склеиваются встык, каждый заранее замедляется на коэффициент ускорения ролика (SP),
# чтобы после общего ускорения он шёл в своей родной скорости. Без зума, без кропа — только склейки.
#
# usage: SP=1.15 bg_clip.sh OUT.mp4 "SRC.mp4 START DUR" ["SRC2.mp4 START DUR" ...]
#   сумма DUR × SP должна равняться длине отрезка в исходнике (лишнее обрежется окном вставки).
set -euo pipefail
SP=${SP:-1.1}
OUT=$1; shift
TMP=$(mktemp -d)
i=0; L=(); F=""
for seg in "$@"; do
  set -- $seg
  ffmpeg -nostdin -v error -y -ss "$2" -t "$3" -i "$1" -an \
    -vf "setpts=PTS*$SP,fps=60,scale=2160:3840:flags=lanczos,format=yuv420p,setsar=1" \
    -c:v libx264 -crf 14 -preset fast "$TMP/p$i.mp4"
  L+=(-i "$TMP/p$i.mp4"); F="$F[$i:v]"; i=$((i+1))
done
# tpad: запас в несколько кадров на округления, чтобы под конец не проглядывал основной кадр
ffmpeg -nostdin -v error -y "${L[@]}" -filter_complex "${F}concat=n=$i:v=1,tpad=stop=10:stop_mode=clone[v]" \
  -map "[v]" -c:v libx264 -crf 14 -preset fast "$OUT"
rm -rf "$TMP"
ffprobe -v error -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$OUT"
