#!/bin/bash
# render_all.sh OUT_DIR WORKERS [chunk ids...] : 24 chunks x 180 frames, resumable, several runners may share OUT_DIR
D=$1; N=$2; shift 2; IDS=${*:-$(seq 0 23)}; H=$(cd "$(dirname "$0")"; pwd); mkdir -p "$D"; export D H
one(){ i=$1; f=$D/c$(printf %02d $i).mp4; [ -f $f ] && exit 0; mkdir $D/.l$i 2>/dev/null || exit 0
 nice python3 $H/render.py chunk $f $((i*180)) $((i*180+180)) && echo "ok $i $(date +%T)" >> $D/log || echo "FAIL $i" >> $D/log; rmdir $D/.l$i; }
export -f one; printf '%s\n' $IDS | xargs -P $N -I{} bash -c 'one {}'
