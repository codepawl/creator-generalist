"""style_profile.py: the bezier fit recovers a known curve, and noise and cut-transition moves are dropped."""
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import style_profile  # noqa: E402


def test_fit_recovers_a_known_bezier():
    peak_at, peakedness = style_profile.bezier_shape(0.5, 0.3)
    x1, _, x2, _ = style_profile.fit_bezier(peak_at, peakedness)
    fitted_peak, fitted_height = style_profile.bezier_shape(x1, x2)
    assert abs(fitted_peak - peak_at) < 0.03
    assert abs(fitted_height - peakedness) < 0.2


def move(start, seconds, pan, zoom, peak_at=0.4):
    return {"kind": "move", "start": start, "seconds": seconds, "pan_frame_widths": pan, "zoom_percent": zoom,
            "ease": "ease-in-out", "peak_at": peak_at, "peakedness": 2.4}


def test_noise_short_and_transition_moves_are_dropped():
    shot = {"start": 0.0, "seconds": 10.0, "segments": [
        move(0.5, 2.0, 0.2, 5.0),
        move(3.0, 1.0, 0.002, 0.3),
        move(4.5, 0.2, 0.3, 4.0),
        move(8.5, 1.5, 0.1, 20.0, peak_at=0.95),
    ]}
    kept = style_profile.clean_moves(shot)
    assert [segment["start"] for segment in kept] == [0.5]


def test_gesture_runs_find_the_same_push_repeated():
    moves = [move(0, 2, 0.02, 12), move(3, 2, 0.03, 9), move(6, 2, 0.02, 15), move(9, 2, 0.4, 2), move(12, 2, 0.01, -20)]
    runs = style_profile.gesture_runs(moves)
    assert runs["longest_run"] == 3
    assert runs["longest_run_gesture"] == "push-in"
    assert runs["share"] == {"pan": 0.2, "pull-out": 0.2, "push-in": 0.6}
