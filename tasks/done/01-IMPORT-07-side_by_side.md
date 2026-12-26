### Task: Side-by-side review

**Status**
- [x] Done

**Story**
- 01-IMPORT.md

**Dependencies**
- 01-IMPORT-06-write_content.md

**Goal**
- Check every article of issue 252 against the original.

**Done When**
- [x] A generated review page shows the original HTML and the rendered Markdown side by side for all 16 articles (rendered with markdown-it-py, same plugins as the site)
- [x] Every difference either fixed in the converter or noted in the report
- [x] The project owner has reviewed the page

**Notes**
- `uv run sizinti-import --issue 252 --review` → `pipeline/review/252.html`.
- Automated check: plain text of all 16 articles is identical to the original; only Ölçü's "* * *" separators became thematic breaks.
- The project owner reviewed it ("looks good") and asked for page ranges ("s. 2–6"); added as `page_end`.
