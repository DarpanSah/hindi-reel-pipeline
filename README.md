# Hindi reel pipeline

Script and voice go in. Captions, picture and a mastered mix come out, all in code.

I am a writer and director, not a programmer. I directed AI coding agents (mainly Claude Code) to build this for my Hindi explainer reels, *DIY: Destroy It Yourself*, in October 2026. This is a small, cleaned-up version, put here in December 2026. The scripts, music and artwork of the original episodes are not included.

## The problem it solved

Speech tools write `reel` as `रील` and miss small words, so their captions cannot go on screen. Here the written script stays the source of truth for spelling, and the recording only gives the time.

## How it works

| Step | File | What it does |
|---|---|---|
| 1 | `align.py` | Matches the script to the word timings of the voice and writes the caption cues |
| 2 | `draw.js` | Paints one frame for any second `t`. Nothing depends on the frame before it |
| 3 | `render.js`, `render_all.py` | Render frames in a headless browser with several workers, then join the parts |
| 4 | `master.py` | Cleans the voice, lowers the music under it, and masters to -14 LUFS |

## Run the demo

You need Python 3.10+, Node.js, FFmpeg and Playwright (`npm install playwright`, then `npx playwright install chromium`).

```
python -X utf8 align.py demo/words.json demo/script.txt cues.js
python render_all.py 294 demo.mp4
```

![Five frames from the demo](demo/frames.png)

This makes a 9.8 second vertical video, 1080 x 1920, without sound. The word timings in `demo/` are typed by hand. For a real voice, take them from a tool such as faster-whisper, then mix and render with the audio:

```
python master.py voice.wav music.wav mix.wav
python render_all.py <frames> reel.mp4 mix.wav
```

## Known limits

- English words written in Devanagari by the speech tool do not match directly. They get a time from their neighbours, which is close enough for captions but not for word-by-word highlights.
- `draw.js` is a plain caption layout. Each real episode had its own artwork.
