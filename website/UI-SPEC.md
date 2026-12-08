# UI spec: ratio slope sheet

## Audience and job

A reader who knows data poisoning (the paper's authors, a reviewer, a student in the lab) opens the page to answer one question: does a larger poison budget give a larger accuracy drop when Gradient Canceling (GC) attacks MNIST logistic regression? The page shows what the paper reported, what our reimplementation measured under a different setup, and lets the reader open any one of the 8 seeds, compare it with another and export that seed's sheet.

## Visual direction from the research object

GC picks poison points so that the gradient of the mixed training loss vanishes at a chosen target model. The object on the page is a pair of budgets (0.03 and 0.1) and the accuracy drop at each. A slope between two budgets is the natural mark: the paper's line rises steeply, most of our seed lines fall. The page reads like a pharmacist's dosing sheet: two dose columns, one line per trial, a dashed reference line for the published dose response. The accent is belladonna, the dark violet of nightshade berries, a quiet nod to poison without any hazard imagery.

## Type pairing

- Headings and labels: Futura (system), falling back to Avenir Next, Century Gothic, sans-serif. Weight 500, sentence case.
- Text: Palatino (system), falling back to Book Antiqua, Georgia, serif. 17px base, line height 1.6.
- Figures and seed ids: SF Mono, Menlo, monospace, tabular figures.

## Palette with contrast

Light: paper #f3f2ee, ink #24221f (14.16:1), muted #5d5a54 (6.13:1), belladonna accent #580058 (12.05:1), seed lines #8a8680 (3.23:1, ui), hairline #cfccc4 (grid only, decorative). Dark: paper #1b1a19, ink #ecebe7 (14.57:1), muted #b3afa7 (7.95:1), accent #e2a6e2 (8.93:1), seed lines #7f7b74 (4.13:1, ui). Every pair is declared in palette.json and checked by QA.

## Spacing

4px base, steps 8, 16, 24, 32, 48. Section breaks 48. Controls at least 44px tall.

## Layout archetype

Dosing-sheet split. First screen: the question and the paper's Table 2 result on the left; on the right, our reimplementation under a heading that names its setup, with the win count and its denominator and the paired control. Below: the paper half beside our half, each under a setting-named heading. Then one seed bench (seed list, evidence sheet, compare picker, step-through, export) around the one measured chart. Then closed disclosures for methods, limits, evidence and sources.

## Signature visualisation

The slope sheet: two vertical dose rules at epsilon_d 0.03 and 0.1, one line per seed from its drop at 0.03 to its drop at 0.1, the selected seed inked in belladonna and the rest in muted grey, and the paper's Table 2 line dashed from 22.97 to 63.83. Plain SVG, labelled axes in points of test accuracy, with a text table equivalent.

## Control states

Seed buttons: rest (hairline border), hover (paper step darker), focus (2px accent outline offset 2px), pressed (aria-pressed, accent fill with paper text). Compare select: native select. Step-through: Play, Pause, Reset; Play is hidden under reduced motion and the full sheet shows at once. Export: one button, writes a JSON seed sheet.

## Motion

Only the step-through moves: user-started, 8 steps at 900 ms, stops at the last seed, pauses when the tab is hidden, skipped under reduced motion. No load animation.

## Copy tone

Plain and specific, numbers with denominators, the paper's result first. Our different result is framed as a difference in setup (weaker target, Adam in place of the released step rule, a short SGD retrain), never as a refutation.

## References used

1. Edward Tufte's slopegraphs (The Visual Display of Quantitative Information): one line per unit between two conditions; informed the single measured chart.
2. Printed drug dosing tables: two dose columns with a reference curve; informed the sheet layout and the dashed paper line.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no gradients, no uppercase eyebrows, one accent used on one thing per screen; informed the review pass.
4. The /ui skill type and spacing scale: 1.25 ratio and 8px steps; informed sizes and gaps.
