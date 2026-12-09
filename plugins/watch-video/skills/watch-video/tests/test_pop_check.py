"""pop_check.py: a one-frame broken frame is a glitch, a paper that appears and stays is a pop, a smooth move is neither."""
import sys
from pathlib import Path

import numpy

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import pop_check  # noqa: E402


def sliding_frames(count=30):
    """A bright card sliding right two pixels a frame over a dark desk: smooth motion."""
    frames = numpy.full((count, 60, 80), 20, numpy.float32)
    for index in range(count):
        frames[index, 20:40, index * 2:index * 2 + 20] = 220
    return frames


def test_smooth_motion_has_no_jumps():
    assert pop_check.find_jumps(sliding_frames()) == ([], [])


def test_broken_single_frame_is_a_glitch():
    frames = sliding_frames()
    frames[12] = 20
    glitches, pops = pop_check.find_jumps(frames)
    assert glitches == [12]
    assert pops == []


def test_paper_that_appears_and_stays_is_a_pop():
    frames = sliding_frames()
    frames[18:, 45:58, 5:75] = 230
    glitches, pops = pop_check.find_jumps(frames)
    assert glitches == []
    assert pops == [18]


def test_eased_move_from_rest_is_not_a_pop():
    """A card that holds still, then eases into a fast slide: the first moving frames are calm on one side only."""
    frames = numpy.full((40, 60, 200), 20, numpy.float32)
    position = 0.0
    for index in range(40):
        if index >= 15:
            position += min(6.0, (index - 14) * 1.5)
        left = int(position)
        frames[index, 20:40, left:left + 20] = 220
    assert pop_check.find_jumps(frames) == ([], [])
