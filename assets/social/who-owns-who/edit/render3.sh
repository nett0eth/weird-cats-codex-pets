#!/bin/bash
set -e; cd "$(dirname "$0")"; N=1188; P=4; Q=$(( (N+P-1)/P ))
for i in $(seq 0 $((P-1))); do a=$((i*Q)); b=$(( (i+1)*Q )); [ $b -gt $N ] && b=$N; python3 film3.py render ../seg/h_$i.mp4 $a $b & done; wait
for i in $(seq 0 $((P-1))); do echo "file '../seg/h_$i.mp4'"; done > ../seg/h.txt
ffmpeg -v error -y -f concat -safe 0 -i ../seg/h.txt -c copy ../seg/h_film.mp4
python3 - <<PY
import sys; sys.argv=['x']; sys.path.insert(0,'.')
import film3, numpy as np, cv2
im=np.clip(film3.render(28.3),0,255).astype(np.uint8); cv2.imwrite('../out/cover_h.png',im)
PY
ffmpeg -v error -y -loop 1 -i ../out/cover_h.png -t 0.3 -r 30 -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p ../seg/h_cover.mp4
printf "file '../seg/h_cover.mp4'\nfile '../seg/h_film.mp4'\n" > ../seg/h_all.txt
ffmpeg -v error -y -f concat -safe 0 -i ../seg/h_all.txt -c copy ../seg/h_v.mp4
ffmpeg -v error -y -i ../seg/h_v.mp4 -i ../audio/mix.wav -af "adelay=300|300" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest "../out/final_h.mp4"
ffmpeg -v error -y -i ../seg/h_v.mp4 -i ../audio/mix.wav -af "adelay=300|300" -map 0:v -map 1:a -c:v libx264 -crf 25 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -shortest "../out/leve_h.mp4"
ls -la ../out/
