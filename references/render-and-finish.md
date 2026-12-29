# Render and finish

Run everything inside the video's folder. `$K` is the kit folder.

## Test frames
`python3 $K/render.py stills st 0.4,2.1,3.8,...` then `python3 $K/sheet.py st sheet.jpg 6 270`, and look at the sheet. "scene.js failed" shows the line. Empty `st` before a new round. For the user: `--size 1080x1920`, 6 to 10 frames, one sheet.
Check each picture: is the thing named by the caption visible and big, does anything float, clip or linger from another beat, is the caption band clear, is any frame dull?

## Sound
`python3 $K/sfx.py sfx` makes 26 effects from maths, free to use: thud bigthud splash bigsplash whoosh whooshdown pop ding hammer rocks dig crack collapse engine carpass stall horn alarm bubbles creak riser, and the loops sea wind storm underwater site.
Write `sfx.json`: `[sound, time, gain, start-in-file, length, speed]` or `[loop, "loop", gain, from, to]`. Loops 0.12 to 0.2 (storm 0.4), hits 0.3 to 0.6, whooshes 0.4 s before a move lands. Something every 1 to 3 seconds. Lower speed makes a hit heavier. The user's own files work too: put them in `sfx/`. Music only if they provide it, as `music.mp3`.

## Full render (after gate 5)
1. `python3 $K/render.py points` if a label follows an object.
2. `python3 $K/render.py frames fr` — GPU first: the renderer auto-detects the real GPU through ANGLE (d3d11 Windows, metal macOS, vulkan/gl-egl Linux), prints the WebGL renderer line, and only falls back to SwiftShader CPU when no GPU answers. Check that first line: if it says SwiftShader on a machine with a GPU, the GPU path failed and rendering will be 10-20x slower at identical quality. On GPU keep `--procs 1` (one GPU, parallel browsers only contend); on CPU fallback, test `--procs 2` on stills first, parallel SwiftShader can be slower on shared cores. `--gpu on` fails instead of silently using CPU, `--gpu off` forces CPU. Time it on the stills first and tell the user roughly how long. If commands have a time limit, run it with a limit just under that and start the same command again: finished frames are kept. Don't leave it running after your reply ends, it may be stopped.
3. `python3 $K/sheet.py fr all.jpg 20 160 30` shows one frame per second. Fix problems, delete those frames (`f_00300.jpg` is second 10), render again.
4. `python3 $K/finish.py fr voice.mp3 <name>.mp4` burns captions, mixes sound under the voice and encodes.

## Before sending
Length equals the voice plus half a second, 1080x1920, sound present, loudness near -13 LUFS with peaks under -1 dB, and three stills from the finished file with captions looking right. Transcribe `mix.wav` with `speech.py words mix.wav script.txt` to prove the voice is understandable over the effects.
Send the MP4 as a file. Keep the folder until they are happy: a caption or sound change only needs `finish.py`, a picture change only the affected seconds.
