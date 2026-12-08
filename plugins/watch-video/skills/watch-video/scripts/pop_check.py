"""Find one-frame glitches and pops in a rendered video, so they never reach the viewer.

A glitch is one frame that differs from both its neighbours while the neighbours match each other: a torn, black or
half-drawn frame from the renderer; a still of the same frame usually comes out clean. Re-render with --concurrency=1.
A pop is a sudden change that stays: a paper or a label that appears or vanishes in one frame instead of moving in
or out. Fix it in the scene. Planned hard cuts are pops by design: list them with --cuts.

Small changes such as a caption word appearing stay under the floor and are not reported.

Usage:
  uv run --no-project --with numpy python -I pop_check.py <video> [--cuts 5.4,12.4] [--from s --to s] [--floor 5]
Exit code 1 when anything is found.
"""
import argparse
import subprocess
import sys

import numpy

WIDTH, HEIGHT = 135, 240


def read_frames(video, start, end):
    command = ["ffmpeg", "-v", "error"]
    if start is not None:
        command += ["-ss", str(start)]
    if end is not None:
        command += ["-to", str(end)]
    command += ["-i", video, "-vf", f"scale={WIDTH}:{HEIGHT}", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = subprocess.run(command, capture_output=True, check=True).stdout
    return numpy.frombuffer(raw, numpy.uint8).reshape(-1, HEIGHT, WIDTH).astype(numpy.float32)


def frame_rate(video):
    output = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                             "-of", "csv=p=0", video], capture_output=True, text=True, check=True).stdout.strip().strip(",")
    numerator, denominator = output.split("/")
    return float(numerator) / float(denominator)


def is_spike(changes, index, ratio=2.0):
    """A pop is one change well above both neighbouring changes. An eased move ramps up over frames, so it is not."""
    before = changes[index - 1] if index > 0 else 0.0
    after = changes[index + 1] if index + 1 < len(changes) else 0.0
    return changes[index] >= ratio * max(before, after)


def find_jumps(frames, floor=5.0, ratio=3.0):
    """Indexes of glitch frames and pop frames.

    changes[k] is the mean change from frame k to frame k + 1. A frame is a jump when its change is above the floor
    and `ratio` times the typical change around it, so a fast camera move is not a jump. Typical is the calmer of the
    three frames before and the three after: a fast move is busy on both sides, while a pop that starts a move (a
    paper appearing as a lift begins) is calm on one side.
    """
    changes = numpy.abs(numpy.diff(frames, axis=0)).mean(axis=(1, 2))
    glitches, pops = [], []
    index = 0
    while index < len(changes):
        sides = [side for side in (changes[max(0, index - 3):index], changes[index + 2:index + 5]) if len(side)]
        typical = min(float(numpy.median(side)) for side in sides) if sides else 0.0
        if changes[index] <= max(floor, ratio * typical):
            index += 1
            continue
        frame = index + 1
        if frame + 1 < len(frames):
            neighbours_match = numpy.abs(frames[frame + 1] - frames[frame - 1]).mean() <= max(floor, ratio * typical)
            if neighbours_match:
                glitches.append(frame)
                index += 2
                continue
        if is_spike(changes, index):
            pops.append(frame)
        index += 1
    return glitches, pops


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("video")
    parser.add_argument("--cuts", default="", help="planned hard cuts in seconds, comma separated")
    parser.add_argument("--from", dest="start", type=float)
    parser.add_argument("--to", dest="end", type=float)
    parser.add_argument("--floor", type=float, default=5.0, help="smallest mean change (0 to 255) to report")
    arguments = parser.parse_args()
    fps = frame_rate(arguments.video)
    offset = arguments.start or 0.0
    cuts = [float(value) for value in arguments.cuts.split(",") if value.strip()]
    glitches, pops = find_jumps(read_frames(arguments.video, arguments.start, arguments.end), arguments.floor)
    found = 0
    for frame in glitches:
        found += 1
        print(f"GLITCH at {offset + frame / fps:.3f} s (frame {round(offset * fps) + frame}): this frame differs from both "
              "neighbours. Render stills around it; if they change smoothly, re-render with --concurrency=1.")
    for frame in pops:
        seconds = offset + frame / fps
        if any(abs(seconds - cut) <= 1.5 / fps for cut in cuts):
            continue
        found += 1
        print(f"POP at {seconds:.3f} s (frame {round(offset * fps) + frame}): something appears or vanishes in one frame. "
              "Move or fade it in and out, or list the time with --cuts if it is a planned cut.")
    if found:
        sys.exit(1)
    print("no glitches or pops")


if __name__ == "__main__":
    main()
