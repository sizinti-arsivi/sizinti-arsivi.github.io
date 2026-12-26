"""Trace the masthead (source.png) into the site's logo and favicon SVGs.

    uv run --with potracer --with numpy --with pillow --with scipy python tools/logo/trace.py

source.png is the magazine's masthead redrawn: white blackletter "Sızıntı" on a red box, with the blue
drip running down the right edge. The script separates the three colours, draws the box as an exact
rectangle, traces the letters and the drip with potrace, and writes:
  site/src/lib/assets/logo.svg     the masthead, transparent background
  site/src/lib/assets/favicon.svg  the "S" on the red box
"""

from pathlib import Path

import numpy as np
import potrace
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "site" / "src" / "lib" / "assets"
RED, BLUE, WHITE = "#ff0000", "#0285e6", "#fff"  # sampled from source.png

a = np.asarray(Image.open(HERE / "source.png").convert("RGB")).astype(int)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
red = (R > 170) & (G < 110) & (B < 110)
blue = (B > 150) & (R < 110) & (B - R > 80)
white = np.minimum(np.minimum(R, G), B) > 205

# The red box: the rows and columns that are mostly red (ignores the soft shadow around it).
rows, cols = np.where(red.mean(axis=1) > 0.5)[0], np.where(red.mean(axis=0) > 0.3)[0]
bx0, bx1, by0, by1 = cols.min(), cols.max() + 1, rows.min(), rows.max() + 1
inbox = np.zeros_like(red)
inbox[by0:by1, bx0:bx1] = True
white &= inbox
dy, dx = np.where(blue)
x0, y0, x1, y1 = min(bx0, dx.min()), min(by0, dy.min()), max(bx1, dx.max() + 1), max(by1, dy.max() + 1)
W, H = x1 - x0, y1 - y0


def trace(mask: np.ndarray) -> str:
    """SVG path data for the True pixels of a mask, in logo coordinates."""
    smooth = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    m = (np.asarray(smooth) > 127)[y0:y1, x0:x1]
    curves = potrace.Bitmap(~m).trace(turdsize=20, alphamax=1.0, opticurve=True, opttolerance=0.2)  # fills False
    d = []
    for c in curves:
        d.append(f"M{c.start_point.x:.1f} {c.start_point.y:.1f}")
        for s in c.segments:
            if s.is_corner:
                d.append(f"L{s.c.x:.1f} {s.c.y:.1f}L{s.end_point.x:.1f} {s.end_point.y:.1f}")
            else:
                d.append(
                    f"C{s.c1.x:.1f} {s.c1.y:.1f} {s.c2.x:.1f} {s.c2.y:.1f} {s.end_point.x:.1f} {s.end_point.y:.1f}"
                )
        d.append("Z")
    return "".join(d)


letters, drip = trace(white), trace(blue)
box = f'<rect x="{bx0 - x0}" y="{by0 - y0}" width="{bx1 - bx0}" height="{by1 - by0}" fill="{RED}"/>'
logo = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{box}'
    f'<path fill="{WHITE}" fill-rule="evenodd" d="{letters}"/>'
    f'<path fill="{BLUE}" fill-rule="evenodd" d="{drip}"/></svg>\n'
)
(ASSETS / "logo.svg").write_text(logo, encoding="utf-8")

# Favicon: the "S" alone, centred on a square of the red box. The letters overlap horizontally, so the S is
# the connected shapes whose centre lies in the first quarter of the box.
labels, n = ndimage.label(white)
centres = ndimage.center_of_mass(white, labels, range(1, n + 1))
s_ids = [i + 1 for i, (_, cx) in enumerate(centres) if cx < bx0 + (bx1 - bx0) / 4]
s_only = np.isin(labels, s_ids)
sx = np.where(s_only.any(axis=0))[0]
side = by1 - by0
fx = (sx.min() + sx.max()) / 2 - x0 - side / 2
favicon = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{fx:.0f} {by0 - y0} {side} {side}">'
    f'<rect x="{fx:.0f}" y="{by0 - y0}" width="{side}" height="{side}" rx="{side // 8}" fill="{RED}"/>'
    f'<path fill="{WHITE}" fill-rule="evenodd" d="{trace(s_only)}"/></svg>\n'
)
(ASSETS / "favicon.svg").write_text(favicon, encoding="utf-8")
print(f"logo {W}×{H}, {len(logo) // 1024} KB; favicon {len(favicon) // 1024} KB")
