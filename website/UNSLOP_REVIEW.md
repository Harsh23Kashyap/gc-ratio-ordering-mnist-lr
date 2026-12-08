# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screenshots looked at as images (3 of 13 taken): desktop-home.png from the first QA run, then phone-text-250.png and tablet-text-200.png from the final run.

## Found and fixed

- Chart labels "seed 1" and "seed 2" overlapped at the 0.1 rule when the two lines ended close together (desktop-home, first run). The labels are now pushed apart when they are within 16 px.
- Under 250% text on a phone the panel and page padding (rem based) left a text column too narrow to read, and the screen-reader table for the chart widened the page to 567 px against a 390 px viewport. The padding now uses clamp with vw, and the table sits inside a clipped wrapper. QA overflow and narrow-column checks pass.
- The loading status stayed in the layout as a visually hidden paragraph that the narrow-column check flagged; it is now hidden once data loads.

## Checked, no sign found

- Surfaces and color: one flat paper surface and one panel step, no gradients, glows or blobs; the belladonna accent marks the selected seed, the pressed seed button and the win count.
- Type: headings at weight 500 in sentence case; the one small label above the title is sentence case at normal tracking; figures in one mono face with tabular figures.
- Icons: none, no emoji.
- Copy: no greeting, no exclamation marks, no hype words; buttons have no trailing periods.
- Components and charts: one chart, neutral grey seed lines with one accent line, a dashed reference line; no pills or badges.
- Motion: only the user-started step-through; no load animation, no hover scaling beyond a 0.98 press.

## Not reviewed

The phone-text-250 screenshot is about 24,700 px tall and rendered too small to read by eye; for that view I relied on the QA overflow and narrow-column checks, which pass.
