# website

Static site for this study, built with Vite and TypeScript.

- `npm ci`, then `npm run build` (projects data.json from the result files, writes dist/).
- `npm run check`: projection check against the result files.
- `npm run preview`: local preview on 127.0.0.1.
- SITE_BASE: the path the host serves the site under (default `./`).
- tools/check_export.py: accepts an exported seed reading only if it ties back to data.json and the validated runs.

Design notes: UI-SPEC.md. Review notes: UNSLOP_REVIEW.md.
