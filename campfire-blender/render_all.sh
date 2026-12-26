#!/bin/bash
# Renders every plate and frame. usage: render_all.sh PYTHON OUTDIR   (finished files are skipped)
cd "$(dirname "$0")"; P=$1; O=$2; mkdir -p $O
plate(){ [ -s $O/$1_$2.exr ] || nice $P scene.py $O $1 $2 $4 $3 >>$O/log.txt 2>&1; }
for s in D C B; do plate $s depth 1 1; done
for p in low moon ember left right; do plate D $p 28 .8; done
for p in low ember left right moon; do plate C $p 30 .75; done
for p in match left right moon match_char left_char right_char; do plate B $p 30 .72; done
nice $P scene.py $O A 0 76 .6 12 >>$O/log.txt 2>&1
nice $P scene.py $O A 76 131 .6 14 3 >>$O/log.txt 2>&1   # nearly still: comp.py blends between these
nice $P scene.py $O A 131 132 .6 14 >>$O/log.txt 2>&1
nice $P scene.py $O Bm 0 30 .55 7 >>$O/log.txt 2>&1
echo ALLDONE >>$O/log.txt
