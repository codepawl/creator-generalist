"""Tests for cut_layer.py on a synthetic print: a dark square on a light, grainy ground.

Run: uv run --no-project --with pytest --with numpy --with scipy --with pillow pytest scripts/test_cut_layer.py
"""

import pathlib
import subprocess
import sys

import pytest

numpy = pytest.importorskip("numpy")
pytest.importorskip("scipy")
Image = pytest.importorskip("PIL.Image")

SCRIPT = pathlib.Path(__file__).resolve().parent / "cut_layer.py"


def make_print(path):
    generator = numpy.random.default_rng(3)
    pixels = numpy.full((200, 300, 3), 200.0) + generator.normal(0, 6, (200, 300, 3))
    pixels[60:140, 100:200] = 30
    rgba = numpy.dstack([numpy.clip(pixels, 0, 255), numpy.full((200, 300), 255.0)]).astype(numpy.uint8)
    Image.fromarray(rgba).save(path)


def run_cut(tmp_path, *arguments):
    source = tmp_path / "print.png"
    make_print(source)
    result = subprocess.run([sys.executable, str(SCRIPT), str(source), "--layer", "subject", *arguments],
                            capture_output=True, text=True, check=True)
    cut = numpy.asarray(Image.open(tmp_path / "print_subject.png"))
    background = numpy.asarray(Image.open(tmp_path / "print_subject_bg.png")).astype(float)
    return result.stdout, cut, background


def test_polygon_cut_keeps_the_subject_and_fills_the_hole(tmp_path):
    stdout, cut, background = run_cut(tmp_path, "--polygon", "100,60 199,60 199,139 100,139", "--rim", "3")
    assert "subject: box" in stdout
    assert cut.shape == (200, 300, 4)
    assert cut[100, 150, 3] == 255 and cut[100, 150, 0] < 60
    assert cut[10, 10, 3] == 0
    assert cut[100, 101 - 3, 3] == 255
    assert background[100, 150, :3].mean() > 150


def test_box_cut_finds_the_dark_subject(tmp_path):
    _, cut, background = run_cut(tmp_path, "--box", "0.2", "0.2", "0.8", "0.8", "--dark", "80")
    assert cut[100, 150, 3] == 255
    assert cut[20, 20, 3] == 0
    assert background[100, 150, :3].mean() > 150
