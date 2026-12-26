"""Convert source JPEGs to WebP with stable, meaningful names."""

from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

from .cd import Cd

MAX_WIDTH = 1600
THUMB_WIDTH = 400
QUALITY = 80


def to_webp(src: Path, dst: Path, max_width: int = MAX_WIDTH) -> tuple[int, int]:
    """Write src as WebP, scaled down to max_width if wider. Returns the output size."""
    with Image.open(src) as im:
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
    cd: Cd
    out_dir: Path
    renames: list[Rename] = field(default_factory=list)

    def resolver(self, slug: str):
        """Image resolver for one article: names images <slug>-1.webp, -2… in order of first appearance."""
        seen: dict[str, tuple[str, int, int]] = {}

        def resolve(src: str) -> tuple[str, int, int] | None:
            path = self.cd.find_file(src)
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

    def cover(self, path: Path | None, side: str) -> dict | None:
        if path is None:
            return None
        name, thumb = f"cover-{side}.webp", f"cover-{side}-tn.webp"
        w, h = to_webp(path, self.out_dir / name)
        to_webp(path, self.out_dir / thumb, THUMB_WIDTH)
        self.renames.append(Rename(f"cover-{side}", path.relative_to(self.cd.root).as_posix(), name, w, h))
        return {"src": name, "thumb": thumb, "width": w, "height": h}
