# Makes the analysis video again. Needs the six source clips as clips/utdrag_1.mp4 to utdrag_6.mp4, cut from the broadcast.
set -e; cd "$(dirname "$0")"; mkdir -p out; python intro.py x; for k in 6 1 2 3 4 5; do python k$k.py; done
for k in 0 6 1 2 3 4 5 7; do echo "file '$PWD/out/$k.mp4'"; done > out/list.txt; ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -c copy -movflags +faststart out/video.mp4; echo "out/video.mp4 is ready"
