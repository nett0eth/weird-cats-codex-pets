#!/bin/bash
set -e; cd "$(dirname "$0")"; N=894; P=4; Q=$(( (N+P-1)/P ))
for i in $(seq 0 $((P-1))); do a=$((i*Q)); b=$(( (i+1)*Q )); [ $b -gt $N ] && b=$N; python3 film2.py render seg/h_$i.mp4 $a $b & done; wait
for i in $(seq 0 $((P-1))); do echo "file 'h_$i.mp4'"; done > seg/h.txt
ffmpeg -v error -y -f concat -safe 0 -i seg/h.txt -c copy seg/film.mp4
ffmpeg -v error -y -i seg/film.mp4 -i mix2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ../out/colosso_h.mp4
ffmpeg -v error -y -i seg/film.mp4 -i mix2.wav -map 0:v -map 1:a -c:v libx264 -crf 24 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -shortest ../out/colosso_leve.mp4
ls -la ../out/
