---
name: build-explainer-solo
description: Build Explainer Claude Only. Makes "how would you build it?" 3D shorts (9:16, 15 to 120 s) with Claude alone - viral ideas, script, voiceover, 3D animation written in code, captions and sound, rendered to MP4 in Claude's own workspace with no Higgsfield, no GPU and no video credits. Asks for approval at every step. Use for construction or engineering explainer shorts, "what if you built..." or "how would you..." videos (road across the ocean, house underwater, tunnel through a mountain), or to turn a script or voiceover into a 3D build animation, especially when the user wants it free, made by Claude itself, or without Higgsfield.
---

# Build Explainer Claude Only

One continuous 3D world, one gliding camera, something new built every 2 to 4 seconds. Claude writes the world as code (three.js), films it frame by frame in its own workspace, and adds voice, captions and sound. Nothing is AI-generated footage, so a road or house stays identical in every shot and each build step lands on its word.

Needs a workspace that can run code. The writing and scene design are demanding, so it works best on Claude's strongest model (made with Claude Opus 5.6); you can't switch models from here, only suggest it once if a smaller one is in use.

## How to work with the user
The user is the director. Stop at every gate and wait for their answer in chat: each one protects work that is slow to redo.

| Gate | They approve |
|---|---|
| 1 Idea | one topic and a length |
| 2 Script | the final wording |
| 3 Voice | which voice, then the finished recording |
| 4 Shot plan | what is on screen for each line |
| 5 Test frames | the look |
| 6 Final video | delivery, or what to change |

- Ask with the question tool when there is one (2 to 4 options, your pick first and marked recommended), otherwise in one short message. One decision at a time, with room for "something else".
- An approval covers only what was shown. A changed script means asking again. "Just make it, don't ask" lets you skip the gates, except any step that spends the user's credits (an ElevenLabs voice).
- If they arrive with a script or a recording, start at that gate and keep their words; offer fixes, don't make them silently.
- Plain words: no file names, no code talk. Say what is happening before each slow step.
- Keep a task list with the steps so they can see progress.

## The steps

**0. Set up quietly.** Copy `scripts/kit` to a writable folder (this skill's own folder may be read-only) and run `bash setup.sh` there, called `$K` below. Give each video its own folder and run the tools from inside it.

**1. Ideas.** Ask what niche or place interests them (or "surprise me") and the length: 30, 60 or 90 s. Read `references/ideas-and-scripts.md`, then give 6 to 8 original ideas: title, hook line, the 3 or 4 problems it climbs through, one line on why people will watch. Mark your top pick. -> Gate 1

**2. Script.** Write it with the formula in the same reference. Check facts and numbers with web search when available. Show the full script with word count and expected length. -> Gate 2

**3. Voice.** Read `references/voice.md`. Offer the choices that exist here: the free built-in narrator, their own ElevenLabs account if that connector is present, or their own recording. Send short samples, let them choose, make the recording, let them listen. -> Gate 3

**4. Shot plan.** Time every word (`speech.py words`). Read the "Design" half of `references/scene-guide.md`. Show a short table: time, line, what gets built, camera. One row per beat. -> Gate 4

**5. Build and test frames.** Write `scene.js` following `references/scene-guide.md` and the pattern in `scripts/example/scene.js`. Render small stills at every beat, look at them yourself, fix, repeat; two or three rounds is normal. Then send the user a sheet of 6 to 10 frames. -> Gate 5

**6. Render and finish.** Follow `references/render-and-finish.md`: captions, sound list, full render, final check, send the MP4 as a file. Say what you could not check (you see frames, you don't hear it or watch it play) and name two moments to watch closely. -> Gate 6: ask what to change, with a timestamp. Only the changed part is rendered again.

## Limits worth being straight about
- The look is clean, bright, stylised 3D: simple shapes, no photoreal people, faces or hand-made textures.
- Rendering uses the GPU when the machine has one (auto-detected and printed by render.py; identical frames, typically 10-20x faster). CPU-only workspaces fall back to SwiftShader: about 6 to 8 minutes for each minute of video, more for very busy scenes. Never force CPU rendering on a GPU machine.
- Every idea, script and scene is original. If they show someone's video, copy the format, never its script, shots, characters or logos. No real brands on machines or buildings.
- Don't make build videos for weapons, traps, break-ins or anything meant to hurt someone, and don't present a dangerous build as something to try at home.
