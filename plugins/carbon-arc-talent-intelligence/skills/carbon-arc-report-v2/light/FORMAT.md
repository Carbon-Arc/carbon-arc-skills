# Light report format

A one-page, scrolling report on a **light ground**: Gray 200 canvas, White 100 cards,
Orange 500 for the subject only. Use it when the reader will print, paste into a deck or
read in a bright document context, or when the client asks for a light page. Every rule in
`SKILL.md` and `carbon-arc-report.md` still applies (provenance, chart law, numbers law,
pre-deploy checklist, `verify_build.py`). This file only records what changes on a light ground.

Worked example: `light/light.example.html` (a large metro area's consumer health, four signals, 14 sections; places, chains and ZIPs relabeled by role).
Copy it, replace content and renderers, keep the markup vocabulary.

## Files

| File | Role |
|---|---|
| `light/light.example.html` | Worked example. Inline styles only; a `<style>` block holds just the body reset, link colors and reduced motion. |
| `light/render.example.js` | Renderers for the example. `TOK` (the light tokens), `el()` (attribute-styled SVG with label halos), `styleTable()`, `paintToggle()`, `cardW()` and `fitWide()` are the reusable parts; the per-chart blocks are rewritten per run. |
| `light/data.example.js` | `window.DATA` for the example. One key per chart, pre-aggregated. |
| `assets/CarbonArc_Wordmark_Gray800_RGB.svg` | Wordmark for light grounds. Add it beside the White 100 one. |
| `assets/fonts.css` + `assets/fonts/` | Unchanged. Hanken Grotesk and DM Mono. No Doto in this format, and never the licensed Marund or Thermochrome binaries. |

Work from a folder (`<report>.html`, `data.js`, `render.js`, `assets/`), then ship **one file**, as
every format does (`ca-core` §8): `package_page.py` inlines the two scripts, the two font faces and the
Gray 800 wordmark; never by hand. Keep `<meta name="ca-format" content="light">` in the head: `verify_build.py` reads it to
expect two faces instead of three, to accept the light palette, and to find chart cards (White 100,
mounts named `c_…` or `ch-…`) with their source line underneath.

## Surfaces and color

Two grounds only.

| Role | Value |
|---|---|
| Page canvas | `#EDEDED` Gray 200 |
| Cards, KPI tiles, tables, Finding callouts | `#FFFFFF` White 100, 24px radius |
| Section rule, brand-bar rule, caveat outline | `0.5px solid rgba(0,0,0,0.3)` |
| Rule inside a card (above the source line) | `0.5px solid rgba(13,13,13,0.2)` |
| Gridlines, table row rules | `#E0E0E0` |
| Primary text | `#151515` |
| Secondary text, axis ticks, captions, mono labels | `#545454` |
| Links | `#994416` Orange 700, hover `#662D0F` (Orange 500 and 600 fail contrast as text on light) |

**Data colors (`TOK` in `render.example.js`):**

| Meaning | Marks | Text on white |
|---|---|---|
| Subject (the client, the metro, the brand) | `#FF7125` Orange 500, 2.6–3px lines | `#FF7125` at 600 weight for chart labels only |
| Low end of a subject ramp (maps, heat) | `#FFE3D3` Orange 100 → `#FF7125` | `#151515` on every tile |
| Benchmark (US, category) | `#323232` Gray 700, dashed `5 3` on lines | `#151515` |
| Peer group context | `#B3B3B3` Gray 400, 1–1.2px | `#151515` labels |
| Gain | `#248600` Evergreen 500 | `#1D6B00` Evergreen 600 |
| Loss / caution | `#A58900` Gold 500 | `#846E00` Gold 600 |

- Emerald and Yellow 500, the dark format's gain and loss colors, are unreadable on white (Yellow is
  1.4:1). On light, gain and loss step to the darker members of the same families: Evergreen and Gold.
  The rule is unchanged: **no red, and never orange for a sentiment value.**
- Named comparisons (up to three individually named rivals rather than a peer group) take
  Periwinkle 500 `#5585FF`, Evergreen 500, Gold 500, in that order.
- A diverging scale (the map's change view) runs Gold 500 → White → Evergreen 500.
- No shadows, no gradients as grounds, no left-border callouts.

## Type

Hanken Grotesk and DM Mono from `assets/fonts.css`. Weight, not size, for emphasis.

| Role | Spec |
|---|---|
| H1 (the report question) | 500, `clamp(40px, 6vw, 56px)`, line-height 1, `-.02em`, max 18ch |
| H2 (section question) | 500, `clamp(28px, 3.6vw, 40px)`, 1.04, `-.02em`, max 26ch |
| Card title | 500, 18px, `-.01em` |
| Ladder or small-multiple title | 500, 18px |
| Lede | 20px / 1.3, max 62ch |
| Body, section answer | 16px / 1.4, max 68ch |
| Callout body | 15px / 1.4 |
| Source line, scope line | 12–14px `#545454` |
| KPI figure | 48px / 500, tabular, unit in a 20px `#545454` `<small>` |
| Mono (eyebrows, section numbers, legends, table heads, chips, callout labels) | DM Mono 500, 10–12px, uppercase, `.1em` tracking, `#545454` |
| Chart text | Hanken Grotesk 500, 12.5px, rendered at that size (charts draw at card width, below); ticks `#545454`, labels `#151515` |

The headline may be a question when every section answers one (this example's pattern). The section
answer then opens with the answer word ("Not quite.", "Yes.", "Mostly."). Sentence case; the
style guide's no-end-punctuation rule does not cover question marks.

## Layout

- Column max 1180px, padding `40px clamp(16px, 4vw, 56px) 96px`, 64px between blocks.
- Order: **brand bar** (Gray 800 wordmark at 24px, mono "data as of" line, hairline below) →
  mono eyebrow (geography · topic) → H1 → lede → scope line → section chips → **KPI strip** →
  sections → **Sources & method** → provenance footer.
- Part headers (`2 · Foot traffic`) are a section with only a sec-head: they frame the sub-sections under them.
- A section: sec-head (`→` in Orange 500 + mono number, H2, two-to-four-sentence answer) →
  chart cards → callouts. 24px gaps.
- Two-up grids: `repeat(auto-fit, minmax(min(100%, 440px), 1fr))`. Small multiples:
  `minmax(min(100%, 260px), 1fr)`. Callout pairs: `minmax(min(100%, 380px), 1fr)`.

## Components

**Section chips.** 32px pills, White 100, mono 11px label `N · NAME`, linking to the part's anchor. Keep
the example's jump-link script (marked `ca-inpage-nav jumps`) in the page: in a viewer's embedded frame a
plain `#anchor` link opens a blank page, and `verify_build.py` fails a page with jump links and no handler.

**KPI tile.** White, 24px radius, 24px padding, min-height 168px, figure top, label bottom.
The label starts with its provenance glyph (`■`).

**Chart card.** White, 24px radius, 24px padding, 16px gaps. Title (metric + unit, a claim where
the finding allows) → mono legend with 14×3px swatches (round dots for dot charts, 8px squares
for bars) → mount (`<div id="c_…">`) → source line under a hairline, starting `■` + the Carbon Arc
dataset name exactly as Sources & method lists it. Every source line on a card starts with the dataset name, including a second
chart's note ("■ Vehicle Registration. Full calendar years…"); `chart_sources` fails one that does not.

**Finding callout.** White card, 24px radius, mono `FINDING` label behind an 8px Orange 500 dot.

**Read with care callout.** Transparent, 0.5px hairline outline, mono label behind an 8px Gray 500
dot. One Finding and one Read with care close each section that has data. A data limit always goes
in Read with care, beside the finding it qualifies.

**Table.** In a chart card, `overflow-x: auto` wrapper; mono 10px uppercase heads; 14px tabular
rows on `#E0E0E0` rules; numeric columns right-aligned, prose left; gain/loss text in Evergreen
600 / Gold 600.

**Toggle.** 32px pills in a `[data-toggle]` group; selected is Orange 500 with black label,
others Gray 200. `paintToggle()` paints them from the `on` class and sets `aria-pressed`.

**Sources & method.** A collapsed `<details>` with the sec-head as its summary and a mono
"Show sources & method →" hint. One `h3` and `→` list per signal: source and population, data
through, which periods hold, what was left out and why. The last line is the disclaimer, word
for word: "Generated by AI via Carbon Arc Skills. Not reviewed by Carbon Arc."

**Footer.** Hairline, mono provenance key (`■ Measured panel · ▲ Disclosure document · ◆ Public source`).

## Charts

The default kit in `charts.js` is themed for the dark ground. This format draws its charts in
`render.example.js` with `TOK`, following "Beyond the default kit" in `SKILL.md`. Forms in the
example: multi-series line with peer context and nudged end labels; stacked decomposition bar with
a total marker; ranked index bars against a dashed 100 line; diverging gap bars; tier ladders
(paired columns on one shared scale); small-multiple bars; dumbbell (two periods); a schematic
tile map with a measure toggle; ranked tables.

- Every SVG text gets a 3px White 100 halo (`paint-order: stroke`) from `el()`, so no gridline or
  reference line strikes through a label. Text inside a colored tile passes `stroke: 'none'`.
- **Draw each chart at its card's own width**: `const W=cardW(box, default)` takes the mount's width
  (420px floor), and `start()` redraws on resize. A fixed-width viewBox is scaled down to fit a two-up card
  (about 0.78), which shrinks 12.5px chart text to under 10px and made charts read as cramped on the
  first market-report run. Small multiples and ladders inside their own narrow grids keep a fixed width.
- Rows and marks at that size: bar rows 32–34px with 20px bars, dot rows 34–36px with 6.5px and 7px
  dots, line charts 300–340px tall with at least 32px under the plot for the year labels. End labels on
  line charts sit at least 15px apart.
- Subject drawn last, on top. Peer lines 1–1.2px; benchmark 1.6–1.8px dashed; subject 2.6–3px.
- Zero line `#545454`; index-100 line dashed.
- Hover names come from an SVG `<title>` on each series.
- `fitWide()` gives charts with a viewBox 600px or wider a 560px floor **only when their card is narrower
  than 440px** (a phone), so they scroll inside the card rather than shrinking the labels below
  legibility. It re-runs on resize. Run it at the end of every draw. A floor at every width clips the
  right edge of wide charts in two-up cards on a desktop, where each card is under 560px.
- If you would rather extend the shared kit, give `charts.js` a light token set alongside `T` and
  reuse the values in the data colors table above.

## The render script runs in its own scope

Wrap the whole render script in one function scope (`(()=>{ … })();`) and boot it with
`window.claude?.hot?.ready ? window.claude.hot.ready(start) : start();`, as `render.example.js` does. A
page viewer can run the script a second time in place when the page updates; top-level `const`s then
collide, the script stops on the error, and every chart mount stays empty with no visible message.
**Test it:** paste the script tag a second time at the end of the page and check that every mount still
draws and the console is clean.

## Differences from the dark Report and Brief

| | Dark (Report / Brief) | Light |
|---|---|---|
| Grounds | `#151515` / `#323232` | `#EDEDED` / `#FFFFFF` |
| Gain / loss | Emerald / Yellow 500 | Evergreen 500 / Gold 500 marks; 600 for text |
| Comparisons | Periwinkle, Emerald, Yellow | Gray 700 benchmark, Gray 400 peers; Periwinkle, Evergreen, Gold for named rivals |
| Eyebrow color | Orange 500 text | `#545454` text with an Orange 500 `→` |
| Display word | Optional Doto | None |
| Navigation | Rail + tabs / floating pill | Section chips at the top; one scroll |
| Chart kit | `charts.js` | `render.example.js` with `TOK` |

## SKILL.md wiring

Add a row to "Pick the format first":

| The run | Format | Start from |
|---|---|---|
| A report or brief the reader wants on a light page (print, deck, client request) | **Light** (one scrolling page, numbered sections, Finding + Read with care per section) | `light/light.example.html` + `light/FORMAT.md` |

And two rows to "Files in this skill": `light/` (the format) and
`assets/CarbonArc_Wordmark_Gray800_RGB.svg`.
