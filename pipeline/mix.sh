#!/bin/bash
# usage: mix.sh DIR DURATION   (DIR/out has v.mp4 voice2.wav sfx.wav) -> DIR/out/final.mp4
set -e; O="$1/out"; D="$2"
ffmpeg -loglevel error -y -i $O/v.mp4 -i $O/voice2.wav -i $O/sfx.wav -filter_complex "[1:a]aresample=48000,apad,asplit[v1][v2];[2:a][v2]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[s];[v1][s]amix=inputs=2:normalize=0:duration=shortest,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.9[a]" -map 0:v -map "[a]" -c:v libx264 -preset veryfast -crf 23 -maxrate 9M -bufsize 18M -profile:v high -level 4.0 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -t $D $O/final.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $O/final.mp4
