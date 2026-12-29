# Build Explainer Solo

"How would you build it?" 3D explainer shorts, 9:16, 15 to 120 seconds.
One continuous 3D world, one gliding camera, something new built every
2 to 4 seconds. The world is written as code (three.js), filmed frame by
frame, and finished with voice, captions and sound. Nothing is
AI-generated footage, so a road or house stays identical in every shot
and each build step lands on its word.

## Install into any agent

Copy this folder into your agent's skills directory, or point the agent at
`SKILL.md` and tell it to follow it. The workflow has approval gates:
idea, script, voice, shot plan, test frames, final video.

Setup copies `scripts/kit` to a writable folder and runs `bash setup.sh`
there. Needs ffmpeg, Python 3.10+ and Playwright Chromium.

## Rendering: GPU first

`render.py` auto-detects the real GPU through ANGLE (d3d11 on Windows,
metal on macOS, vulkan/gl-egl on Linux), verifies the WebGL renderer is
not SwiftShader, and only falls back to CPU when no GPU answers. Same
scene, same size, same quality; GPU rendering is typically 10-20x faster
than the SwiftShader CPU path. The chosen renderer is printed on the
first line. `--gpu on` fails instead of falling back, `--gpu off` forces
CPU. On GPU keep `--procs 1`.

## Layout

- `SKILL.md` — the workflow and approval gates
- `references/` — ideas and scripts, scene guide, voice, render and finish
- `scripts/kit/` — the three.js kit, renderer, captions, sound, finish
- `scripts/example/` — a worked 13 second example scene

The Poppins font binary ships in the release ZIP; everything else is in
this repository. Licence files for three.js and Poppins are in
`scripts/kit/`.
