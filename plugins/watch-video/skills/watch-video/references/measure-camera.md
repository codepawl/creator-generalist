# Measure a video's camera style

Use this when a remake must move like a reference channel: how long a camera move lasts, where its speed peaks,
whether holds are still or drift, and whether the camera moves while marks are drawn. Three scripts, no OpenCV.

## Reading map

- Measure one video: section 1.
- Turn several measured videos into camera presets: section 2.
- Check your own render against the reference, and for one-frame glitches and pops: section 3.
- What the numbers can and cannot tell: section 4.

## 1. Measure one video

```text
uv run --no-project --with numpy --with scipy --with pillow python -I {{SKILL_DIR}}/scripts/measure_motion.py <video> [--from s --to s] --out <folder>
```

It writes `motion.json`, `report.txt` and `speed.png` (camera speed and element activity over time, cuts marked).

- Cuts come from a 48 px frame stream. Each shot is then measured frame pair by frame pair.
- Camera: block phase correlation, refined by Lucas-Kanade, after a global pre-shift so pans over 16 px a frame
  still lock. A least-squares similarity fit (pan, zoom, turn) with outlier rejection gives the camera.
- Moves and holds: hysteresis on camera speed, so the slow tail of an ease-out stays part of its move.
- Ease label per move: linear, ease-out, ease-in-out or ease-in, from where the speed peaks and how peaked it is.
- Element events: what still moves after the camera is taken out (a pen line, a print sliding in, a label).

A ten-minute 1080p video takes several minutes. Run several videos in the background, 3 at a time.

## 2. Camera presets from several videos

```text
uv run --no-project --with numpy python -I {{SKILL_DIR}}/scripts/style_profile.py <folder> [<folder> ...] --json style.json
```

For each video it drops noise moves (under 1 % zoom and 0.01 frame widths), moves under 0.3 s, and moves that end
on a cut while still speeding up (transitions). Then it reports, per video and never pooled:

- holds: how many are still and how many drift, and the median drift in frame widths per second,
- marks: how many element events fall during camera moves, still holds or drifting holds,
- gestures: the share of push-in, pull-out and pan among clean moves, and the longest run of moves in a row with
  the same gesture (a long run of one push reads as repetitive, whatever each move looks like),
- zoom-led and pan-led moves: median length with the 25th and 75th percentile, zoom and pan, where the speed peaks,
  and the `cubic-bezier(x1, 0, x2, 1)` with the same peak, ready to paste into CSS or Remotion `Easing.bezier`.

Measured on seven Vox history videos (2026-12). Only two of them are paper-desk collages. The others lead with
footage or a digital map. Two footage-led videos have few clean moves, so their move numbers are left out:

| Measure | Range across the videos |
| --- | --- |
| Clean move length, median | 1.0 to 3.7 s (zoom-led 1.0 to 2.6 s, pan-led 1.4 to 3.7 s) |
| Speed peak | 0.29 to 0.47 of the move, fitted beziers near `(0.45 to 0.55, 0, 0.3 to 0.4, 1)` |
| Holds | mostly still in two videos (45 of 51, 99 of 125), mostly drifting in five |
| Drift when drifting | 0.004 to 0.016 frame widths per second, zoom counted as its relative change |
| Marks during camera moves | 28 to 62 % of element events. Only 0 to 11 % fall in still holds |
| Gestures | pan 40 to 69 %, push-in 21 to 47 %, pull-out 10 to 30 %. Longest run of one gesture 4 to 8 moves in 4 to 15 minutes |

So the camera keeps moving while the pen draws: start a move with the mark it follows, do not park the camera
and then draw. A video can hold still for seconds. If a hold feels frozen, give it a move or a mark rather than
more drift. Keep drift at 0.004 to 0.006 frame widths per second at most. Faster drift and `measure_motion.py`
reads the whole shot as one move.

## 3. Check your own render

Render the cut, run section 1 on it, then section 2 on both folders and compare line by line. Run your own render
first on a shot whose camera path you set: the measured length and peak must match what the code says before you
trust the reference numbers. `measure_motion.py --compare a/motion.json b/motion.json` prints the two summaries
side by side.

Add `--max-run N` to `style_profile.py` to exit 1 when a video has more than N camera moves in a row with the same
gesture. Scale N to length: 3 for a one-minute Short. The metric counts camera moves only. It does not see that
every print enters the same way or that every beat joins the same way, which also reads as repetitive: list each
beat's entrance and join by hand.

Then check for one-frame jumps, which no camera number shows:

```text
uv run --no-project --with numpy python -I {{SKILL_DIR}}/scripts/pop_check.py <video> [--cuts 5.4,12.4] [--from s --to s]
```

- GLITCH: one frame differs from both neighbours, which match each other. It is a torn or black frame from the
  renderer, and a still of the same frame usually comes out clean.
- POP: one change well above the calmer side around it and above both neighbouring changes, which stays. Something
  appeared or vanished in one frame. List planned hard cuts with `--cuts`.
- Before you change the scene, render stills of the frames around each report and compare their changes. Stills
  that change smoothly mean the renderer is at fault, not the scene. A heavy page (3D flaps, full-frame
  `drop-shadow`, large clip layers) rendered by parallel Chrome tabs gives black frames, and stale frames that
  show as two pops two frames apart. In one Remotion test, `--concurrency=4` and `2` both gave them and
  `--concurrency=1` gave none: render the checked cut with `--concurrency=1`.
- It exits 1 when it finds anything. An eased move that starts from rest ramps up over frames and is not reported.

## 4. Limits

- The fit sees one rigid camera. A collage with prints sliding in can pull the fit for a few frames, and those frames
  show up as short moves or element events. Very large zooms (over 100 % in one move) need a frame check.
- A hard cut inside a fast move can be missed or split. Check `speed.png` around surprising numbers.
- The numbers say how the camera moves, not over what. Pull frames around representative moves to see whether a
  move goes over a map, a photo or a document before you assign presets per footage type.
