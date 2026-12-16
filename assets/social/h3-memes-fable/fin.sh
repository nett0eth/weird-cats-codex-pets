#!/bin/bash
# fin.sh in.mp4 out.mp4
L=/mnt/user-data/uploads/Downloads/WeirdCats_Memes_Iconicos_v18/_shared/weirdcats-logo.png
ffmpeg -v error -y -i "$1" -i $L -filter_complex "[0:v]scale=1104:1920:flags=lanczos,crop=1080:1920[v];[1:v]scale=300:-1:flags=lanczos[l];[v][l]overlay=30:34[o]" -map "[o]" -map 0:a -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k "$2"
