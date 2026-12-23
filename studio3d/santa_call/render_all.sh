#!/bin/bash
S=(0 4.2 6.1667 8.9667 11.4 17.1667 22.0667 25.1 27.4 29.2 32.1 34 37.8 43.4)
w(){ for i in $1; do o=clips/$(printf %02d $i).mp4; [ -f $o ] || python3 shoot.py clip ${S[$i]} ${S[$((i+1))]} $o 2>&1 | grep -E "ERR|JS error [^F]|done"; done; }
w "0 2 4 6 8 10 12" & w "1 3 5 7 9 11" & wait; echo ALLDONE
