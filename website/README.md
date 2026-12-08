# website

The application for this study: seed list, evidence sheet, seed comparison, step-through of one run and JSON export, around one slope chart.

- `npm ci`, then `npm run build` (runs `build/project_data.py`, which projects `results/runs/primary-1` into the site data after checking both validations passed, then `vite build` into `dist/`).
- `npm run check`: `build/check_projection.py` compares every projected field and the data hash back to the results.
- `npm run preview`: serves `dist/` on 127.0.0.1.
- `python3 tools/check_export.py <exported json>`: checks an export from the page against the results.
- `SITE_BASE` sets the base path (default `./`).

Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
