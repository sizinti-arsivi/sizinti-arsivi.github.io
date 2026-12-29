import argparse
import sys
from pathlib import Path

from . import gaps
from .cd import Cd
from .importer import import_issue, prune_indexes
from .issues import cd_folder, epub_folder, issue
from .review import write_review

ROOT = Path(__file__).resolve().parents[3]  # repository root


def issue_range(text: str) -> list[int]:
    """ "252" → [252]; "1-300" → [1, …, 300]; "6,13,301-303" → [6, 13, 301, 302, 303]."""
    numbers: list[int] = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        first, last = int(a), int(b or a)
        if last < first:
            raise argparse.ArgumentTypeError(f"bad range: {part}")
        numbers += range(first, last + 1)
    return numbers


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="sizinti-import", description="Turn source CDs and EPUBs into content/.")
    p.add_argument(
        "--issue",
        type=issue_range,
        required=True,
        help="issue numbers or ranges, e.g. 252, 1-300 or 6,13,301-303",
    )
    p.add_argument(
        "--sources",
        type=Path,
        default=ROOT / "sources" / "extracted",
        help="folder with the extracted CDs and EPUBs",
    )
    p.add_argument("--content", type=Path, default=ROOT / "content", help="output folder")
    p.add_argument("--fixes", type=Path, default=ROOT / "pipeline" / "fixes.yaml", help="corrections file")
    p.add_argument("--dry-run", action="store_true", help="show what would be imported, write nothing")
    p.add_argument("--review", action="store_true", help="also write a side-by-side review page")
    args = p.parse_args(argv)

    numbers: list[int] = args.issue
    single = len(numbers) == 1
    failed: list[int] = []
    totals = {"articles": 0, "images": 0, "fixes": 0, "warnings": 0}
    for n in numbers:
        iss = issue(n)
        cd = cd_folder(args.sources, iss.volume)
        epub = epub_folder(args.sources, iss.year)
        if single or args.dry_run:
            print(f"Issue {iss.number}: {iss.label}, cilt {iss.volume}")
            print(f"  CD:   {cd or 'none'}")
            print(f"  EPUB: {epub or 'none'}")
            print(f"  Out:  {args.content}")
        if cd is None and epub is None:
            print(f"Issue {n}: no source covers this issue.", file=sys.stderr)
            failed.append(n)
            continue
        if args.dry_run:
            continue
        try:
            r = import_issue(n, args.sources, args.content, args.fixes)
        except SystemExit as e:
            print(f"Issue {n}: {e}", file=sys.stderr)
            failed.append(n)
            continue
        n_warn = sum(len(w) for w in r.warnings.values())
        totals["articles"] += len(r.articles)
        totals["images"] += len(r.images.renames)
        totals["fixes"] += len(r.changes)
        totals["warnings"] += n_warn
        if single:
            print(
                f"Wrote {len(r.articles)} articles, {len(r.images.renames)} images, "
                f"{len(r.changes)} fixes, {n_warn} warnings."
            )
            print(f"Report: {args.content / 'reports' / f'{n}.md'}")
        else:
            line = f"{n:4} {iss.label:15} {len(r.articles):3} articles"
            print(f"{line} {len(r.images.renames):4} images {n_warn:3} warnings")
        if args.review:
            out = write_review(n, Cd(cd), args.content, ROOT / "pipeline" / "review" / f"{n}.html")
            print(f"Review: {out}")
    if not args.dry_run and (dropped := prune_indexes(args.content)):
        print(f"No article uses these any more, dropped from the indexes: {', '.join(dropped)}")
    if not args.dry_run:
        print(f"To recover from print: {gaps.write(args.content)}")
    if not single and not args.dry_run:
        done = len(numbers) - len(failed)
        print(
            f"Done: {done} issues, {totals['articles']} articles, {totals['images']} images, "
            f"{totals['fixes']} fixes, {totals['warnings']} warnings."
        )
    if failed:
        print(f"Not imported: {failed}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
