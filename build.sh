#!/bin/bash
# Роль 2: "дирижёр". Собирает всю работу вместе:
# компилирует сортировки -> получает логи -> рендерит кадры -> делает звук -> собирает видео.
# Использование: ./build.sh [n=64] [fps=60] [frames_per_sort=480]
set -e
cd "$(dirname "$0")"
N=${1:-64}
FPS=${2:-60}
BUDGET=${3:-480}
ALGOS="bubble insertion selection shell heap merge quick"
declare -A TITLE=([bubble]="Bubble sort" [insertion]="Insertion sort" [selection]="Selection sort"
                  [shell]="Shell sort" [heap]="Heap sort" [merge]="Merge sort" [quick]="Quick sort")

command -v ffmpeg >/dev/null || { echo "нужен ffmpeg: sudo apt install ffmpeg"; exit 1; }
rm -rf data frames && mkdir -p data frames

echo "== [0] сортировки"
make -C sorts -s
for a in $ALGOS; do
    ./sorts/sorts "$a" "$N" 2026 "data/$a.txt"
    echo "   $a: $(grep -c '^[csw] ' data/$a.txt) operations"
done

echo "== [1] отрисовка кадров"
frame=0
for a in $ALGOS; do
    made=$(python3 render/render.py "data/$a.txt" "${TITLE[$a]}" frames "$frame" --frames "$BUDGET")
    echo "   $a: $made frames"
    frame=$((frame + made))
done

echo "== [2] звук и видео"
python3 render/make_audio.py frames/tones.txt data/sound.wav "$FPS"
ffmpeg -y -loglevel error -framerate "$FPS" -i frames/frame_%06d.png -i data/sound.wav \
       -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -shortest sorting.mp4
echo "== done: $(pwd)/sorting.mp4 ($frame frames)"
