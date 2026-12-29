# Designing and writing the scene

## Design
- **One world laid out along x.** Beat 1 happens near x=0, later beats further right, so the camera's journey is the story. The camera stands at negative y and looks toward positive y. z is up.
- **Cutaway.** `Ground` is sliced at y=-7, showing soil and water from the side. That is how you show what happens below the surface. Use open water (`open:1`) for aerial shots, storms and anything coming toward the camera.
- **Every 2 to 4 seconds something is built, breaks or arrives**, landing on the word that names it. Start the move 0.3 to 0.8 s before that word. A shot with nothing new for 3 s needs a small arrival (lamps, trees, cars popping in).
- **Problems are visible:** red cross, crack, flood, collapse, a counter climbing. Fixes snap in with `back()` or drop with `bounce()`.
- **Life:** fish, cars, clouds, waves, a person at the payoff. It is the difference between a diagram and a world.
- **Framing for 9:16:** the frame is narrow. With a 46 degree view, width is about 0.48 x distance and height 0.85 x distance. The subject sits in the middle to upper half; captions live at 68 to 71 % of the height, labels near 17 %. Aim the camera a little below the subject. In cutaway shots don't let bare soil fill more than the bottom third: raise the target, or put something in it (pipes, a tunnel, roots, a cellar).
- **Camera:** always drifting, never still, never whipping. Keys every 2 to 4 s. A hard cut only when place or mood jumps: two or three in a whole video.
- **Colour:** bright turquoise water, saturated grass, white and yellow machines, red only for danger or roofs.
- **Scale:** 1 unit is about 1.5 m, but cheat freely. Things must read on a phone.

## Writing scene.js
Start from `scripts/example/scene.js`. It imports from `'kit'` and exports `DUR`, `update(t)` and `points(t)` (return `{}` if nothing needs a following label).
- **Everything comes from t.** Two processes render different frames at once, so no counters, no "last frame", no `Math.random()` (use `rng(seed)`).
- Build props once at the top, then move, scale and hide them in `update`. Set visibility for both cases every time, or an object from another beat stays on screen.
- Copies share geometry: make the `Geo` once, call `inst` many times. For more than about 40 of one thing use `Many`.
- Put word times in named lists (`PT`, `DT` in the example), so a new take only means new numbers.
- Order in `update`: `weather` (if used), `camera`, `ground.update` (if live), `water.update`, the rest.

### Kit cheat sheet
Time: `rg(t,a,b)` linear, `e(t,a,b)` smooth, `out` soft landing, `back` pop, `bounce` drop, `lerp`, `track(keys,t)`.
Make things: `new Geo().box([centre],[size],mat,[rot],taper).cyl([centre],r,h,mat,{n,r2,axis,rot}).ico([centre],r,mat,{sub,jit,seed,sq,flat})`, also `.face([points],mat)`. `mat([r,g,b],{grain,shine,glow,alpha})`; grain gives a mottled surface, 2 gives soil layers.
Place things: `inst(geo,x,y,z,{rot,s})`, `at(o,x,y,z)`, `turn(o,rx,ry,rz)`, `scale(o,k)`, `vis(o,on)`, `showOnly(t,a,b,...things)`. Many: `new Many(geo,n)` with `.set(i,x,y,z,rx,ry,rz,s)` and `.hide(i)`. Cables: `inst(rod(mat))` + `beam(o,[a],[b],radius)`. `scatter()` for trees and rocks.
World: `new Ground([[x,z],...],{shape,live,cut,bands})` with `ground.h(x,y)` to stand things on it; shapes `island(...)` and `pit(...)`, combined like `(x,y,z,t)=>pit(20,-6,8,8,depth(t))(x,y,z)`; `live:true` plus `ground.update(t)` for a hole being dug. `new Water(ground,{level,bottom,between})`, `water.update(t,{amp,open,storm})`, `water.z(x,y,t,amp)` and `water.tilt(x,t,amp)` to float things, `water.level` to flood or pump out. amp .16 calm, 2.5 storm. `between:[x0,x1]` keeps other pits dry. No water in the video? Leave it out and call `ground.show(true)`. `new Clouds()`, `weather(dark,flash,space)`, `sky(low,mid,top)`.
Props: `rock pine tree bush palm fish car truck Excavator boat ship Person road pillar house towerBlock craneHook Splash dust arrow cross crack rain`, plus many ready materials (`CONC STEEL YEL GLASS WOOD DIRT ...`, see the top of `props.js`). `Excavator.dig(k)` returns the bucket tip. `Splash` with `{m:DIRT}` throws soil.
Camera: `camera(t,[move,move],shake)`, one list per continuous move.
Globe ending ("from A to B"): `import {Globe,C} from 'globe'`, about 95 from `C`; hide water, ground and clouds yourself.
Read the kit file itself before using something unusual: they are short.

### Mistakes seen before
Objects sliced by the front face (keep |y| under 5.7 with the default cut) - parts poking through a road that should cover them - cables crossing a driving lane - cars or people tiny in frame - a long empty platform before the first building appears - a machine half outside the first frame, which is the thumbnail.

## captions.txt, labels.json
One caption per line: `start end words` (end = start of the last word), 2 to 5 words, about 23 letters at most, never ending on "the", "a", "of" or "to". Mark key words: `*` yellow for things being built, `~` blue for water, air and places, `!` red for danger, `+` green for success. Labels (counters, short verdicts such as "TOO LOW!", names that follow an object) are described at the top of `captions.py`; use four to six per minute.
