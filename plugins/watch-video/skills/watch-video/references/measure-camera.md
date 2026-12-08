# Measure a video's camera style

Use this when a remake must move like a reference channel: how long a camera move lasts, where its speed peaks,
whether holds are still or drift, and whether the camera moves while marks are drawn. Two scripts, no OpenCV.

## Reading map

- Measure one video: section 1.
- Turn several measured videos into camera presets: section 2.
- Check your own render against the reference: section 3.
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
- zoom-led and pan-led moves: median length with the 25th and 75th percentile, zoom and pan, where the speed peaks,
  and the `cubic-bezier(x1, 0, x2, 1)` with the same peak, ready to paste into CSS or Remotion `Easing.bezier`.

Measured on seven Vox history videos (2026-12). Five are collage-led (many marks); two are footage-led and have
few clean moves, so their move numbers are left out:

| Measure | Range across the videos |
| --- | --- |
| Clean move length, median | 1.0 to 3.7 s (zoom-led 1.0 to 2.6 s, pan-led 1.4 to 3.7 s) |
| Speed peak | 0.29 to 0.47 of the move, fitted beziers near `(0.45 to 0.55, 0, 0.3 to 0.4, 1)` |
| Holds | mostly still in two videos (45 of 51, 99 of 125), mostly drifting in five |
| Drift when drifting | 0.004 to 0.016 frame widths per second, zoom counted as its relative change |
| Marks during camera moves | 28 to 62 % of element events. Only 0 to 11 % fall in still holds |

So the camera keeps moving while the pen draws: start a move with the mark it follows, do not park the camera
and then draw. A video can hold still for seconds. If the user calls still holds frozen, drift at 0.004 to
0.006 frame widths per second in total. Faster drift and `measure_motion.py` reads the whole shot as one move.

## 3. Check your own render

Render the cut, run section 1 on it, then section 2 on both folders and compare line by line. Run your own render
first on a shot whose camera path you set: the measured length and peak must match what the code says before you
trust the reference numbers. `measure_motion.py --compare a/motion.json b/motion.json` prints the two summaries
side by side.

## 4. Limits

- The fit sees one rigid camera. A collage with prints sliding in can pull the fit for a few frames, and those frames
  show up as short moves or element events. Very large zooms (over 100 % in one move) need a frame check.
- A hard cut inside a fast move can be missed or split. Check `speed.png` around surprising numbers.
- The numbers say how the camera moves, not over what. Pull frames around representative moves to see whether a
  move goes over a map, a photo or a document before you assign presets per footage type.
