"""Make the recordings the site plays, from materials/archives/audio/ and the
matches in sources/audio-matches.csv.

    uv run --no-project --with imageio-ffmpeg python sources/make_audio.py [--dry-run]

One recording per article, as mono 48 kbit/s MP3 (speech; about a third of the original size), without the
original file's tags. Writes:

- ses-1/<issue>/<slug>.mp3, in the clone of the repository `ses-1` next to this repository, which serves it
  at /ses-1/. When that is full, new files go to `ses-2` (at /ses-2/), and so on.
- sources/audio.csv, which the pipeline reads: issue, article ID, file, link, seconds, bytes, source, part
  (what is read, when it isn't the whole article).
  Tracks we have no copy of get a link instead of a file. Issues in `also_in` of audio-matches.csv
  printed the same text: their article plays the same file.

Files that exist are kept: delete one to make it again. Steps: docs/add-source.md.
"""

import csv
import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote

from paths import ARCHIVES, ROOT

ARCHIVE = ARCHIVES / "audio"
OUT = ROOT.parent  # the folder with the clones of our repositories
MATCHES = ROOT / "sources" / "audio-matches.csv"
LIST = ROOT / "sources" / "audio.csv"
FIELDS = ["issue", "id", "file", "link", "seconds", "bytes", "source", "part"]
JOBS = 8
BYTES_PER_SECOND = 48_000 // 8
FULL = 950_000_000  # GitHub Pages allows 1 GB per repository


def key(name: str) -> str:
    """File names lost their punctuation on the way ("Gurbet: 1" → "Gurbet_ 1"): compare letters, digits."""
    return re.sub(r"[\W_]+", "", name).lower()


def original(url: str, by_name: dict[str, Path]) -> Path:
    """The local copy of a recording listed in audio-matches.csv."""
    name = unquote(url).split("?")[0].rsplit("/", 1)[-1]
    if m := re.search(r"/(\d+)\.zip#(.+)$", unquote(url)):
        return ARCHIVE / "wayback" / m[1] / m[2].rsplit("/", 1)[-1]
    if "sizinti.com.tr" in url:
        return ARCHIVE / "wayback" / "single" / f"sizinti-wayback_{name}"
    return by_name[key(name)]


def preference(row: dict) -> tuple:
    """Of two readings of one article, the magazine's own first, then the reader heard most."""
    own = "sizinti.com.tr" in row["url"] or "/Szzntn/" in row["url"]
    return (not own, row["reader"] != "Yusuf Ziya Özkan")


def front_matter(issue: str, slug: str) -> tuple[int, str]:
    article = ROOT / "content" / "issues" / issue / f"{slug}.md"
    head = article.read_text(encoding="utf-8").split("\n---", 1)[0]
    title = re.search(r"^title: (.*)$", head, re.M)[1]
    if title[0] == "'":
        title = title[1:-1].replace("''", "'")
    return int(re.search(r"^id: (\d+)$", head, re.M)[1]), title


def place(name: str, seconds: int, sizes: dict[str, int]) -> Path:
    """Where a recording is, or goes: files stay where they are, new ones go to the first folder with room."""
    if found := sorted(OUT.glob(f"ses-*/{name}")):
        return found[0]
    size, n = seconds * BYTES_PER_SECOND, 1
    while sizes[folder := f"ses-{n}"] + size > FULL:
        n += 1
    sizes[folder] += size
    return OUT / folder / name


def convert(ffmpeg: str, parts: list[Path], out: Path, title: str, issue: str) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    inputs = [x for p in parts for x in ("-i", str(p))]
    streams = "".join(f"[{i}:a:0]" for i in range(len(parts)))
    tmp = out.with_suffix(".part")
    cmd = [ffmpeg, "-v", "error", "-y", *inputs]
    cmd += ["-filter_complex", f"{streams}concat=n={len(parts)}:v=0:a=1[a]", "-map", "[a]"]
    cmd += ["-map_metadata", "-1", "-metadata", f"title={title}"]
    cmd += ["-metadata", f"album=Sızıntı, {issue}. sayı"]
    cmd += ["-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "48k", "-f", "mp3", str(tmp)]
    subprocess.run(cmd, check=True)
    tmp.rename(out)


def main(dry_run: bool) -> None:
    import imageio_ffmpeg

    by_name = {key(f.name): f for f in (ARCHIVE / "archive.org").rglob("*") if f.is_file()}
    articles = defaultdict(list)
    with MATCHES.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            articles[row["issue"], row["slug"]].append(row)
    sizes = defaultdict(int)
    for f in OUT.glob("ses-*/*/*.mp3"):
        sizes[f.relative_to(OUT).parts[0]] += f.stat().st_size
    rows, jobs = [], []
    for (issue, slug), found in articles.items():
        article_id, title = front_matter(issue, slug)
        best = sorted(found, key=preference)[0]
        parts = [r for r in found if re.search(r"_\d_yusuf", r["url"])] or [best]  # 361 comes in two parts
        row = {"issue": issue, "id": article_id, "seconds": sum(int(r["seconds"]) for r in parts)}
        row |= {"source": best["source"], "part": best["part"]}
        if best["source"] == "SoundCloud":
            rows.append(row | {"link": best["url"]})
            continue
        out = place(f"{issue}/{slug}.mp3", row["seconds"], sizes)
        row["file"] = out.relative_to(OUT).as_posix()
        rows.append(row)
        for other in best["also_in"].split():  # issues that printed the same text play the same file
            if (other, slug) not in articles:
                rows.append(row | {"issue": other, "id": front_matter(other, slug)[0]})
        if not out.exists():
            jobs.append(([original(r["url"], by_name) for r in parts], out, title, issue))
    hours = sum(r["seconds"] for r in rows) / 3600
    print(f"{len(rows)} articles, {hours:.1f} hours; to convert: {len(jobs)}")
    if dry_run:
        return
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    with ThreadPoolExecutor(JOBS) as pool:
        list(pool.map(lambda j: convert(ffmpeg, *j), jobs))
    for r in rows:
        if "file" in r:
            r["bytes"] = (OUT / r["file"]).stat().st_size
    rows.sort(key=lambda r: (int(r["issue"]), r["id"]))
    with LIST.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for folder, size in sorted(sizes.items()):
        print(f"{folder}: {size / 1e6:.0f} MB")


if __name__ == "__main__":
    main("--dry-run" in sys.argv[1:])
