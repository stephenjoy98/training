#!/bin/bash
# Reads every <of>th box from <part> on: read.sh <part> <of>
set -u
PKG=io.github.stephenjoy98.medicrx; mkdir -p out in
i=0; for f in stamps/test/*.jpg stamps/dev/*.jpg; do s=$(basename "$(dirname "$f")"); [ $((i % $2)) = "$1" ] && cp "$f" "in/$s-$(basename "$f")"; i=$((i + 1)); done
adb logcat -G 16M; adb install -g app-debug.apk
adb shell am start -W -n $PKG/.ui.MainActivity > /dev/null; sleep 8
adb push in /data/local/tmp/ > /dev/null; adb shell chmod -R a+rX /data/local/tmp/in
adb shell run-as $PKG mkdir -p files/bench; adb shell "run-as $PKG sh -c 'cp /data/local/tmp/in/* files/bench/'"
adb shell run-as $PKG ls files/bench | wc -l
adb logcat -c; adb shell am start -n $PKG/.ui.MainActivity --es bench bench
for t in $(seq 300); do sleep 10; adb logcat -d -s Bench | grep -q " END" && break; done
adb logcat -d -s Bench > "out/$1.txt"; adb logcat -d -b crash > "out/crash-$1.txt"
echo "$(grep -c DONE "out/$1.txt") of $(ls in | wc -l) read"; grep DONE "out/$1.txt" | cut -d: -f4-
[ "$(grep -c DONE "out/$1.txt")" = "$(ls in | wc -l)" ]
