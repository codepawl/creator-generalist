"""Camera style profile from one or more measure_motion.py results, with camera presets ready to copy.

measure_motion.py measures one video. This script reads its motion.json files and answers the questions a remake
needs: how long a camera move lasts, where its speed peaks (and which cubic-bezier gives that shape), whether
holds are still or drift, and whether the camera moves while marks are drawn or waits for them.

It drops moves that are noise (under 1 % zoom and 0.01 frame widths), shorter than 0.3 s, or that end on a cut
while still speeding up (those are transitions, not camera moves). Videos are reported one by one and never
pooled: two videos of one channel can use different hold styles.

Usage:
  uv run --no-project --with numpy python -I style_profile.py <motion folder or motion.json> [...] [--json out.json]
"""
import argparse
import json
import statistics
from pathlib import Path

import numpy

NOISE_ZOOM_PERCENT = 1.0
NOISE_PAN_FRAME_WIDTHS = 0.01
SHORTEST_MOVE_SECONDS = 0.3
STILL_DRIFT_PER_SECOND = 0.002


def clean_moves(shot):
    moves = []
    shot_end = shot["start"] + shot["seconds"]
    for segment in shot["segments"]:
        if segment["kind"] != "move":
            continue
        noise = abs(segment["pan_frame_widths"]) < NOISE_PAN_FRAME_WIDTHS and abs(segment["zoom_percent"]) < NOISE_ZOOM_PERCENT
        transition = segment["start"] + segment["seconds"] > shot_end - 0.1 and segment["peak_at"] > 0.85
        if not (noise or transition or segment["seconds"] < SHORTEST_MOVE_SECONDS):
            moves.append(segment)
    return moves


def mostly_inside(event, spans):
    for span in spans:
        shared = min(event["start"] + event["seconds"], span["start"] + span["seconds"]) - max(event["start"], span["start"])
        if shared > 0.5 * event["seconds"]:
            return True
    return False


def bezier_shape(x1, x2):
    """Peak position and peak/mean speed of cubic-bezier(x1, 0, x2, 1)."""
    t = numpy.linspace(0, 1, 4001)
    x = 3 * x1 * (1 - t) ** 2 * t + 3 * x2 * (1 - t) * t ** 2 + t ** 3
    y = 3 * (1 - t) * t ** 2 + t ** 3
    speed = numpy.gradient(y, x)
    return float(x[speed.argmax()]), float(speed.max())


def fit_bezier(peak_at, peakedness):
    """The cubic-bezier(x1, 0, x2, 1) whose speed curve peaks where the measured moves peak."""
    best, best_error = (0.5, 0.5), float("inf")
    for x1 in numpy.arange(0.05, 0.96, 0.05):
        for x2 in numpy.arange(0.05, 0.96, 0.05):
            peak, height = bezier_shape(x1, x2)
            error = abs(peak - peak_at) + 0.15 * abs(height - peakedness)
            if error < best_error:
                best, best_error = (round(float(x1), 2), round(float(x2), 2)), error
    return [best[0], 0, best[1], 1]


def move_group(moves):
    if len(moves) < 3:
        return None
    durations = [move["seconds"] for move in moves]
    quartiles = statistics.quantiles(durations, n=4)
    eases = {}
    for move in moves:
        eases[move["ease"]] = eases.get(move["ease"], 0) + 1
    shaped = [move for move in moves if move["ease"] != "linear"]
    peak_at = statistics.median(move["peak_at"] for move in shaped) if shaped else 0.5
    peakedness = statistics.median(move["peakedness"] for move in shaped) if shaped else 1.0
    return {
        "count": len(moves),
        "median_seconds": round(statistics.median(durations), 2),
        "p25_seconds": round(quartiles[0], 2),
        "p75_seconds": round(quartiles[2], 2),
        "median_zoom_percent": round(statistics.median(abs(move["zoom_percent"]) for move in moves), 1),
        "median_pan_frame_widths": round(statistics.median(abs(move["pan_frame_widths"]) for move in moves), 3),
        "eases": eases,
        "peak_at": round(peak_at, 2),
        "peakedness": round(peakedness, 2),
        "bezier": fit_bezier(peak_at, peakedness),
    }


def gesture(move):
    """push-in, pull-out or pan: what the viewer feels the camera doing."""
    if abs(move["zoom_percent"]) / 100 > abs(move["pan_frame_widths"]):
        return "push-in" if move["zoom_percent"] > 0 else "pull-out"
    return "pan"


def gesture_runs(moves):
    """Share of each gesture, and the longest run of clean moves in a row with the same gesture.

    A long run of one gesture is what reads as repetitive (the same slow push in every shot), whatever the numbers
    of each single move look like.
    """
    names = [gesture(move) for move in moves]
    share = {name: round(names.count(name) / len(names), 2) for name in sorted(set(names))} if names else {}
    longest, longest_name, run = 0, None, 0
    for index, name in enumerate(names):
        run = run + 1 if index and names[index - 1] == name else 1
        if run > longest:
            longest, longest_name = run, name
    return {"share": share, "longest_run": longest, "longest_run_gesture": longest_name}


def profile(path):
    data = json.loads(path.read_text())
    moves, holds = [], []
    for shot in data["shots"]:
        moves += clean_moves(shot)
        holds += [segment for segment in shot["segments"] if segment["kind"] == "hold" and segment["seconds"] >= 0.5]
    still = [hold for hold in holds if hold["drift_per_second"] < STILL_DRIFT_PER_SECOND]
    drifting = [hold for hold in holds if hold["drift_per_second"] >= STILL_DRIFT_PER_SECOND]
    events = data["element_events"]
    zoom_led = [move for move in moves if abs(move["zoom_percent"]) / 100 > abs(move["pan_frame_widths"])]
    pan_led = [move for move in moves if move not in zoom_led]
    drift_rates = [hold["drift_per_second"] for hold in drifting]
    return {
        "video": data["video"],
        "seconds": data["summary"]["seconds"],
        "median_shot_seconds": data["summary"]["median_shot_seconds"],
        "holds": {
            "count": len(holds),
            "still": len(still),
            "drifting": len(drifting),
            "median_drift_per_second": round(statistics.median(drift_rates), 4) if drift_rates else 0,
        },
        "marks": {
            "count": len(events),
            "during_moves": sum(1 for event in events if mostly_inside(event, moves)),
            "during_still_holds": sum(1 for event in events if mostly_inside(event, still)),
            "during_drifting_holds": sum(1 for event in events if mostly_inside(event, drifting)),
        },
        "gestures": gesture_runs(moves),
        "zoom_led_moves": move_group(zoom_led),
        "pan_led_moves": move_group(pan_led),
    }


def describe(result):
    lines = [f"== {Path(result['video']).name}: {result['seconds']:.0f} s, median shot {result['median_shot_seconds']} s"]
    holds = result["holds"]
    lines.append(f"   holds of 0.5 s or more: {holds['count']}, still {holds['still']}, drifting {holds['drifting']} "
                 f"(median {holds['median_drift_per_second']} frame widths/s)")
    marks = result["marks"]
    lines.append(f"   marks and element moves: {marks['count']}, during camera moves {marks['during_moves']}, "
                 f"during still holds {marks['during_still_holds']}, during drifting holds {marks['during_drifting_holds']}")
    gestures = result["gestures"]
    lines.append(f"   gestures: {gestures['share']}, longest run of one gesture: {gestures['longest_run']} "
                 f"({gestures['longest_run_gesture']})")
    for label, key in (("zoom-led", "zoom_led_moves"), ("pan-led", "pan_led_moves")):
        group = result[key]
        if group is None:
            lines.append(f"   {label} moves: too few")
            continue
        lines.append(f"   {label} moves: {group['count']}, {group['median_seconds']} s median ({group['p25_seconds']} to "
                     f"{group['p75_seconds']}), zoom {group['median_zoom_percent']} %, pan {group['median_pan_frame_widths']} fw, "
                     f"speed peaks at {group['peak_at']} (peak/mean {group['peakedness']}), cubic-bezier{tuple(group['bezier'])}, "
                     f"eases {group['eases']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inputs", nargs="+", type=Path, help="motion.json files or the folders that hold them")
    parser.add_argument("--json", type=Path, help="also write every profile to this file")
    parser.add_argument("--max-run", type=int,
                        help="exit 1 when a video has more camera moves in a row with the same gesture (check your own render)")
    arguments = parser.parse_args()
    results = []
    for item in arguments.inputs:
        path = item / "motion.json" if item.is_dir() else item
        if path.exists():
            results.append(profile(path))
            print(describe(results[-1]))
    if arguments.json:
        arguments.json.write_text(json.dumps(results, indent=1))
    if arguments.max_run is not None:
        repetitive = [result for result in results if result["gestures"]["longest_run"] > arguments.max_run]
        for result in repetitive:
            gestures = result["gestures"]
            print(f"REPETITIVE {Path(result['video']).name}: {gestures['longest_run']} {gestures['longest_run_gesture']} moves "
                  f"in a row. Give neighbouring shots different gestures (pan, pull-out, still hold, push-in).")
        if repetitive:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
