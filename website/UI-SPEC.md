# UI spec: VICReg hinge study site

## Audience and job

A reader who knows self-supervised learning in outline (a professor, a student, a reviewer). In under a minute they should learn the question, what the VICReg paper showed, what we measured at small scale and how sure we are. Then they can open one seed, read its evidence, compare it with another seed and export a reading that a bundled checker accepts.

## Direction

- Product: a small, sealed test of one design choice in VICReg, the std hinge on each embedding dimension.
- Character: exact, measured, a little warm.
- World: a workshop calibration sheet. VICReg's variance term is a gauge: it checks that the spread of every embedding dimension stays at or above a target of 1. The page reads like a gauge sheet with a brass index mark: paper ground, ruled hairlines, one brass accent for the reading that matters.

## Type pairing

Bodoni 72 headings at 400 / Seravek text and controls / Menlo figures and seed labels, all system stacks with fallbacks (Didot, Georgia, serif; Gill Sans, system-ui, sans-serif; ui-monospace). Figures use tabular numerals. Sizes on one scale: 15, 17, 21, 28, 40 px. Weights 400 and 500 only.

## Palette and contrast

Light: ground #f6f3ec, raised #fffdf8, text #1d1b16, muted #57524a, brass accent #995500, control border #847b6b, tie band #e9e1cf. Dark: ground #16140f, raised #1f1c16, text #ece7dc, muted #b3ac9c, brass #e0a050, control border #8f8676, tie band #2c2820. Every text and line pair is declared in palette.json and checked with prt contrast. The accent is used for the selected seed and the primary number only.

## Spacing

4 px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Sections are 64 apart, groups inside a section 16 to 24. Cards share one 20 px padding. Content column 72ch for reading, 1120 px for the bench.

## Layout archetype

Gauge-sheet split. First screen: question, the paper's Table 7 result and our tie with its control on the left; one saved seed's paired reading (seed 0, std hinge against variance hinge) on the right. Then the paper half beside our half under headings that name their own setting. Then the seed bench: seed list, evidence sheet, compare picker, step-through and export around the one measured chart. Then closed disclosures for method, reproduction, limits, evidence and sources.

## Signature visualisation

A paired-difference dot chart: the five per-seed differences (variance hinge minus std hinge, in points) as dots on one horizontal scale, the mean with its 95 percent interval as a bar, and the sealed tie margin from -2.0 to +2.0 drawn as a shaded band like the tolerance band on a gauge. The selected seed's dot carries the brass accent. This is the only measured chart.

## Control states

Buttons and seed choices are at least 44 px tall, 1 px border in the control border color, radius 6. Hover: raised surface. Focus: 2 px outline in text color with 2 px offset. Selected seed: brass left rule and aria-pressed true. Disabled: muted text, no hover.

## Motion

One step-through ("Step through seeds") walks the five seeds at 1.2 s each and stops at the end. It is user started, pausable, stops when the tab is hidden and is replaced by a static note under reduced motion. No other animation.

## Copy tone

Plain statements, numbers with denominators, setting named in every heading. The tie is stated as a tie and framed as a difference in setup: small CNN, 5,000 images, 5 epochs, no dimension near collapse. No exclamation marks, no hype.

## References used

1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided quiet chrome, no uppercase tracked labels, one accent used once or twice per screen.
2. Machinist gauge and calibration sheets: decided the tolerance band in the chart and the ruled hairline sheet layout.
3. The VICReg paper's own Table 7 layout (rows of loss settings): decided that the paper half lists the settings as rows rather than cards.
4. Edward Tufte's dot plots for paired comparisons: decided dots plus an interval bar instead of bars from zero.
