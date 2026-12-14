---
version: 1
slug: "site-index-html"
primary_target: "site/index.html"
related_targets: []
---

# Surface: site/index.html（結果頁）

Mode: Read. Code-led (Read surfaces build in code). One static page, zh-Hant, data from `data.js`.

Audience and job: a finance interviewer opens the link from a résumé, often on a phone, and must find the answer, see the evidence behind it, and judge how sure it is within a few minutes. The student also uses the methods section to prepare for interviews.

Constraints: no external resources, no fetch, works from file://; light and dark follow the system; readable at 390px; numbers as signed percentages with 2 decimals and the minus sign 「−」; the headline is set in the Headline Serif subset built by tools/headline_font.py.

Memorable moment: opening any one of the 42 decisions and watching its ten stocks as faint lines against the market, then pointing at one stock and having it strike forward.

Unresolved: whether the user's name appears (spec §11). The headline was confirmed by the user in Task 7.

## Direction contract

THESIS: The page is an official market-statistics release for one question. Every figure and table is numbered, carries its unit and its source line, and the study's parameters sit in a query strip. It refuses the KPI-card dashboard and the scroll-story article.

OWN-WORLD: White statistical paper (dark: blue-black slate). Ink type, hairline rules, pale blue-gray header bands on every table. Saturated colour lives only in data marks: bank blue, life orange, market in ink. 「單位：%」 sits at the right of each caption and 「資料來源：…」 under each exhibit. Tabular numerals wherever numbers stack.

STORY: The reader gets the answer, then sees hikes and cuts day by day with both test verdicts in words. They check every number in 表 1, open any event to see each stock against the market, and leave knowing how sure the result is and why.

FIRST VIEWPORT: The masthead is a thin ink rule, then the title in a 46rem column, the headline slot under it, and the query strip as one ruled parameter row (事件 · 期間 · 次數 · 組別 · 基準 · 資料截至). A one-line contents row follows, and 圖 1's caption and unit line begin above the fold on desktop. At 390px the strip wraps to stacked label/value pairs.

FORM: grounded candidate 6 of 7 (Taiwan exchange / MOPS official data-table publishing tradition); seed:96c3ec9a7b497f66.
- Raise (from operate-b-struck-cathode-gauze): ghost and strike. In an event's chart every stock is present at once as a faint line in its group's hue. Pointing at a stock, on its line or its row, strikes it forward at full weight. State snaps and never tweens.
- Raise (from operate-a-cutting-bench-select-rail): state is a mark, not a hue. An assumed announcement time carries a written mark (宣布時間為推定). The opened event is flagged in the URL hash, so a link reopens it.
- Raise (from paper-folds-pleats-deployable-miura-orbit-sheet): linked levels. Every number in a chart summary links to the 表 1 cell it comes from, and the target cell marks itself.
- Raise (from clouds-storms-auroras-iridescent-cloud-edge): uncertainty sits beside every mean. Both p-values print together, and where the two tests disagree the page says why. Colour stays in marks and hairlines, and the text stays achromatic.
- Raise (from digital-design-canon-console-dashboard-atmosphere): empty slots are hollows. A stock missing from an event is listed as a hollow row with its reason, never silently dropped.
- Raise (from design-canon-raygun-layout-desk): urgency alone breaks the grid. Only the headline is set at display scale; everything else keeps the column's quiet steps.
Signature interaction: ghost and strike in the event chart. Motion grammar: snaps for state. The one authored motion is the fading mark on a cell reached through a summary link, off under prefers-reduced-motion.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
