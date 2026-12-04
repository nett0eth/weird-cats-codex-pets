#!/bin/bash
set -e; cd "$(dirname "$0")"
O=$1; N=1035; Q=259; CT=${2:-3.0}
for i in 0 1 2 3; do python3 film.py $O render ../seg/${O}_$i.mp4 $((i*Q)) $(( (i+1)*Q < N ? (i+1)*Q : N )) & done; wait
printf "file '../seg/${O}_%d.mp4'\n" 0 1 2 3 > ../seg/${O}.txt
ffmpeg -v error -y -f concat -safe 0 -i ../seg/${O}.txt -c copy ../seg/${O}_film.mp4
python3 -c "
import sys; sys.path.insert(0,'.'); import film, numpy as np, cv2
im=np.clip(film.render($CT,'$O'=='v'),0,255).astype(np.uint8); cv2.imwrite('../out/cover_$O.png',im)"
ffmpeg -v error -y -loop 1 -i ../out/cover_$O.png -t 0.3 -r 30 -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p ../seg/${O}_cover.mp4
printf "file '../seg/${O}_cover.mp4'\nfile '../seg/${O}_film.mp4'\n" > ../seg/${O}_all.txt
ffmpeg -v error -y -f concat -safe 0 -i ../seg/${O}_all.txt -c copy ../seg/${O}_v.mp4
ffmpeg -v error -y -i ../seg/${O}_v.mp4 -i ../audio/mix.wav -i ../out/cover_$O.png -map 0:v -map 1:a -map 2:v -af "adelay=300|300" -c:v:0 copy -c:v:1 png -disposition:v:1 attached_pic -c:a aac -b:a 256k -shortest "../out/final_$O.mp4"
ffmpeg -v error -y -i ../seg/${O}_v.mp4 -i ../audio/mix.wav -af "adelay=300|300" -map 0:v -map 1:a -c:v libx264 -crf 25 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -shortest "../out/leve_$O.mp4"
ls -la ../out/
