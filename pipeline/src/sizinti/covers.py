"""Straighten the tilted product photos that stand in for 33 covers of 2012–2015.

All 33 come from one 3D mock-up template, 247×230 px, with the magazine at the same angle. The four
corners of the cover in that template (the median of an automatic detection on all 33) are mapped onto
a flat rectangle. Nothing is redrawn: every pixel comes from the photo.
"""

from PIL import Image

TEMPLATE_SIZE = (247, 230)
# top-left, top-right, bottom-right, bottom-left of the cover in the template
TEMPLATE_CORNERS = [(11.0, 17.0), (140.0, 14.0), (228.0, 164.0), (68.0, 216.0)]
INSET = 0.97  # pull the corners in a little so the page edges and the shadow stay out
SIZE = (300, 400)  # a cover's proportions (3:4)


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting (8 equations: no need for numpy)."""
    n = len(b)
    m = [row[:] + [rhs] for row, rhs in zip(a, b, strict=True)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[pivot] = m[pivot], m[col]
        for r in range(n):
            if r != col and m[r][col]:
                f = m[r][col] / m[col][col]
                m[r] = [x - f * y for x, y in zip(m[r], m[col], strict=True)]
    return [m[i][n] / m[i][i] for i in range(n)]


def _coefficients(dst: list[tuple[float, float]], src: list[tuple[float, float]]) -> list[float]:
    """The 8 coefficients of PIL's perspective transform: for each output point, where to read."""
    a, b = [], []
    for (x, y), (u, v) in zip(dst, src, strict=True):
        a += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return _solve(a, b)


def straighten(im: Image.Image) -> Image.Image:
    """The cover in a mock-up photo, seen front-on."""
    if im.size != TEMPLATE_SIZE:
        raise ValueError(f"not the mock-up template: {im.size}")
    cx = sum(x for x, _ in TEMPLATE_CORNERS) / 4
    cy = sum(y for _, y in TEMPLATE_CORNERS) / 4
    src = [(cx + (x - cx) * INSET, cy + (y - cy) * INSET) for x, y in TEMPLATE_CORNERS]
    w, h = SIZE
    coeffs = _coefficients([(0, 0), (w, 0), (w, h), (0, h)], src)
    return im.convert("RGB").transform(SIZE, Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
