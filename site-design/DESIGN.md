---
name: 央行利率與金控股價
description: Results page of an event study on how Taiwan's bank-type and life-insurance-type financial holding stocks moved around 42 central-bank rate decisions, 2002–2024.
colors:
  statistical-paper: "#ffffff"
  release-ink: "#16191d"
  ink-secondary: "#4f5762"
  ink-tertiary: "#69717d"
  hairline-rule: "#d5dae0"
  gridline: "#e9ecf0"
  axis-gray: "#b4bcc6"
  header-band: "#edf1f5"
  group-band: "#f5f7f9"
  bank-blue: "#257de0"
  life-orange: "#f47230"
  focus-blue: "#1a56b8"
  target-mark: "#fff0b3"
  statistical-paper-dark: "#121519"
  release-ink-dark: "#e6e9ed"
  ink-secondary-dark: "#adb5bf"
  ink-tertiary-dark: "#8d96a2"
  hairline-rule-dark: "#2c333c"
  gridline-dark: "#20262e"
  axis-gray-dark: "#4b545f"
  header-band-dark: "#1a2027"
  group-band-dark: "#161a20"
  bank-blue-dark: "#338ced"
  life-orange-dark: "#e76624"
  focus-blue-dark: "#8ab4ff"
  target-mark-dark: "#4a3f12"
typography:
  display:
    fontFamily: "'Headline Serif', system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "1.875rem"
    fontWeight: 700
    lineHeight: 1.4
    letterSpacing: "0.01em"
  headline:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "1.5rem"
    fontWeight: 700
    lineHeight: 1.45
    letterSpacing: "0.01em"
  title:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "1.125rem"
    fontWeight: 700
    lineHeight: 1.5
  dek:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.6
  exhibit-title:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "1rem"
    fontWeight: 700
    lineHeight: 1.5
  body:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.75
  table:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "'tnum'"
  label:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.6
  micro:
    fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, 'PingFang TC', 'Noto Sans TC', 'Microsoft JhengHei', 'Heiti TC', sans-serif"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.45
  code:
    fontFamily: "ui-monospace, 'SF Mono', Consolas, monospace"
    fontSize: "0.875em"
rounded:
  hairline: "1px"
  focus: "2px"
  chip: "3px"
  frame: "6px"
  dot: "50%"
spacing:
  row-inset: "0.5rem"
  cell-y: "0.45rem"
  cell-x: "0.6rem"
  strip-gap: "0.75rem"
  gutter: "1.25rem"
  gutter-narrow: "1rem"
  exhibit-gap: "2.25rem"
  section-gap: "4rem"
  section-gap-narrow: "3rem"
  measure: "46rem"
components:
  query-cell:
    typography: "{typography.label}"
    padding: "0.55rem 0.75rem 0.6rem 0"
  exhibit-unit:
    textColor: "{colors.ink-tertiary}"
    typography: "{typography.label}"
  source-line:
    textColor: "{colors.ink-tertiary}"
    typography: "{typography.label}"
  table-header:
    backgroundColor: "{colors.header-band}"
    textColor: "{colors.ink-secondary}"
    typography: "{typography.label}"
    padding: "0.45rem 0.6rem"
  table-group-row:
    backgroundColor: "{colors.group-band}"
    textColor: "{colors.release-ink}"
  table-cell:
    typography: "{typography.table}"
    padding: "0.45rem 0.6rem"
  table-cell-target:
    backgroundColor: "{colors.target-mark}"
  filter-segment:
    textColor: "{colors.ink-secondary}"
    rounded: "{rounded.frame}"
    padding: "0.5rem 1rem"
  filter-segment-hover:
    backgroundColor: "{colors.group-band}"
    textColor: "{colors.release-ink}"
  filter-segment-selected:
    backgroundColor: "{colors.release-ink}"
    textColor: "{colors.statistical-paper}"
  register-head:
    backgroundColor: "{colors.header-band}"
    textColor: "{colors.ink-tertiary}"
    padding: "0.45rem 0.5rem"
  register-row:
    backgroundColor: "{colors.statistical-paper}"
    padding: "0.5rem"
  register-row-hover:
    backgroundColor: "{colors.group-band}"
  register-row-open:
    backgroundColor: "{colors.header-band}"
  strip-dot:
    rounded: "{rounded.dot}"
    size: "9px"
  tooltip:
    backgroundColor: "{colors.statistical-paper}"
    typography: "{typography.label}"
    rounded: "{rounded.frame}"
    padding: "0.45rem 0.65rem 0.5rem"
---

# Design System: 央行利率與金控股價

## Overview

**Creative North Star: "The One-Question Statistics Release"**

The page reads like an official market-statistics release, the kind the Taiwan Stock Exchange and MOPS publish, written for a single question. White statistical paper, ink type, hairline rules and pale blue-gray bands carry the structure. Every figure and table is numbered, states its unit at the right of its caption, and cites its source underneath. The study's parameters sit in a ruled query strip under the headline, the way a statistical table states its scope.

Density is that of a reference table, not a dashboard: one 46rem column, quiet type steps, and numbers that line up. The one loud thing is the answer. The headline is the only line set at display size, and the only line in the serif. Colour is spent on data and nowhere else: bank blue, life orange, and the market in ink. Interaction stays inside the release's logic. Opening an event shows every stock at once as a faint line, and pointing at one strikes it forward. A number in a summary links to the table cell it came from.

The build refuses the KPI-card dashboard and the scroll-story article. There are no cards, hero metrics or animated reveals; a reader who wants to check a number finds it in a table.

**Key Characteristics:**
- Numbered exhibits (圖 N, 表 N) with 「單位：%」 at the right and a 「資料來源」 line underneath.
- Booktabs tables: a 2px ink top and bottom, a 1px ink rule under a banded header, and lighter bands on group rows.
- Saturated colour only in data marks; text always in the ink ramp.
- Both p-values beside every mean; disagreement between the tests is said in words.
- One display line, in a Ming (serif) face; everything else in the platform's CJK sans.
- State is drawn as a mark plus words, and persists in the URL hash.

## Colors

A cool, near-achromatic paper-and-ink palette, with two saturated data hues and nothing else.

### Primary
- **Bank Blue** (bank-blue; dark: bank-blue-dark): the bank-type group's lines, end dots, legend keys, strip dots and stock keys. It never colours text.
- **Life Orange** (life-orange; dark: life-orange-dark): the life-insurance-type group's marks, in the same places. On white its contrast is low, so every orange mark also carries a direct label and a table view.

### Neutral
- **Statistical Paper** (statistical-paper; dark: statistical-paper-dark): the page ground, and the 2px ring that separates overlapping dots.
- **Release Ink** (release-ink; dark: release-ink-dark): body text, headings, the masthead's double rule, table top and bottom rules, the market line, and the selected filter segment.
- **Ink Secondary** (ink-secondary): the dek, table header labels, legends, notes, the footer, chart end values, and tooltip names.
- **Ink Tertiary** (ink-tertiary): units, source lines, query-strip labels, p-value lines, axis ticks, and register header labels.
- **Hairline Rule** (hairline-rule): source-line rules, query-strip dividers, the filter frame, and the tooltip border.
- **Gridline** (gridline): chart gridlines, rules between table rows and register rows, and the strip track.
- **Axis Gray** (axis-gray): chart baselines, the strip's zero line, end-label leaders, and link underlines at rest.
- **Header Band** (header-band): every table's header row, the register header, the open register row, the struck stock row, and code chips.
- **Group Band** (group-band): group rows inside tables (升息／降息, 銀行型／壽險型), and hover on rows and filter segments.

### Tertiary
- **Focus Blue** (focus-blue): the 2px focus outline, and nothing else.
- **Target Mark** (target-mark): the cell a summary number links to, and text selection.

### Named Rules
**The Ink-Only Text Rule.** Text never wears a series colour. Values, labels and legends stay in the ink ramp; a coloured key, line or dot beside them carries the identity.

**The Two-Hue Rule.** Bank blue and life orange are the only saturated hues, and they always mean the same group. The market is ink. Dark mode selects its own steps of the same two hues (#338ced, #e76624) rather than inverting.

## Typography

**Display Font:** Headline Serif: Noto Serif TC Bold, subset to the headline's characters (with the platform sans as fallback)
**Body Font:** the platform CJK sans: system-ui, PingFang TC, Noto Sans TC, Microsoft JhengHei
**Label/Mono Font:** ui-monospace, only for file and command names

**Character:** A Ming headline over a plain sans reads like the bold title line of a printed bulletin above its tables. The sans stays quiet so the numbers carry the page.

### Hierarchy
- **Display** (700, 1.875rem; 1.75rem at 560px and below, 1.4): the one-sentence answer. Used once per page.
- **Headline** (700, 1.5rem; 1.375rem at 560px and below, 1.45): section heads.
- **Title** (700, 1.125rem, 1.5): sub-sections of the methods text.
- **Dek** (400, 1.125rem, 1.6, ink secondary): the question line under the headline.
- **Exhibit title** (700, 1rem, 1.5): figure and table captions, preceded by their number.
- **Body** (400, 1rem, 1.75): prose and summaries, in a column of at most 46rem.
- **Table** (400, 0.875rem; 0.8125rem at 560px and below, 1.45, tabular figures): every stacked number.
- **Label** (400, 0.8125rem, 1.5–1.6): units, source lines, query-strip labels, tooltip text.
- **Micro** (400, 0.75rem): p-value lines under means, and header sub-labels.

### Named Rules
**The One Display Line Rule.** Only the headline is set at display size and in the serif. Every other level keeps the column's quiet sans steps.

**The Tabular Figures Rule.** Numbers that stack are set in tabular figures. They carry an explicit sign, the true minus (−) and two decimals. Rate levels and rate changes print at the central bank's own precision (1.875%, 0.125).

**The Phrase Break Rule.** Short display lines (the dek, headings, captions, query values, table headers) break only between phrases. The long headline does so only on a wide measure, and phones get ordinary CJK breaking. The dek holds its year range (2002–2024) on one line.

## Layout

One centred reading column (46rem) with 1.25rem gutters, or 1rem at 560px and below. Sections open with 4rem above the heading (3rem on phones), and exhibits sit 2.25rem apart. The first viewport stacks four things:
1. the masthead's double ink rule (4px, a 3px gap, 1px);
2. the headline;
3. the dek;
4. the query strip, then a one-line contents row.

At desktop widths 圖 1's caption begins above the fold.

The query strip is a ruled grid, three columns with 1px dividers, two columns on phones. The event register is a fixed grid defined in rem, so its smaller header and its rows share column edges: date, change, new rate, two 5-day values, a dot strip on a common ±10% scale, and a chevron. On phones the rate and strip columns drop. Tables fit a 358px column on phones (0.8125rem type, 0.3rem cell padding). Wider content scrolls inside its own wrapper, never the page.

**The Exhibit Rule.** Every figure and table opens with a 2px ink rule and a number plus title, puts the unit at the right, and closes with a source line on a hairline.

## Elevation & Depth

Flat. Depth comes from rules and tonal bands, never from shadow. The header band and group band step the tables, and the open register row takes the header band. The single shadow belongs to the crosshair tooltip, the only element that floats over content.

### Shadow Vocabulary
- **Tooltip lift** (`box-shadow: 0 6px 18px rgba(22, 25, 29, 0.12)`; dark: `0 6px 18px rgba(0, 0, 0, 0.5)`): the floating crosshair readout only.

### Named Rules
**The Flat Paper Rule.** Surfaces never cast shadows. If something needs separating, give it a rule or a band.

## Shapes

Square by default. Rules and bands run edge to edge, and tables, strips and exhibits have no corners to round. Rounding is reserved for things the reader handles:
- a 6px frame on the tooltip, the segmented filter and the error box;
- 3px on code chips and stock rows;
- 2px on the focus outline.

Data dots are circles: 9px dots on the register strip, and chart end dots of radius 4. Both carry a 2px paper ring. The register's chevron is drawn from two 1.5px borders, not a glyph.

## Components

### Query Strip
The study's scope, stated like a table's parameters.
- **Structure:** label over value (事件, 次數, 期間, 比較, 基準, 資料截至), three columns between a 2px ink top rule and a 1px ink bottom rule, with 1px hairline dividers. Two columns on phones.
- **Type:** labels in ink tertiary at label size; values at 0.9375rem with tabular figures.

### Exhibit Caption and Source Line
- **Caption:** a 2px ink rule, then 「圖 N」 or 「表 N」 and the title in bold at body size, with 「單位：%」 in ink tertiary flush right.
- **Source:** a hairline, then 「資料來源：…」 or 「資料來源同圖 1。」 in ink tertiary at label size. Table notes follow the source on the same line.

### Statistical Table
- **Rules:** a 2px ink top and bottom, a 1px ink rule under the header, and gridline rules between rows.
- **Header:** the header band behind a semibold label in ink secondary, with a lighter sub-label underneath.
- **Cells:** each mean, with its t-test p-value below it at micro size. Values with p below 0.05 turn bold. A cell reached from a summary link shows the target mark with a 2px inset ink ring, which fades out over 2.6s after a 0.9s pause. The fade is off under reduced motion.
- **Group rows:** the group band, bold, spanning the table.

### Segmented Filter
- **Shape:** a 1px hairline frame with 6px corners. Segments are divided by hairlines and padded 0.5rem by 1rem.
- **States:** at rest, ink secondary. Hover takes the group band and ink. Selected takes the release ink as background with paper text. Focus draws a 2px focus-blue outline inset.

### Event Register
Each row is a disclosure; the open row is the event's own exhibit.
- **Row:** date, change, rate, two signed 5-day values, a dot strip (bank and life dots on a shared ±10% track with a zero line), and a drawn chevron. Hover takes the group band; the open row takes the header band.
- **Detail:**
  - Facts as a label/value list. A drawn mark shows the announcement time: filled when the time is known, hollow when it is assumed, with 「宣布時間為推定」 written beside it.
  - A chart of every stock as a faint line, with the market in ink.
  - Stock rows by group. A stock with no data is listed as a hollow row with its reason (「當時還沒上市」).
  - This event's windows table.
- **Link:** the URL hash names the open event, so a link reopens it.

### Line Chart (signature: ghost and strike)
- **Lines:** 2px, round joins. Group averages are solid; in an event, each stock is a 1.5px ghost at 42% opacity in its group's hue.
- **Strike:** pointing at a stock, on its line or its row, dims the others to 16%. The pointed line comes forward at 2.5px with its end label. State snaps; nothing tweens.
- **Labels:** end dots of radius 4 with a 2px paper ring. Direct end labels give the name in ink and the value in ink secondary, kept apart with axis-gray leaders.
- **Grid and crosshair:** gridlines and a labelled day-0 line. A crosshair with a floating tooltip works by pointer, touch and arrow keys. Every chart has a table view beside it.

### Text Link
Inline links, including every number in a summary, are underlined 1px in axis gray, offset 0.22em. On hover the underline turns to the text colour.

## Do's and Don'ts

### Do:
- **Do** number every exhibit, put 「單位：%」 at the right of its caption and a source line under it.
- **Do** keep saturated colour in data marks only: bank blue (#257de0), life orange (#f47230), the market in release ink.
- **Do** print both p-values beside every mean, and say in words when the t-test and the placebo test disagree.
- **Do** give every table a banded header (#edf1f5) under a 2px ink rule, and lighter bands (#f5f7f9) on group rows.
- **Do** mark state with a drawn mark plus words (a hollow ring for an assumed time, a hollow key for a missing stock), never with colour alone.
- **Do** rebuild the headline subset with tools/headline_font.py whenever the headline's text changes; the test suite fails until it is rebuilt.

### Don't:
- **Don't** add cards, KPI tiles or hero metrics. The release states its numbers in tables.
- **Don't** colour text with a series hue, or recolour a series when a filter changes what is shown.
- **Don't** tween state. Strikes, filters and rows snap; the only motion is the fading mark on a linked table cell.
- **Don't** drop a missing stock or event silently. List it as a hollow row with its reason.
- **Don't** use the serif for anything but the headline, or set any other line at display size.
