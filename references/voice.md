# The voice

Offer only what works in this session, in this order. The recording comes before the animation, because everything is timed to it.

**1. Free narrator (always possible, costs nothing).** `bash $K/setup.sh --voice` downloads the voice and word-timing models once per workspace (about 800 MB, from GitHub).
- Samples: `python3 $K/speech.py samples "<the hook line>" am_michael,am_puck,am_fenrir,af_heart` makes one short MP3 each. Send them and ask which. `speech.py voices` lists the rest; names start with a or b for American or British, then f or m.
- Record: `python3 $K/speech.py say script.txt voice.mp3 am_michael 1.0`. The last number is speed; 1.05 to 1.1 suits a fast short. It is clear and steady, but less expressive than ElevenLabs. Say so.

**2. ElevenLabs, if that connector is connected.** It uses the user's own ElevenLabs credits, so quote the cost first (most speech tools have an estimate option) and get a yes. Let them pick from its voice list, make one take, never resend after an error without checking. The audio appears in the chat, not in your workspace: try to download its link, and if that is refused, ask the user to download the MP3 and attach it to a message.

**3. Their own recording**, attached as a file. Clean, one take, no music underneath.

Send `voice.mp3` and ask: keep it, another voice, or another take? Then don't touch it again.

Tips: real punctuation makes better reading; write numbers and units as words; spell a hard name the way it sounds. A slow recording (under 2.4 words a second) can be tightened with ffmpeg `atempo=1.08` before timing the words.

## Timing
`python3 $K/speech.py words voice.mp3 script.txt` prints `word@seconds` (needs `setup.sh --timing`, included in `--voice`). A line starting CHECK means the voice said something else than the script: listen to what was heard, and redo the take or fix the script. These times drive animation, captions and sound. `DUR` = length of the voice + about 0.5 s.
