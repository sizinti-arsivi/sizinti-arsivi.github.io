import argparse
import sys
from pathlib import Path

from .cd import Cd
from .importer import import_issue
from .issues import cd_folder, epub_folder, issue
from .review import write_review

ROOT = Path(__file__).resolve().parents[3]  # repository root


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="sizinti-import", description="Turn source CDs and EPUBs into content/.")
    p.add_argument("--issue", type=int, required=True, help="issue number, e.g. 252")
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

    iss = issue(args.issue)
    cd = cd_folder(args.sources, iss.volume)
    epub = epub_folder(args.sources, iss.year)
    print(f"Issue {iss.number}: {iss.label}, cilt {iss.volume}")
    print(f"  CD:   {cd or 'none'}")
    print(f"  EPUB: {epub or 'none'}")
    print(f"  Out:  {args.content}")
    if cd is None and epub is None:
        print("No source covers this issue.", file=sys.stderr)
        return 1
    if args.dry_run:
        return 0
    r = import_issue(args.issue, args.sources, args.content, args.fixes)
    n_warn = sum(len(w) for w in r.warnings.values())
    print(
        f"Wrote {len(r.articles)} articles, {len(r.images.renames)} images, "
        f"{len(r.changes)} fixes, {n_warn} warnings."
    )
    print(f"Report: {args.content / 'reports' / f'{args.issue}.md'}")
    if args.review:
        out = write_review(
            args.issue, Cd(cd), args.content, ROOT / "pipeline" / "review" / f"{args.issue}.html"
        )
        print(f"Review: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
