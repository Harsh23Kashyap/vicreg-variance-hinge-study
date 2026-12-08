# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened: 3 of 13 (qa/screenshots/desktop-home.png, tablet-text-200.png, phone-text-250.png), taken by the second QA run.

## Signs found and fixed

- Spacing and layout: on desktop the evidence sheet sat in a third column about 16rem wide, so label and value pairs wrapped to one or two words per line ("Match ed exactly", hash paths broken mid-name). Fix: the bench is now two columns (seed list, chart) with the evidence sheet spanning the full width under them.
- Type: automatic hyphenation from the starter split words such as "co-variance" and "per-im-age". Fix: hyphens set to manual for paragraphs, list items and values.
- Charts: dot-chart labels rendered at about 7 px on the phone. Fix: narrower viewBox (480 instead of 560) and 14 px labels, so labels scale up by about a fifth.

## Signs checked and absent

- Surfaces and color: no gradients, glows, blobs or glass; one neutral paper ground, hairlines at 10 percent, brass accent only on the primary number, the saved-reading rule, the selected seed and its dot.
- Type: headings at weight 400, no uppercase tracked labels, figures in one mono format with tabular numerals, no italic emphasis.
- Icons: none used.
- Copy: no greeting, no exclamation marks, every change has its reference (variance hinge minus std hinge, in points of 4,000 test images), no hype words.
- Components: no badges or pills; one chart with one highlight color, neutral dots for the other seeds.
- Hero: headline is the study question in the research's own nouns; one primary action (open the seed bench); no stacked buttons.
- Motion: only the user-started step-through, finite, pausable, stopped on hidden tabs and replaced by a note under reduced motion.

## Not reviewed

The dark-mode screenshot and the step screenshots were not opened (3-screenshot limit). The dark palette passed the declared contrast check and axe in QA.
