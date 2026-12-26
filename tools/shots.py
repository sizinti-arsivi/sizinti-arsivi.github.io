"""Screenshots of the locally served site, for checking pages visually.

Serve the build first:   python3 -m http.server 4173 --directory site/build
Then:                    uv run --with playwright python tools/shots.py <out_dir> <shot> [<shot> ...]

A shot is  name=/path/[@phone|@desktop][:full][:dark][:click=<css selector>]
  e.g.     issue=/sayi/252/@phone   popup=/sayi/252/:click=button.trigger   samt=/sayi/252/samt/:full:dark

Uses an already downloaded Playwright Chromium if there is one (SHOTS_CHROMIUM=path overrides),
otherwise Playwright's default (run `uv run --with playwright playwright install chromium` once).
"""

import glob
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("SHOTS_BASE", "http://127.0.0.1:4173")
VIEWPORTS = {"phone": {"width": 390, "height": 844}, "desktop": {"width": 1280, "height": 860}}
SCROLL = """async () => {
  for (let y = 0; y < document.body.scrollHeight; y += 600) {
    window.scrollTo(0, y);
    await new Promise((r) => setTimeout(r, 120));
  }
  window.scrollTo(0, 0);
}"""


def chromium() -> str | None:
    if os.environ.get("SHOTS_CHROMIUM"):
        return os.environ["SHOTS_CHROMIUM"]
    found = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))
    return found[-1] if found else None


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chromium())
        for spec in sys.argv[2:]:
            name, rest = spec.split("=", 1)
            path, *opts = rest.split(":")
            path, device = (path.split("@") + ["desktop"])[:2]
            ctx = browser.new_context(
                viewport=VIEWPORTS[device],
                color_scheme="dark" if "dark" in opts else "light",
            )
            page = ctx.new_page()
            page.goto(BASE + path, wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            if "full" in opts:  # scroll through so lazy images load
                page.evaluate(SCROLL)
                page.wait_for_load_state("networkidle")
            for o in opts:
                if o.startswith("click="):
                    page.click(o[len("click=") :])
                    page.wait_for_timeout(400)
            page.screenshot(path=str(out / f"{name}.png"), full_page="full" in opts)
            print(f"{out / name}.png  ({device}) {page.title()}")
            ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
