# 3D Reels (three.js)

`ocean_text/` is the full source of Reel 044, "Your last text went here".

To rebuild: make a work folder with `three` (0.170), `world-atlas` and `topojson-client` unpacked from npm, and copy
`ocean_text/` into it as `reel/`. Set `ROOT` in `shoot.py` to that folder. Then:

1. `python3 voice_make.py` makes `voice.wav` and `timing.json`
2. `python3 shoot.py stills 0 5 12` draws test frames (always look at these first)
3. `./render_all.sh` renders one clip per shot, then join the clips with ffmpeg concat
4. `python3 sound.py` makes the music, effects and voice mix

A full render takes about 15 to 20 minutes on 2 cores. Keep the final file under 100 MB (GitHub limit).

`santa_call/` is Reel 045, "A kid called the military". Same steps, but its folder must be named `santa/`, next to `reel/`.
Edit `main.tpl.js`, then run `python3 build_main.py` to make `main.js`. `models.js` holds the reusable phone, reindeer, sleigh and jet.

`ai_wedding/` is Reel 046, "AI agents planned a wedding". Same steps, but its folder must be named `wedding/`, next to `reel/`.
`bots.js` holds the reusable robot cast.
