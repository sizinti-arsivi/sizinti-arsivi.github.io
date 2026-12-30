"""Convert source JPEGs to WebP with stable, meaningful names."""

from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

from .cd import Cd
from .covers import straighten

MAX_WIDTH = 1600
THUMB_WIDTH = 400
QUALITY = 80


def to_webp(src: Path | Image.Image, dst: Path, max_width: int = MAX_WIDTH) -> tuple[int, int]:
    """Write src (a file or an image) as WebP, scaled down to max_width if wider. Returns the output size."""
    with src if isinstance(src, Image.Image) else Image.open(src) as im:
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "PA") else "RGB")
        if im.width > max_width:
            im = im.resize((max_width, round(im.height * max_width / im.width)), Image.Resampling.LANCZOS)
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst, "WEBP", quality=QUALITY, method=6)
        return im.size


@dataclass
class Rename:
    article: str
    original: str
    name: str
    width: int
    height: int


@dataclass
class IssueImages:
    cd: Cd | None  # None for EPUB-only issues: their paths resolve inside the EPUB (`root`)
    out_dir: Path
    renames: list[Rename] = field(default_factory=list)

    def resolver(self, slug: str, root: Path | None = None):
        """Image resolver for one article: names images <slug>-1.webp, -2… in order of first appearance.

        `root` resolves paths inside another folder instead of the CD (an EPUB, for text taken from it).
        """
        seen: dict[str, tuple[str, int, int]] = {}

        def find(src: str) -> Path | None:
            if root is None:
                return self.cd.find_file(src) if self.cd else None
            path = (root / src).resolve()
            return path if path.is_file() and path.is_relative_to(root.resolve()) else None

        def resolve(src: str) -> tuple[str, int, int] | None:
            path = find(src)
            if path is None:
                return None
            key = str(path)
            if key not in seen:
                name = f"{slug}-{len(seen) + 1}.webp"
                w, h = to_webp(path, self.out_dir / name)
                seen[key] = (name, w, h)
                self.renames.append(Rename(slug, src, name, w, h))
            return seen[key]

        return resolve

    def cover(self, path: Path | None, side: str, note: str | None = None) -> dict | None:
        """`note` says what is weak about the image (thumbnail, mockup, no-text, no-logo), if anything."""
        if path is None:
            return None
        name, thumb = f"cover-{side}.webp", f"cover-{side}-tn.webp"
        source: Path | Image.Image = path
        if note == "mockup":  # a tilted photo of the magazine: straighten it (covers.py)
            with Image.open(path) as im:
                source, note = straighten(im), "straightened"
        w, h = to_webp(source.copy() if isinstance(source, Image.Image) else source, self.out_dir / name)
        to_webp(
            source.copy() if isinstance(source, Image.Image) else source, self.out_dir / thumb, THUMB_WIDTH
        )
        original = path.relative_to(self.cd.root).as_posix() if self.cd else f"{path.parent.name}/{path.name}"
        self.renames.append(Rename(f"cover-{side}", original, name, w, h))
        cover = {"src": name, "thumb": thumb, "width": w, "height": h}
        if note:
            cover["note"] = note
        return cover
