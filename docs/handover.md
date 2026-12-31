# Handover

The archive is built so that it can be handed over, for example to those who continue the magazine. Everything that holds state is listed here. Nothing else is needed: the site has no server, database or accounts of its own.

## What there is

| Thing | Where | What handing it over means |
|---|---|---|
| Code, content, how-tos | GitHub repository `sizinti-arsivi/sizinti-arsivi.github.io` | transfer through the organization (below) |
| The live site | GitHub Pages of that repository | moves with the repository |
| Source archives (5 CDs, 8 EPUBs) | private repository `sizinti-arsivi/sources`, as release assets | moves with the organization |
| Specs, notes, finished tasks | private repository `sizinti-arsivi/workspace`, folder `sizinti/` | moves with the organization; copy the folder out if the other project in it stays behind |
| PDFs of printed issues | assets of the release `pdf` in the site's repository | move with the repository |
| Domain (if any) | the registrar account that owns it | the registrar's own transfer or "push" to the new owner's account |
| Recordings the site plays | public repositories `sizinti-arsivi/ses-1` (then `ses-2`…), each with GitHub Pages | move with the organization |
| 15 readings on SoundCloud | links in `content/` | only links; the account belongs to whoever uploaded |

There are no passwords, API keys or tokens in the repository. Deployment uses GitHub's built-in Actions token.

## Steps

1. **GitHub organization.**
   - Add the new owners to `sizinti-arsivi` as **Owners** (Organization → People → Invite).
   - Once they've accepted and can see all repositories and the Actions runs, remove the previous owners, or keep them as members if both sides want that.
   - Alternatively, transfer all the repositories to an organization the new owner already has (Settings → Danger Zone → Transfer). The new organization's site repository must then be renamed to `<their-organization>.github.io`, or given a custom domain (docs/deploy.md).
2. **Domain.** If the site uses a domain, transfer it at the registrar, or register a new one in the new owner's name and set it in Settings → Pages → Custom domain. Old `github.io` links redirect to the custom domain automatically.
3. **Check.** Have the new owner push a small change (e.g. a word in `README.md`) and watch the Actions run deploy it.
4. **Knowledge.** Point them to:
   - `README.md`: folders
   - `docs/build.md`, `docs/deploy.md`, `docs/add-source.md`: how to work
   - in the repository `workspace`, folder `sizinti/`:
     - `specs/BRD.md`, `specs/TECH-SPEC.md`: what and why
     - `notes/sources.md`: everything known about the sources and their problems
     - `notes/design.md`: the design and its rules
     - `notes/title-typos*.md`, `notes/author-names.md`: how the corrections were decided
   - `pipeline/fixes.yaml`: every correction made, with reasons

## What the new owner decides

- **Corrections.** Titles, issue numbers and authors in `pipeline/fixes.yaml`. Article text is never changed, except for letters destroyed by a broken encoding in the source files (`damaged_letters` in the same file).
- **Unknown authors.** 60 articles in volumes 21–25 have author IDs that aren't in the CD databases (`notes/sources.md`).
- **Attribution.** Articles printed as "Sızıntı" or "* * *" are shown with the author the EPUBs name, plus a note on what was printed (specs/BRD.md, Decisions).
- **Name, domain, and where it is hosted.** Expect the site to be blocked in Turkey (specs/BRD.md, Risks).
