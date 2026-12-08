"""measure_motion.py on synthetic clips whose camera path is known: a hold, an ease-out pan and a linear push-in."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy
import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import measure_motion  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg is not installed")
WIDTH, HEIGHT, FPS = 384, 216, 30


def texture():
    rng = numpy.random.default_rng(7)
    small = rng.random((90, 160)) * 255
    from PIL import Image
    return numpy.asarray(Image.fromarray(small.astype(numpy.uint8)).resize((1600, 900), Image.BICUBIC), float)


def camera_frame(board, centre_x, centre_y, zoom):
    from scipy import ndimage
    rows, columns = numpy.mgrid[0:HEIGHT, 0:WIDTH].astype(float)
    source_rows = centre_y + (rows - HEIGHT / 2) / zoom
    source_columns = centre_x + (columns - WIDTH / 2) / zoom
    return ndimage.map_coordinates(board, [source_rows, source_columns], order=1)


def write_clip(path, cameras):
    board = texture()
    process = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{WIDTH}x{HEIGHT}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(path)],
                               stdin=subprocess.PIPE)
    for centre_x, centre_y, zoom in cameras:
        process.stdin.write(numpy.clip(camera_frame(board, centre_x, centre_y, zoom), 0, 255).astype(numpy.uint8).tobytes())
    process.stdin.close()
    process.wait()


def ease_out(amount):
    return 1 - (1 - amount) ** 3


def test_pan_with_ease_out_is_found_with_its_shape(tmp_path):
    cameras = [(600, 450, 1.0)] * 15
    cameras += [(600 + 192 * ease_out(k / 29), 450, 1.0) for k in range(30)]
    cameras += [(792, 450, 1.0)] * 15
    clip = tmp_path / "pan.mp4"
    write_clip(clip, cameras)
    measure_motion.analyse(clip, 0.0, None, tmp_path / "out")
    result = json.loads((tmp_path / "out" / "motion.json").read_text())
    moves = [segment for shot in result["shots"] for segment in shot["segments"] if segment["kind"] == "move"]
    assert len(result["cuts"]) == 0
    assert len(moves) == 1
    assert moves[0]["ease"] == "ease-out"
    assert 0.4 < moves[0]["pan_frame_widths"] < 0.6


def test_linear_push_in_reads_as_drift_or_linear_zoom(tmp_path):
    cameras = [(800, 450, 1.0 + 0.004 * k) for k in range(60)]
    clip = tmp_path / "push.mp4"
    write_clip(clip, cameras)
    measure_motion.analyse(clip, 0.0, None, tmp_path / "out")
    result = json.loads((tmp_path / "out" / "motion.json").read_text())
    segments = [segment for shot in result["shots"] for segment in shot["segments"]]
    total_zoom = sum(segment["zoom_percent"] for segment in segments)
    assert 15 < total_zoom < 32
    moves = [segment for segment in segments if segment["kind"] == "move"]
    assert all(move["ease"] == "linear" for move in moves)


def test_hard_cut_splits_two_shots(tmp_path):
    cameras = [(500, 300, 1.0)] * 20 + [(1100, 650, 1.6)] * 20
    clip = tmp_path / "cut.mp4"
    write_clip(clip, cameras)
    measure_motion.analyse(clip, 0.0, None, tmp_path / "out")
    result = json.loads((tmp_path / "out" / "motion.json").read_text())
    assert len(result["cuts"]) == 1
    assert abs(result["cuts"][0] - 20 / FPS) < 0.05
    assert len(result["shots"]) == 2
