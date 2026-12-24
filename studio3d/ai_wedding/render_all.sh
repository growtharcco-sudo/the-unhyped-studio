#!/bin/bash
S=(0 4.7667 7.3 11.4 14.6 18.4667 22.7667 24.7667 26.6667 31.1667 33.8667 37.6 39.9667 44.5667)
w(){ for i in $1; do o=clips/$(printf %02d $i).mp4; [ -f $o ] || python3 shoot.py clip ${S[$i]} ${S[$((i+1))]} $o 2>&1 | grep -E "ERR|JS error [^F]|done"; done; }
w "0 2 4 6 8 10 12" & w "1 3 5 7 9 11" & wait; echo ALLDONE
