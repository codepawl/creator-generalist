# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Cut a subject out of a print into its own layer for 2.5D parallax, and fill the hole it leaves.

The subject is a hand-traced polygon (--polygon, in print pixels read off a gridded crop), or the dark pixels inside a
box (--box, fractions of the print), which works only when the subject stands on a light ground. Writes
<name>_<layer>.png (the subject on transparent, with a thin cream scissor-cut rim) and <name>_<layer>_bg.png (the
print with the subject filled from its surroundings, so a cut-out that drifts a little never shows a double).
Both keep the print size, so the cut-out lays on the filled print pixel for pixel.

Usage: uv run scripts/cut_layer.py <print.png> --layer plane --polygon "x,y x,y ..." [--rim 6] [--grow 14]
       uv run scripts/cut_layer.py <print.png> --layer plane --box 0.07 0.06 0.62 0.30 --dark 80
"""
import argparse
from pathlib import Path

import numpy
from PIL import Image
from scipy import ndimage


def subject_mask(gray, box, dark, cut_below):
    height, width = gray.shape
    left, top, right, bottom = (int(box[0] * width), int(box[1] * height), int(box[2] * width), int(box[3] * height))
    mask = numpy.zeros_like(gray, bool)
    region = gray[top:bottom, left:right] < dark
    mask[top:bottom, left:right] = region
    if cut_below is not None:
        mask[int(cut_below * height):] = False
    mask = ndimage.binary_opening(mask, iterations=2)
    mask = ndimage.binary_closing(mask, iterations=6)
    mask = ndimage.binary_fill_holes(mask)
    labels, count = ndimage.label(mask)
    if count == 0:
        raise SystemExit("no dark subject in the box: raise --dark or move --box")
    sizes = ndimage.sum(mask, labels, range(1, count + 1))
    return labels == (int(numpy.argmax(sizes)) + 1)


def traced_mask(shape, polygon):
    """A hand-traced outline: threshold matting fails when the subject touches dark smoke or shadow."""
    from PIL import ImageDraw

    canvas = Image.new("L", (shape[1], shape[0]), 0)
    points = [tuple(float(value) for value in pair.split(",")) for pair in polygon.split()]
    ImageDraw.Draw(canvas).polygon(points, fill=255)
    return numpy.asarray(canvas) > 0


def fill_hole(rgb, hole):
    """Diffuse the surrounding colour into the hole, then add the print's own grain back so it does not read flat."""
    filled = rgb.copy()
    known = ~hole
    for _ in range(60):
        blurred = numpy.stack([ndimage.uniform_filter(filled[..., channel] * known, 9) for channel in range(3)], -1)
        weight = ndimage.uniform_filter(known.astype(numpy.float32), 9)[..., None]
        estimate = blurred / numpy.maximum(weight, 1e-3)
        filled[hole] = estimate[hole]
        known = known | (weight[..., 0] > 0.2)
    grain = rgb - numpy.stack([ndimage.gaussian_filter(rgb[..., channel], 2) for channel in range(3)], -1)
    shifted = numpy.roll(grain, (37, 53), axis=(0, 1))
    filled[hole] += shifted[hole]
    return numpy.clip(filled, 0, 255)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("print_path")
    parser.add_argument("--layer", required=True)
    parser.add_argument("--box", nargs=4, type=float, help="find the dark subject inside this box (fractions)")
    parser.add_argument("--polygon", help="or trace it by hand: \"x,y x,y ...\" in print pixels, read off a gridded crop")
    parser.add_argument("--dark", type=float, default=80)
    parser.add_argument("--below-line", type=float, default=None, help="drop the mask under this height fraction")
    parser.add_argument("--rim", type=int, default=5, help="white scissor-cut rim in pixels")
    parser.add_argument("--grow", type=int, default=14, help="fill this far past the rim, so halos at the old edge go too")
    arguments = parser.parse_args()
    source = Image.open(arguments.print_path).convert("RGBA")
    rgba = numpy.asarray(source, numpy.float32)
    rgb, alpha = rgba[..., :3], rgba[..., 3]
    gray = rgb.mean(-1)
    if arguments.polygon:
        mask = traced_mask(gray.shape, arguments.polygon)
    else:
        mask = subject_mask(gray, arguments.box, arguments.dark, arguments.below_line)
    outline = ndimage.binary_dilation(mask, iterations=arguments.rim)
    cut = numpy.zeros_like(rgba)
    cut[outline, :3] = [244, 239, 226]
    cut[outline, 3] = 255
    cut[mask, :3] = rgb[mask]
    stem = Path(arguments.print_path).with_suffix("")
    Image.fromarray(cut.astype(numpy.uint8)).save(f"{stem}_{arguments.layer}.png")
    hole = ndimage.binary_dilation(mask, iterations=arguments.rim + arguments.grow) & (alpha > 0)
    background = numpy.dstack([fill_hole(rgb, hole), alpha])
    Image.fromarray(background.astype(numpy.uint8)).save(f"{stem}_{arguments.layer}_bg.png")
    ys, xs = numpy.where(outline)
    height, width = gray.shape
    print(f"{arguments.layer}: box x {xs.min() / width:.3f}-{xs.max() / width:.3f} y {ys.min() / height:.3f}-{ys.max() / height:.3f}, "
          f"area {mask.mean():.3f} of the print")


if __name__ == "__main__":
    main()
