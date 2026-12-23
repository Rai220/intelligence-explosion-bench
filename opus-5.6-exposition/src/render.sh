#!/bin/bash
# render.sh <файл зала без .py> [tiny|preview|mid|final] [вариант] [доп. флаги post.py]   — рендер + проявка, не больше SLOTS одновременных рендеров на машине
D=$(cd "$(dirname "$0")" && pwd); H=$1; export Q=${2:-preview}; V=${3:-main}; shift 3 2>/dev/null
SLOTS=${SLOTS:-3}; export THREADS=${THREADS:-5}; mkdir -p $D/.slots $D/out
while :; do for i in $(seq 1 $SLOTS); do exec 9>$D/.slots/$i; flock -n 9 && break 2; done; sleep .4; done
nice -n 5 ${BLENDER:-blender} -b -noaudio --python-exit-code 3 -P $D/halls/$H.py -- $V > $D/out/$H.$V.$Q.log 2>&1; rc=$?
flock -u 9
grep -E '^RENDER|Error|error:|Traceback|line [0-9]+' $D/out/$H.$V.$Q.log | grep -v -E 'EXCEPTION_|libdecor' | tail -12
[ $rc -ne 0 ] && { tail -15 $D/out/$H.$V.$Q.log; exit $rc; }
N=$(grep -oE '^RENDER [^ ]+' $D/out/$H.$V.$Q.log | tail -1 | cut -d' ' -f2); nice -n 5 ${PYTHON:-python3} $D/post.py $D/out/${N}_$Q.exr "$@"
