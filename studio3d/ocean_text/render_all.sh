#!/bin/bash
# two workers, one clip per shot; finished clips are skipped
S=(0 3.6 7 10.63 15.5 19.43 23.3 29.2 35.87 39.63 42.3 46.267)
w(){ for i in $1; do o=clips/$(printf %02d $i).mp4; [ -f $o ] || python3 shoot.py clip ${S[$i]} ${S[$((i+1))]} $o 2>&1 | grep -E "ERR|JS error [^F]|done"; done; }
w "0 2 4 6 8 10" & w "1 3 5 7 9" & wait; echo ALLDONE
