"""Measure how a video moves: cuts, the camera path of every shot (pan, zoom, turn), the speed curve of each camera
move and the motion of elements inside a still frame, so a style's motion is copied from numbers instead of a guess.

  uv run --no-project --with numpy --with scipy --with pillow python -I measure_motion.py <video> [--from s] [--to s]
      [--out <folder>]
  uv run --no-project --with numpy python -I measure_motion.py --compare <a/motion.json> <b/motion.json>

How it works: each frame is scaled to 384 px wide and cut into a grid of blocks. Phase correlation gives the shift of
every textured block between two frames; a least-squares fit of those shifts, after dropping outliers (blocks where
something moves on its own), gives the camera's pan, zoom and turn. What the camera fit cannot explain is element
motion: a print sliding in, a pen line, a highlighter wipe.

Per shot it reports holds (still or drifting, with the drift rate) and moves. For each move: length, pan in frame
widths, zoom in percent, and the shape of its speed curve: where the peak speed falls (0 = start, 1 = end), how
peaked it is (peak over mean speed), and a label: linear, ease-out (fast start, long landing), ease-in-out or ease-in.
Element events give start, length, share of the frame that changed and its centre. Writes motion.json, report.txt
and speed.png (camera speed and element activity over time, cuts marked) to the out folder.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ANALYSIS_WIDTH = 384
BLOCK = 48
MIN_BLOCK_STD = 4.0
CUT_DIFFERENCE = 28.0
HOLD_SPEED = 0.012  # frame widths per second (zoom counts as its relative change): below this the camera holds
STILL_SPEED = 0.002
TAIL_SPEED = 0.004  # a move keeps going until its speed falls under this
MIN_MOVE_FRAMES = 5
ELEMENT_PIXEL_DIFFERENCE = 18
ELEMENT_EVENT_SHARE = 0.004


def probe(video):
    command = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate",
               "-of", "json", str(video)]
    stream = json.loads(subprocess.run(command, capture_output=True, text=True, check=True).stdout)["streams"][0]
    numerator, denominator = (stream["avg_frame_rate"].split("/") + ["1"])[:2]
    return stream["width"], stream["height"], float(numerator) / float(denominator or 1)


def stream_frames(video, start, end, width):
    """Grey frames scaled to `width`, yielded one by one so a long video never sits in memory, and the fps."""
    import numpy
    source_width, source_height, fps = probe(video)
    height = round(source_height * width / source_width / 2) * 2
    command = ["ffmpeg", "-v", "error", "-ss", str(start)]
    if end is not None:
        command += ["-t", str(end - start)]
    command += ["-i", str(video), "-vf", f"scale={width}:{height}", "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    process = subprocess.Popen(command, stdout=subprocess.PIPE)
    size = width * height

    def frames():
        while True:
            chunk = process.stdout.read(size)
            if len(chunk) < size:
                break
            yield numpy.frombuffer(chunk, numpy.uint8).reshape(height, width).astype(numpy.float32)
        process.wait()

    return frames(), fps


def phase_shift(block_a, block_b, window):
    """Shift (dx, dy) that moves block_a onto block_b, sub-pixel, and the correlation peak height (0..1)."""
    import numpy
    spectrum = numpy.fft.fft2(block_a * window) * numpy.conj(numpy.fft.fft2(block_b * window))
    spectrum /= numpy.abs(spectrum) + 1e-9
    surface = numpy.fft.ifft2(spectrum).real
    peak_y, peak_x = numpy.unravel_index(numpy.argmax(surface), surface.shape)
    rows, columns = surface.shape

    def refine(minus, centre, plus):
        denominator = minus - 2 * centre + plus
        return 0.0 if abs(denominator) < 1e-9 else 0.5 * (minus - plus) / denominator

    sub_x = refine(surface[peak_y, (peak_x - 1) % columns], surface[peak_y, peak_x], surface[peak_y, (peak_x + 1) % columns])
    sub_y = refine(surface[(peak_y - 1) % rows, peak_x], surface[peak_y, peak_x], surface[(peak_y + 1) % rows, peak_x])
    shift_x = (peak_x + sub_x + columns / 2) % columns - columns / 2
    shift_y = (peak_y + sub_y + rows / 2) % rows - rows / 2
    return -shift_x, -shift_y, float(surface[peak_y, peak_x])


def refine_shift(block_a, block_b, window, shift_x, shift_y, iterations=4):
    """Lucas-Kanade steps from the phase-correlation guess. Phase correlation alone pulls sub-pixel shifts toward
    whole pixels (a 0.67 px zoom shift read as 0.12 px), which hides slow push-ins and drifts."""
    import numpy
    from scipy import ndimage
    for _ in range(iterations):
        warped = ndimage.shift(block_a, (shift_y, shift_x), order=1, mode="nearest")
        gradient_y, gradient_x = numpy.gradient(warped)
        residual = block_b - warped
        weight = window
        matrix = numpy.array([
            [(weight * gradient_x * gradient_x).sum(), (weight * gradient_x * gradient_y).sum()],
            [(weight * gradient_x * gradient_y).sum(), (weight * gradient_y * gradient_y).sum()],
        ])
        if numpy.linalg.cond(matrix) > 1e6:
            break
        vector = numpy.array([(weight * gradient_x * residual).sum(), (weight * gradient_y * residual).sum()])
        step_x, step_y = -numpy.linalg.solve(matrix, vector)
        shift_x += step_x
        shift_y += step_y
        if abs(step_x) + abs(step_y) < 0.005:
            break
    return shift_x, shift_y


def block_vectors(frame_a, frame_b):
    """Block centres (relative to the frame centre) and their measured shifts, for textured blocks only."""
    import numpy
    height, width = frame_a.shape
    window = numpy.outer(numpy.hanning(BLOCK), numpy.hanning(BLOCK)).astype(numpy.float32)
    whole_window = numpy.outer(numpy.hanning(height), numpy.hanning(width)).astype(numpy.float32)
    global_x, global_y, _ = phase_shift(frame_a - frame_a.mean(), frame_b - frame_b.mean(), whole_window)
    offset_x, offset_y = int(round(global_x)), int(round(global_y))
    points, shifts = [], []
    step = BLOCK * 3 // 4
    for top in range(0, height - BLOCK + 1, step):
        for left in range(0, width - BLOCK + 1, step):
            top_b, left_b = top + offset_y, left + offset_x
            if top_b < 0 or left_b < 0 or top_b + BLOCK > height or left_b + BLOCK > width:
                continue
            block_a = frame_a[top:top + BLOCK, left:left + BLOCK]
            if block_a.std() < MIN_BLOCK_STD:
                continue
            block_b = frame_b[top_b:top_b + BLOCK, left_b:left_b + BLOCK]
            shift_x, shift_y, peak = phase_shift(block_a - block_a.mean(), block_b - block_b.mean(), window)
            if peak < 0.12 or abs(shift_x) > BLOCK / 3 or abs(shift_y) > BLOCK / 3:
                continue
            shift_x, shift_y = refine_shift(block_a, block_b, window, shift_x, shift_y)
            points.append((left + BLOCK / 2 - width / 2, top + BLOCK / 2 - height / 2))
            shifts.append((shift_x + offset_x, shift_y + offset_y))
    return numpy.array(points, numpy.float64).reshape(-1, 2), numpy.array(shifts, numpy.float64).reshape(-1, 2)


def fit_similarity(points, shifts):
    """Least-squares camera model: shift = t + zoom * p + turn * perpendicular(p). Drops outliers twice."""
    import numpy
    keep = numpy.ones(len(points), bool)
    model = numpy.zeros(4)
    for _ in range(3):
        if keep.sum() < 6:
            return None, 0
        p, s = points[keep], shifts[keep]
        rows = numpy.zeros((2 * len(p), 4))
        rows[0::2] = numpy.column_stack([numpy.ones(len(p)), numpy.zeros(len(p)), p[:, 0], -p[:, 1]])
        rows[1::2] = numpy.column_stack([numpy.zeros(len(p)), numpy.ones(len(p)), p[:, 1], p[:, 0]])
        model, *_ = numpy.linalg.lstsq(rows, s.reshape(-1), rcond=None)
        predicted = numpy.column_stack([
            model[0] + model[2] * points[:, 0] - model[3] * points[:, 1],
            model[1] + model[2] * points[:, 1] + model[3] * points[:, 0],
        ])
        error = numpy.hypot(*(predicted - shifts).T)
        limit = max(0.35, 2.5 * numpy.median(error[keep]))
        keep = error < limit
    return model, int(keep.sum())


def warp_like_camera(frame, model):
    """frame_a moved by the camera model, to compare with frame_b for element motion."""
    import numpy
    from scipy import ndimage
    height, width = frame.shape
    shift_x, shift_y, zoom, turn = model
    matrix = numpy.array([[1 + zoom, -turn], [turn, 1 + zoom]])
    inverse = numpy.linalg.inv(matrix)
    centre = numpy.array([height / 2, width / 2])
    # ndimage works in (row, column); swap the model into that order.
    inverse_rc = numpy.array([[inverse[1, 1], inverse[1, 0]], [inverse[0, 1], inverse[0, 0]]])
    offset = centre - inverse_rc @ (centre + numpy.array([shift_y, shift_x]))
    return ndimage.affine_transform(frame, inverse_rc, offset=offset, order=1, mode="nearest")


def find_cuts(frames):
    """Frame indices that start a new shot, from a small copy of the video (48 px wide)."""
    import numpy
    differences, previous = [], None
    for frame in frames:
        if previous is not None:
            differences.append(float(numpy.abs(frame - previous).mean()))
        previous = frame
    differences = numpy.array(differences)
    cuts = []
    for index, value in enumerate(differences):
        neighbourhood = differences[max(0, index - 6):index + 7]
        if value > CUT_DIFFERENCE and value > 3 * numpy.median(neighbourhood) + 4:
            cuts.append(index + 1)
    return cuts, len(differences) + 1


def analyse_pairs(frames, cuts):
    """Per frame pair: camera model (or None at a cut or with too little texture) and element activity share."""
    import numpy
    cut_set = set(cuts)
    cameras, activity, previous = [], [], None
    for index, frame in enumerate(frames):
        if previous is None:
            previous = frame
            continue
        if index in cut_set:
            cameras.append(None)
            activity.append(0.0)
            previous = frame
            continue
        points, shifts = block_vectors(previous, frame)
        model, _ = fit_similarity(points, shifts) if len(points) else (None, 0)
        cameras.append(model)
        expected = warp_like_camera(previous, model) if model is not None else previous
        changed = numpy.abs(frame - expected) > ELEMENT_PIXEL_DIFFERENCE
        activity.append(float(changed[4:-4, 4:-4].mean()))
        previous = frame
    return cameras, activity


def camera_speed(model, width, fps):
    """Camera speed in frame widths per second, counting zoom as its relative change and turn as arc at the edge."""
    if model is None:
        return 0.0
    import math
    shift_x, shift_y, zoom, turn = model
    return fps * (math.hypot(shift_x, shift_y) / width + abs(zoom) + abs(turn) * 0.5)


def ease_label(speeds):
    import numpy
    speeds = numpy.asarray(speeds)
    mean = speeds.mean()
    peak_index = int(numpy.argmax(speeds))
    peak_position = peak_index / max(1, len(speeds) - 1)
    peakedness = float(speeds.max() / mean) if mean > 0 else 1.0
    if peakedness < 1.3:
        label = "linear"
    elif peak_position < 0.35:
        label = "ease-out"
    elif peak_position > 0.65:
        label = "ease-in"
    else:
        label = "ease-in-out"
    return label, round(peak_position, 2), round(peakedness, 2)


def hysteresis(speeds):
    """A move starts above HOLD_SPEED and runs, both ways, until the speed falls under TAIL_SPEED, so the long soft
    landing of an ease-out counts as part of the move instead of a drifting hold."""
    import numpy
    moving = numpy.asarray(speeds) > HOLD_SPEED
    for order in (range(1, len(speeds)), range(len(speeds) - 2, -1, -1)):
        for index in order:
            neighbour = index - 1 if order.step == 1 else index + 1
            if moving[neighbour] and speeds[index] > TAIL_SPEED:
                moving[index] = True
    return moving


def segment_shot(start, end, cameras, speeds, fps, width):
    """Split one shot (pair indices start..end) into holds and moves."""
    import numpy
    from scipy import ndimage
    smoothed = ndimage.median_filter(speeds[start:end], size=5, mode="nearest") if end - start >= 5 else speeds[start:end]
    moving = hysteresis(smoothed)
    pieces, index = [], 0
    while index < len(moving):
        stop = index
        while stop < len(moving) and moving[stop] == moving[index]:
            stop += 1
        pieces.append([bool(moving[index]), index, stop])
        index = stop
    for piece in pieces:
        if piece[0] and piece[2] - piece[1] < MIN_MOVE_FRAMES:
            piece[0] = False
    segments = []
    for is_move, first, last in pieces:
        models = [cameras[start + k] for k in range(first, last) if cameras[start + k] is not None]
        total = numpy.sum(models, axis=0) if models else numpy.zeros(4)
        seconds = (last - first) / fps
        entry = {
            "kind": "move" if is_move else "hold",
            "start": round((start + first + 1) / fps, 2),
            "seconds": round(seconds, 2),
            "pan_frame_widths": round(float(numpy.hypot(total[0], total[1]) / width), 3),
            "zoom_percent": round(float(total[2] * 100), 2),
            "turn_degrees": round(float(numpy.degrees(total[3])), 2),
        }
        if is_move:
            entry["ease"], entry["peak_at"], entry["peakedness"] = ease_label(smoothed[first:last])
        else:
            rate = float(numpy.mean(smoothed[first:last])) if last > first else 0.0
            entry["drift_per_second"] = round(rate, 4)
            entry["still"] = rate < STILL_SPEED
        segments.append(entry)
    return merge_adjacent(segments)


def merge_adjacent(segments):
    merged = []
    for segment in segments:
        if merged and merged[-1]["kind"] == segment["kind"] == "hold":
            previous = merged[-1]
            total = previous["seconds"] + segment["seconds"]
            previous["drift_per_second"] = round((previous["drift_per_second"] * previous["seconds"] + segment["drift_per_second"] * segment["seconds"]) / max(total, 1e-9), 4)
            previous["seconds"] = round(total, 2)
            previous["still"] = previous["drift_per_second"] < STILL_SPEED
        else:
            merged.append(segment)
    return merged


def element_events(activity, fps, cuts):
    """Runs of element activity above the threshold: start, length and peak share of the frame."""
    import numpy
    events, index = [], 0
    cut_set = set(cuts)
    active = numpy.asarray(activity) > ELEMENT_EVENT_SHARE
    while index < len(active):
        if not active[index]:
            index += 1
            continue
        stop = index
        while stop < len(active) and active[stop] and (stop + 1) not in cut_set:
            stop += 1
        if stop - index >= 3:
            events.append({
                "start": round((index + 1) / fps, 2),
                "seconds": round((stop - index) / fps, 2),
                "peak_share": round(float(max(activity[index:stop])), 3),
            })
        index = stop + 1
    return events


def summarise(shots, events, duration):
    import numpy
    segments = [segment for shot in shots for segment in shot["segments"]]
    moves = [segment for segment in segments if segment["kind"] == "move"]
    holds = [segment for segment in segments if segment["kind"] == "hold"]
    lengths = [shot["seconds"] for shot in shots]

    def share(items):
        return round(sum(item["seconds"] for item in items) / max(duration, 1e-9), 3)

    eases = {}
    for move in moves:
        eases[move["ease"]] = eases.get(move["ease"], 0) + 1
    return {
        "seconds": round(duration, 2),
        "shots": len(shots),
        "median_shot_seconds": round(float(numpy.median(lengths)), 2) if lengths else 0,
        "time_share": {
            "still": share([hold for hold in holds if hold["still"]]),
            "drift": share([hold for hold in holds if not hold["still"]]),
            "move": share(moves),
        },
        "median_drift_per_second": round(float(numpy.median([hold["drift_per_second"] for hold in holds if not hold["still"]] or [0])), 4),
        "moves": len(moves),
        "median_move_seconds": round(float(numpy.median([move["seconds"] for move in moves] or [0])), 2),
        "median_move_zoom_percent": round(float(numpy.median([abs(move["zoom_percent"]) for move in moves] or [0])), 1),
        "median_move_pan_frame_widths": round(float(numpy.median([move["pan_frame_widths"] for move in moves] or [0])), 3),
        "ease_counts": eases,
        "median_peak_at": round(float(numpy.median([move["peak_at"] for move in moves] or [0])), 2),
        "element_events": len(events),
        "median_element_event_seconds": round(float(numpy.median([event["seconds"] for event in events] or [0])), 2),
    }


def draw_chart(path, speeds, activity, cuts, fps):
    import numpy
    from PIL import Image, ImageDraw
    width, height = max(800, min(4000, len(speeds) * 2)), 360
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    scale_x = width / max(1, len(speeds))
    top = numpy.percentile(speeds, 99) or 1
    for cut in cuts:
        draw.line([(cut * scale_x, 0), (cut * scale_x, height)], fill=(200, 200, 200))
    for second in range(0, int(len(speeds) / fps) + 1, 5):
        draw.text((second * fps * scale_x + 2, height - 12), f"{second}s", fill=(120, 120, 120))
    draw.line([(0, height - 20 - HOLD_SPEED / top * 150), (width, height - 20 - HOLD_SPEED / top * 150)], fill=(240, 180, 180))
    speed_points = [(index * scale_x, height - 20 - min(1.2, value / top) * 150) for index, value in enumerate(speeds)]
    activity_points = [(index * scale_x, 170 - min(1, value * 20) * 150) for index, value in enumerate(activity)]
    draw.line(speed_points, fill=(30, 60, 200), width=1)
    draw.line(activity_points, fill=(220, 120, 0), width=1)
    draw.text((6, 4), "orange: element activity   blue: camera speed (red line: hold threshold)   grey: cuts", fill=(0, 0, 0))
    image.save(path)


def analyse(video, start, end, out):
    small_frames, fps = stream_frames(video, start, end, 48)
    cuts, frame_count = find_cuts(small_frames)
    frames, _ = stream_frames(video, start, end, ANALYSIS_WIDTH)
    cameras, activity = analyse_pairs(frames, cuts)
    width = ANALYSIS_WIDTH
    speeds = [camera_speed(model, width, fps) for model in cameras]
    import numpy
    speeds = numpy.array(speeds)
    boundaries = [0] + [cut - 1 for cut in cuts] + [len(cameras)]
    shots = []
    for first, last in zip(boundaries[:-1], boundaries[1:]):
        if last - first < 2:
            continue
        shots.append({
            "start": round(start + first / fps, 2),
            "seconds": round((last - first) / fps, 2),
            "segments": [{**segment, "start": round(segment["start"] + start, 2)} for segment in segment_shot(first, last, cameras, speeds, fps, width)],
        })
    events = element_events(activity, fps, cuts)
    for event in events:
        event["start"] = round(event["start"] + start, 2)
    result = {
        "video": str(video),
        "fps": fps,
        "summary": summarise(shots, events, frame_count / fps),
        "cuts": [round(start + cut / fps, 2) for cut in cuts],
        "shots": shots,
        "element_events": events,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "motion.json").write_text(json.dumps(result, indent=1))
    draw_chart(out / "speed.png", speeds, activity, cuts, fps)
    report = render_report(result)
    (out / "report.txt").write_text(report)
    print(report)
    print(f"wrote {out / 'motion.json'}, {out / 'report.txt'}, {out / 'speed.png'}")


def render_report(result):
    lines = [f"{result['video']}", json.dumps(result["summary"], indent=1), ""]
    for shot in result["shots"]:
        lines.append(f"shot at {shot['start']:.2f}s, {shot['seconds']:.2f}s")
        for segment in shot["segments"]:
            if segment["kind"] == "move":
                lines.append(f"  move {segment['start']:.2f}s {segment['seconds']:.2f}s  pan {segment['pan_frame_widths']} fw  zoom {segment['zoom_percent']}%  "
                             f"{segment['ease']} (peak at {segment['peak_at']}, peak/mean {segment['peakedness']})")
            else:
                state = "still" if segment["still"] else f"drift {segment['drift_per_second']}/s, zoom {segment['zoom_percent']}%"
                lines.append(f"  hold {segment['start']:.2f}s {segment['seconds']:.2f}s  {state}")
    return "\n".join(lines)


def compare(path_a, path_b):
    a = json.loads(Path(path_a).read_text())["summary"]
    b = json.loads(Path(path_b).read_text())["summary"]
    print(f"{'measure':34} {'A':>16} {'B':>16}")
    for key in a:
        value_a, value_b = a[key], b.get(key)
        if isinstance(value_a, dict):
            for sub in sorted(set(value_a) | set(value_b or {})):
                print(f"{key + '.' + sub:34} {str(value_a.get(sub, 0)):>16} {str((value_b or {}).get(sub, 0)):>16}")
        else:
            print(f"{key:34} {str(value_a):>16} {str(value_b):>16}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("video", nargs="?", type=Path)
    parser.add_argument("--from", dest="start", type=float, default=0.0)
    parser.add_argument("--to", dest="end", type=float)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--compare", nargs=2, metavar=("A", "B"))
    arguments = parser.parse_args()
    if arguments.compare:
        compare(*arguments.compare)
        return
    if arguments.video is None:
        parser.error("give a video or --compare A B")
    out = arguments.out or arguments.video.with_name(arguments.video.stem + "_motion")
    analyse(arguments.video, arguments.start, arguments.end, out)


if __name__ == "__main__":
    main()
