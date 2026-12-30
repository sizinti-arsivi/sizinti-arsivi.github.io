# site

The SvelteKit app that builds the Sızıntı archive website from `../content`. Every page is prerendered; the output in `build/` runs on any static host.

```
npm install
npm run dev      # local preview at http://localhost:5173
npm run build    # static site in build/
npm run check    # type check
```

Stack and conventions: `specs/TECH-SPEC.md` in the private repository `sizinti-arsivi/workspace` (folder `sizinti/`).
