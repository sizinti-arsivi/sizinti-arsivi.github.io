# Deploy

The site is plain files in `site/build/`. They run on any static host. The project uses **GitHub Pages**, built and deployed by GitHub Actions on every push to `main`.

## One-time setup

1. **Organization.** Create a GitHub organization, e.g. `sizinti-arsivi`. Use an organization, not a personal account, so the project can be handed over (docs/handover.md).
2. **Site repository.** In the organization, create a **public** repository named exactly `<organization>.github.io`, e.g. `sizinti-arsivi.github.io`.
   - The site is served from the domain root (`/sayi/252/`, not `/repo/sayi/252/`), and its links are root-absolute. A repository with any other name is served under a sub-path and its links would break, unless it has a custom domain (below).
3. **Push** this repository to it. The project pushes over HTTPS with the GitHub CLI, so it doesn't depend on which SSH keys a computer has:

   ```
   gh auth login --hostname github.com --git-protocol https --web   # sign in as the organization's admin
   git config --local credential.https://github.com.helper ''
   git config --local --add credential.https://github.com.helper '!gh auth git-credential'
   git remote add origin https://github.com/sizinti-arsivi/sizinti-arsivi.github.io.git
   git push -u origin main
   ```

   Commits are authored with a neutral name and the account's GitHub noreply address (repository-local `git config user.name` / `user.email`). Personal names and e-mail addresses stay out of the public history.

4. **Pages.** In the repository, open Settings → Pages → Build and deployment → Source, and choose **GitHub Actions**. (Or: `gh api -X POST repos/sizinti-arsivi/sizinti-arsivi.github.io/pages -f build_type=workflow`.)
5. **Sources repository.** Create a **private** repository, e.g. `sizinti-arsivi/sources`. Make a release (e.g. `v1`) and attach the 13 archives listed in `sources/README.md`. Release assets can be up to 2 GB each. GitHub turns spaces in asset names into dots, so upload the CD archives without spaces (`SIZINTI-01-05.rar`).

6. **Recordings repository.** Create a **public** repository named `ses-1`. Clone it next to this repository: `sources/make_audio.py` writes the recordings there. Add a README and an empty `.nojekyll`. In Settings → Pages choose **Deploy from a branch**, `main`, `/ (root)`. It is served at `/ses-1/` on the site's address. Steps for new recordings: docs/add-source.md.

The current setup: organization `sizinti-arsivi`; site repository `sizinti-arsivi.github.io` (live at https://sizinti-arsivi.github.io/); private `sources` with release `v1`; public `ses-1` with the recordings; private `workspace` with the notes, specs and tasks.

## Every deploy

Push to `main`. The workflow `.github/workflows/deploy.yml`:

1. installs the site's packages (`npm ci`)
2. type-checks (`npm run check`)
3. builds the pages and the search index (`npm run build`)
4. checks every internal link and image (`npm run check:links`)
5. publishes `site/build/` to GitHub Pages

If any step fails, nothing is published and the live site stays as it was. Watch it under the repository's **Actions** tab. A run can also be started by hand there (**Run workflow**).

A separate workflow, `.github/workflows/pipeline-tests.yml`, runs the pipeline's tests when `pipeline/` changes. Tests that need the source files skip themselves, because the sources are not in the repository.

## Going back

- Revert the bad commit and push: the previous version is rebuilt and published.
- Or, under Actions, open the last good "Deploy site" run and choose **Re-run all jobs**.

## Search engines

The site is open to search engines since 2026-12-31. Every page has a title, a description, its canonical address and link-preview tags (`site/src/lib/components/Seo.svelte`); `/sitemap.xml` lists all pages worth finding and `robots.txt` points to it. The search page and the 404 page are `noindex`.

- To close the site again, add `<meta name="robots" content="noindex, nofollow" />` to `site/src/app.html` and deploy. Leave `robots.txt` open, so that crawlers can read the tag.
- The article pages hold a hidden copy of their text for our own search. The build removes it once the index is made (`site/scripts/drop-search-copy.mjs`), because search engines may take hidden text for spam.
- The site is registered in Google Search Console through the `google-site-verification` line on the home page (`site/src/routes/+page.svelte`). A new owner adds a line of their own.
- With a new address, change `SITE_URL` in `site/src/lib/format.ts` and the sitemap line in `site/static/robots.txt`.

## Custom domain (later)

When there is a domain (e.g. `sizinti-arsivi.org`):

1. In Settings → Pages → Custom domain, enter the domain and save.
2. At the domain's DNS provider, point it to GitHub Pages:
   - an apex domain gets `A` records for GitHub Pages' IP addresses
   - a `www` or other subdomain gets a `CNAME` to `<organization>.github.io`
   - see GitHub's "Managing a custom domain for your GitHub Pages site" for the current addresses
3. Tick **Enforce HTTPS** once the certificate is ready.

GitHub then redirects `<organization>.github.io` to the new domain, keeping the path. Links shared before the move keep working.

## Limits

- GitHub Pages: published site up to 1 GB; about 100 GB of traffic per month (soft limit). With issues 1–300 the build is 519 MB (images 330 MB, pages ~95 MB, search index 58 MB); all 449 issues are estimated at 0.6–0.7 GB.
- Each recordings repository (`ses-1`, `ses-2`…) is a site of its own with the same limits.
- If the site outgrows 1 GB, move the images to a second repository or site. Image URLs are built in one place (`imageUrl` in `site/src/lib/format.ts`).
