# Carbon Arc weekly watchlist: formatting template

Template v1.15. v1.3 added three optional fields, v1.4 the year overlay, and v1.5 lets the overlay fill the weekly view too, and v1.6 adds an optional brand picker that redraws the cards for a ticker's brands, and v1.7 draws an At a glance chart of every flagged metric's YoY above the cards, and v1.8 replaces At a glance with a "Why it's flagged" view when the data carries it (below), and v1.9 lets a list set its own flag-line choices and edging gap (`meta.thresholds`, `meta.watchGap`), and v1.10 puts less on screen at once (one title line per open row, year overlays and Sources & methods closed by default, an optional `meta.warning` above the table, every label naming its line), and v1.11 turns the two sections into one list built to scan (below), and v1.12 adds a Compare chart above the list that draws every name's YoY on one axis, and v1.13 fits that chart's axis to the data and adds a Share of set view, and v1.14 ends each open row in a Deep dive block that hands the name to a full report (below), and v1.15 adds a Weekly / 1Y switch above the list for data that carries a 1Y reading (below); older data objects render unchanged.

This file covers **presentation only**: what the page looks like, what data it accepts, and how it displays that data. It does not say how any number is sourced or calculated. Whatever produces the data is responsible for that.

## What the page is

A weekly monitoring page. It is read by an investor or a corporate strategy team every Monday, and it answers one question in about ten seconds:

> Did anything on my list move enough to need a closer look?

It is not a report. Do **not** add:

- a narrative headline
- numbered findings
- a "bottom line" section
- KPI or count tiles

The page opens straight onto the watchlist: the header, then the Compare chart (v1.12), then the list. The chart is the one exception to "no tiles above the list": it compares the names, it does not summarize them.

## Files

| File | What it is |
| --- | --- |
| `watchlist-template.html` | The template: one self-contained HTML file containing the renderer and a JSON data block. It ships with sample data. |
| (examples) | Kept out of the shipped library; the template's embedded sample uses neutral names (Brand A, B, …). |

**All sample values are illustrative.**

## How to fill it

1. Copy `watchlist-template.html`.
2. Replace **only** the contents of `<script type="application/json" id="watchlist-data">` with the data object below.
3. Escape any `</` inside strings as `<\/`.
4. Set `meta.illustrative` to `false` for real data. This removes the dashed "Illustrative values" tag.
5. Don't edit the CSS or the renderer. Every difference between watchlists goes in the data object.

The page needs no build step and no framework, and loads nothing from outside it. It uses the reports' open-license faces, Hanken Grotesk and DM Mono (`../assets/fonts.css`); `build_watchlist.py` embeds both in the page as base64, so it renders the same offline and in any viewer.

The page declares itself with `<meta name="ca-format" content="watchlist">`. A filled page differs from this template only inside the `watchlist-data` block and `<title>`; `verify_build.py` checks exactly that (`template_intact`) and none of the report formats' font or palette rules, which this page does not follow. Its look changes only by changing this file.

## Data object

```jsonc
{
  "meta": {
    "title": "Consumer core watchlist",       // v1.11: one large title, a short list name; not "<brand> and competitive set"
    "subtitle": "4 weeks to Nov 13, 2026 vs a year earlier",   // v1.11: the period only; no name count, no data date
    // "eyebrow" is no longer shown (v1.11); older data may still carry it
    "illustrative": false,
    "palette": "greenred",                 // "greenred" (default) | "blueorange"
    "defaultThreshold": 2.0,               // the flag line the page opens on; one of meta.thresholds
    "thresholds": [1.5, 2.0, 2.5],         // optional (v1.9): the flag-line choices in the header; default [1.5, 2.0, 2.5]
    "watchGap": 0.5,                       // optional (v1.9): flag line minus edging line; default 0.5
    "longLine": 2.0,                       // optional (v1.15): the 1Y flag line the 1Y view opens on; with any metric's z1y, shows the switch
    "longThresholds": [1.5, 2.0, 2.5],     // optional (v1.15): the 1Y view's flag-line choices; default [1.5, 2.0, 2.5]
    "sigmaDefinition": "…",                // optional: one plain-language line saying what σ means for this data; shown in the footer and on hover
    "note": "…",                           // optional: method notes; shown in Sources & methods (closed by default)
    "warning": "…",                        // optional (v1.10): a data warning every row is read through; a Data note above the table
    "cut": "Nov 13, 2026",                 // optional (v1.10): last week read, as text; dates the open row's weekly title
    "fill": "Nov 15, 2026",                // optional (v1.10): data through, as text; dates the monthly title; v1.11 prints "Data to <fill>" at the header's right
    "source": "■ Carbon Arc <dataset> - CA00XX · … · Data through <date>",
    "detailTitles": { "weekly": "Weekly YoY · …", "monthly": "Monthly YoY · …" },
    "rangeLabel": "vs normal"                // optional (v1.3): replaces "vs own range" in headers, tooltips and cards,
    "periodLabel": "Last 4 wks",             // optional (v1.3): replaces "This week" in the status header
    "compare": { "defaults": [ "Brand A", … ], "show": true }   // optional (v1.12): the Compare chart's opening names (up to 5), or show false to hide it
  },
  "columns": {
    "groups":  [ { "label": "Card spend", "span": 2 }, … ],
    "metrics": [ { "key": "spend", "header": "YoY", "label": "Card spend", "flag": true }, … ],  // 1–6
    "trend":   { "header": "13-wk spend YoY", "name": "card spend YoY", "unit": "%", "step": "wks" },  // unit, step optional (v1.11)
    "tail":    { "header": "Share 1W", "format": "pct" }     // "pct" | "share" (0–1) | "text"
  },
  "rows": [
    {
      "name": "Brand A",
      "tag": "SG",                                   // ticker, parent, or "Private"
      "note": "…",                                   // optional (v1.3): the row's Read column (v1.11), e.g. why a flag is explained
      "control": "Athletic Wear Retail",              // optional (v1.11): named under the tail value; default the row's why.controlName
      "category": "Fast casual",
      "metrics": { "spend": { "value": -11.8, "z": -2.6 }, … },   // value = % shown; z = σ shown
                                                     // optional (v1.15): "z1y" (the 1Y σ) and "long" ({avg, base, sd, unit})
      "long": { "metric": "Transactions", "key": "txns", "z": -3.7, "note": "1Y: …" },  // optional (v1.15): the row's largest 1Y reading past its line
      "trend": [ … ],                                // series drawn in the trend column, oldest → latest
      "trendZ": -2.6,                                // optional: colors the sparkline
      "tail": -4.1,
      "levels": {                                    // optional (v1.13): the Compare chart's Share of set; additive metrics only (never a ratio such as ticket)
        "weekly":  { "spend": { "labels": [ … ], "values": [ … ], "from": "Mar 7, 2026" } },   // last 52 weeks' rolling 4-week totals
        "monthly": { "spend": { "labels": [ "Nov '23", …, "Oct '26" ], "values": [ … ] } }    // last 36 complete months; from (optional): first period with spend
      },
      "deepDive": {                                  // optional (v1.14): the report this row hands off to, as a new run
        "report": "company-insights-report", "reportLabel": "Company insights report",
        "anchor": { "metric": "Transactions", "key": "txns", "z": 4.7, "up": true, "line": 2.7,   // null when nothing is flagged
                    "composition": { "nameFrom": -9.0, "nameTo": -5.0, "controlFrom": 3.0, "controlTo": -3.0, "kind": "against", "pct": 60,
                                     "testSet": true, "text": "about 60% of the gap's move is the control" },
                    "crossed": "Nov 6, 2026", "began": "Oct 2, 2026", "control": "Other coffee chains", "also": [ "Card spend +3.6σ" ],
                    "from": "Sep 5, 2026", "to": "Nov 13, 2026", "yearFrom": "Sep 6, 2025", "yearTo": "Nov 14, 2025" },
        "events": [ "Oct 20, 2026: Price cut" ],     // events on file in those weeks
        "lapping": "",                               // the two-year note when it is about the anchor metric
        "prompt": "Build a company insights report on …"
      },
      "history": {
        "weekly":  { "spend": { "labels": [ … ], "values": [ … ], "mean": -1.4, "sd": 4.0, "unit": "pts", "zLabel": "vs normal gap to basket" } },  // unit, zLabel optional (v1.3)
        "monthly": { "spend": {                      // either the bar form above, or the year overlay (v1.4):
          "kind": "years",
          "labels": [ "Dec", …, "Oct" ],             // months shown, oldest → latest
          "lines": [ { "label": "Current", "values": [ … ] },   // this year, then one and two years earlier
                     { "label": "1Y ago", "values": [ … ] },
                     { "label": "2Y ago", "values": [ … ] } ],
          "format": "money",                         // money | count | price: how levels print
          "yoy": [ … ], "y2y": [ … ],                // each month's % change on one and two years earlier
          "gap": [ … ], "gap2": [ … ], "vs": "basket",   // optional: the same, as a gap to the control in pts
          "mtd": { "label": "Nov 1–13 '26", "yoy": -4.8, "gap": 10.2 },   // optional
          "markers": [ { "i": 8, "line": 1, "label": "Aug 19, 2025: …" } ] // optional: a ring on that line's month
        } }
      }
    }
  ]
}
```

### Field rules

| Field | Rule |
| --- | --- |
| `columns.metrics` | 1 to 6, in display order. Anything after the 6th is dropped. Include only what's worth showing. |
| `metric.flag` | `true`: the page can color the value, and it counts toward status. `false`: always plain text (context only). |
| `metric.header` / `label` | `header` sits above the column. `label` is the full name used in "Biggest move" and in the expanded cards. |
| `columns.groups` | The spans should total N + 2 (the metrics plus trend and tail), or N. v1.11 draws a band only over the metric columns, and only when one band over them has a label. |
| `metrics[key].value` | A % number. `null` displays "—", meaning no coverage. |
| `metrics[key].z` | A σ number. `null` means the value can't be flagged. A row where no flaggable metric has a `z` shows "Not enough history" and is listed last. |
| `trend` | Any length of 2 or more. Drawn as a sparkline with a dotted zero line. |
| `history` | Optional. Supply one entry per flaggable metric to fill the expanded row. `mean` and `sd` place the gray band of the fallback bar cards (mean ± (threshold − watchGap) × sd, the edging line) and set the σ shown on each card. If a metric has no history, its card shows the value with "No history supplied". |
| `meta.rangeLabel` | Optional (v1.3). What σ is measured against, in reader words. Default `vs own range`. Set it whenever σ is not the name's own history (e.g. `vs normal` when spend is measured against a basket). |
| `meta.periodLabel` | Optional (v1.3). What the headline value covers, e.g. `Last 4 wks`. Default `This week`. |
| `row.note` | Optional (v1.3). The Read column (v1.11). Use it when a reader would misread the row without it: a lapped year, a one-brand dependency, or a large move the σ doesn't flag (e.g. "Not flagged, but the spend gap fell 60 pts in 13 weeks"). Any status can carry one. It does not change the row's status. |
| `row.control` | Optional (v1.11). The control's name, printed under the tail value. Default: the first `why.controlName` in the row's weekly history; none when σ is read on the name's own history. |
| `columns.trend.unit` / `step` | Optional (v1.11). The trend cell prints the series' latest value and its change over the series ("−60.4 pts in 13 wks"). `unit` is `pts` or `%` (default: `pts` when the trend's name or header says "gap", else `%`); `step` names the series' period (default `wks`). |
| `history.*.unit` | Optional (v1.3). `"pts"` when the values are a gap to a basket, not a YoY %. The card prints `+11.3 pts`. Default `%`. |
| `history.*.zLabel` | Optional (v1.3). Overrides `rangeLabel` on that card, e.g. `vs normal gap to basket`. |
| `history.*.kind: "years"` | Optional (v1.4). Draws the card as a year overlay: three lines of levels on the same months, this year in black, a year earlier in gray, two years earlier dashed. The card's headline is the latest month's YoY with its Y/2Y beside it; gaps, the month to date and markers print under the chart. It shows whether a YoY is the year-ago comparison: the reader sees last year's line dip. No `mean`/`sd`; the row's σ stays where it is. Levels are the dataset's own (panel dollars or counts), never company revenue. Overlay cards sit side by side like the bar cards (about 420px each at a 1440px window), wrapping below 320px each. |
| `history.weekly` as an overlay | Optional (v1.5). The same `kind: "years"` entry, with rolling 4-week totals as the lines and `headLabel` (e.g. `4 wks to Nov 13`) in place of the latest label in the headline. The row's σ prints under the chart, with `zLabel`. Every other week label is shown once there are more than 12. |
| `brands` | Optional (v1.6). A ticker's brands: `[ { "name": "…", "metrics": { … }, "history": { "weekly": { … }, "monthly": { … } } }, … ]`, each shaped like a row's own `metrics` and `history`. The expanded row shows a brand picker on its own line above the cards (first "All brands · <tag>", the ticker's own series); picking a brand redraws the same cards for it, in whichever view is selected. A brand never changes the row's status. |
| At a glance (v1.7) | No new field. When the selected view's flagged metrics are year overlays, a chart above the cards draws each one's `yoy` as a line (first black, then blue, then orange), one chart per `columns.groups` entry (so each dataset gets its own), side by side, with its latest value in the legend, so a reader sees which metric moved before reading the overlays. It follows the Weekly/Monthly toggle and the brand picker. |
| `history.weekly.<key>.why`, `history.monthly.<key>.why` (v1.8) | Optional. Draws **Why it's flagged** above the cards in the view whose history carries it, and drops At a glance in both views; without it the page renders as v1.7. Fields: `labels` (week labels, oldest first); `name` (the name's YoY % per week); `control` (its control's YoY % per week, or `null` when σ is read on the name's own history; then no control line is drawn); `controlName`; `values` (the series σ is measured on, one per week: the gap in pts, or the name's YoY %); `z` (each week's σ against the same normal range as the row; the last must equal the row's σ); `mean` and `sd` (that normal range); `unit` (`"pts"` for a gap, `"%"` for own history); `baseFrom` and `baseTo` (the dates the normal range covers, as text). Per metric, the card shows the latest value, its σ and the range, the name's line against the control's, and the bars with the range shaded at the chosen ±σ, colored outside it, with a dashed line where the current run outside it began. It follows the threshold chips and the brand picker. The monthly entry adds `"grain": "month"`: its labels are months, and its `z` is a monthly σ against its own normal range (`baseFrom` to `baseTo`), which can differ from the row's weekly σ; the page says so under the cards. Why: a σ on a gap can flag with the name's own YoY flat, when the control moves, and the year overlays do not show the control at all. |
| `history.*.contrib` / `total` | Optional (v1.6, brand cards). The brand's change as points of the ticker's YoY (`contrib`) and that YoY (`total`); the card prints e.g. `−12.8 pts of Gap Inc.’s −16.3% YoY`. Levels only, never a ratio such as ticket. |
| `meta.compare` | Optional (v1.12). `defaults`: up to five row names the Compare chart opens on, in color order; names not on the list are ignored. Without it the chart opens on the five names at the top of the list (largest σ). `show: false` hides the chart. The chart needs no other field: it reads each row's `history.<gran>.<key>.why.name`, else the year overlay's `yoy`, else the bar form's `values` when they are YoY % (not `pts`). |
| `row.levels` | Optional (v1.13). Each name's levels for the Compare chart's Share of set, per grain and additive metric: `labels` and `values`, oldest first, the same labels on every row (weekly: the last 52 weeks' rolling 4-week totals, ending on the YoY weeks; monthly: the last 36 complete calendar months, back to back). A period the dataset was pulled for in which the name had no spend is `0`, with `from` naming its first period with spend; a period nobody was pulled for is `null` and has no share. Never a ratio such as ticket. Without it, Share of set falls back to the year overlays' `lines` (13 weeks; the overlay months of three years, so a month the overlays leave out has no share). |
| `metrics.<key>.z1y`, `.long` | Optional (v1.15). The 1Y σ: the metric's average over the last 13 weeks against its range over the 52 weeks that ended a year earlier, and `long` ({`avg`, `base`, `sd`, `unit`}) behind it. Read only by the Weekly / 1Y switch. |
| `row.long` | Optional (v1.15). The row's largest 1Y reading past its line: `metric`, `key`, `z`, and `note`, the text the producer leads `row.note` with, which the 1Y view leaves out. |
| `row.deepDive` | Optional (v1.14). The one report the row hands off to, as a new run in Claude: `report` (a skill name) and `reportLabel`; `anchor` (null when nothing is flagged): the flagged metric with the largest σ, its `z`, `up`, the flag `line`, when it `crossed` the line and when the move `began` (null: before the weeks drawn), its `control`, other flagged metrics in `also`, `composition` (the name's own YoY and the control's from the week the move began to the latest; `kind`: `against` when they moved apart, with `pct` the control's share of the gap's move, `with` when they moved the same way and `pct` is the share of the name's own move the control shares, `outran` when the control moved the same way by more; `testSet`; and `text`, the sentence the page prints; null on own history), and the weeks searched for events (`from`–`to`, and `yearFrom`–`yearTo` a year earlier); `events` on file in those weeks; `lapping`, a note to read with it; `prompt`, the text that starts the report. All dates as text. The page composes the block's sentences from these fields and never changes `prompt`. |
| `history.*.markers` | Optional (v1.4). A dated event, drawn as a ring on the line whose year carries it (`line` 0, 1 or 2) and named under the chart. Dates come from public sources; the label says when, never why. The builder passes only events the series moves at (a change across the date past the list's flag line); the template draws whatever it is given. |
| `history.*.mean` / `sd` | Compute weekly and monthly separately. Monthly values move less, so reusing the weekly `sd` makes the monthly band too wide. |
| Text | Keep names to one line. Categories should be 1–3 words. Write "Carbon Arc" as two words. Use sentence case with no end punctuation in titles. No emoji. |

## How the page displays the data

| Element | Behavior |
| --- | --- |
| Status for each row | Uses the flaggable metric with the largest \|z\|. **Flag ↑ / ↓:** \|z\| ≥ threshold, a filled pill. **Edging ↑ / ↓:** \|z\| ≥ threshold − `meta.watchGap` (0.5 by default), rounded to 0.1, an outlined pill. **Normal:** otherwise, plain gray. Flag and Edging rows name the metric that set the status under the pill. These words are fixed. |
| One list (v1.11) | No sections. Every row in one list, sorted by largest \|z\| (rows with no history last). A dashed rule marks where the list crosses the flag line ("±2.9σ flag line", red) and the edging line ("±2.4σ edging line", gray), each drawn only when there are rows on both sides of it. |
| Columns (v1.11) | Status · Name (bold, chevron, the tag in mono beside it; the category is not shown) · one column per metric · Read (`row.note`) · trend · tail. Width: 2 + N + 3 columns. |
| Metric cells (v1.11) | The value with its σ underneath. Filled (the palette's fill) past the flag line; a light tint past the edging line; plain otherwise. Shading follows σ, not the value's sign, and the footer says so. Context cells are never shaded and show no σ. Hover shows the σ. |
| Trend cell (v1.11) | The sparkline, the series' latest value and its change over the series. |
| Tail cell (v1.11) | The value, with the control's name under it when there is one. |
| Header (v1.11) | `meta.title` as one large H1, `meta.subtitle` under it, "Data to <`meta.fill`>" at the right. No eyebrow, no counts. |
| Compare (v1.12) | A white card between the header (and Data note) and the list. One line per selected name: its YoY on the selected metric, on one axis, with the median of every name on the list dotted. Up to five lines at once, each its own color (Cobalt, Gold, Evergreen 600, Periwinkle, Emerald, checked for color-vision separation); a line keeps its color while it stays on. Every name is treated alike: no line is the reader's own. A toggle per name, with its latest value; past five the others dim and say to turn one off first. Metric chips (every metric with a series) and Weekly / Monthly. Each line ends in its name. A readout beside the chart lists the selected names at the hovered period (latest by default), with each one's gap to the median. The axis fits the selected lines and the median (v1.13): it leaves out at most each line's two highest and two lowest points, and only spikes (a point that would stretch the line's own range by more than half), never the latest point; a left-out point is pinned to the edge and named in one clause per name under the chart. When one line stretches the axis to twice or more what the others need, a line says so ("<name> sets the scale; turn it off to see the others closer"). A YoY / Share of set switch (v1.13) draws each name's share of every name on the list's combined spend or transactions per period, from `row.levels`; it has no median, its readout gives each share and its change since the window's first period plus the selected names' combined share, and a note says it is share of the names on the list (names not on it, and channels the panel doesn't see, are not counted) and which names count as 0% before their first period with spend. Turning a name off never changes anyone's share. Hover and toggles redraw only the card; the list, the open row and the flag line are untouched. Below 720px the end labels drop and the readout names the lines. |
| Weekly / 1Y switch (v1.15) | When `meta.longLine` is set and any metric carries `z1y`: "Score the list by" above the list, with **1Y σ · far from a year ago, and stayed?** and **Weekly σ · did it change recently?**. The page opens on 1Y. On 1Y the status pills, the sort, the dashed rules, each metric cell's σ, its shading and its tooltip ("vs the year-ago range") follow `z1y`; the values, the trend and tail columns, the Compare chart and the open row (the weekly charts) do not change. Each mode keeps its own flag line: the footer chips offer `meta.longThresholds` on 1Y, opening on `meta.longLine`, with "fixed, not calibrated" in the hint, and `meta.thresholds` on Weekly; the edging line sits 0.5σ inside the 1Y line. On 1Y the Read column leaves out `row.long.note` (the cells carry it); on Weekly it stays, as the hint that a row has a 1Y flag. The footer's reading line says which σ is showing, and Sources & methods adds "How to read 1Y σ". Without `meta.longLine` the page renders as v1.14. |
| Threshold control | "Flag beyond ±1.5σ / ±2.0σ / ±2.5σ" chips at the top of the footer (v1.11). Changing it re-renders statuses, rules, shading and the open row. |
| Data note | `meta.warning`, when present, in a red-ruled box above the table. Only a warning every row is read through goes here (e.g. every control dipping in the latest weeks); method notes go in `meta.note`. |
| Open row, flagged (v1.10) | One title line beside the Weekly / Monthly toggle: "<name> · Why it's flagged · each rolling 4 weeks' YoY to <cut>, against its <control>". Then the Why it's flagged cards, one caption under them that says once what the bars are and that the gray band runs to the **flag** line, and a "Show levels against one and two years earlier · N charts" button. The year overlays and their note appear only after that button is pressed; it stays open across toggles and closes when another row opens. A row with no Why it's flagged view keeps its `detailTitles` title and shows its cards straight away. |
| Deep dive (v1.14) | The last thing in an open row, below the cards and the levels button: a block headed "Deep dive · <reportLabel> · a new run". With an `anchor` (dark rule on the left): "What turned <name>? A full report on <name>, starting from the events around the climb / drop" (an earnings preview says so), then two labeled lines, **Inflection** (the metric moved past the ±line flag line in the 4 weeks to `crossed`, now z against `control`; the move began in the 4 weeks to `began`; also flagged; and from `composition`, how much of the move is the control) and **Events** (the weeks searched, this year and a year earlier, and the events on file, or that the report looks for them), and `lapping` as "Read with care: …". Without one (light rule): one sentence on what the full report covers. Buttons: **Copy prompt** (copies `prompt`; if the clipboard is blocked, shows the prompt to select) and **See the prompt** (shows it in mono). The buttons never open or close the row. It belongs to the ticker, not the brand picked. A page cannot start a run; the reader pastes the prompt into Claude. |
| Sources & methods (v1.10) | Below the footer legend and source, a button that opens: how to read σ (`sigmaDefinition`, the two lines, hover), `meta.note`, `meta.source` in full, and last, word for word, "Generated by AI via Carbon Arc Skills. Not reviewed by Carbon Arc." (the line every Carbon Arc report ends its sources with; the template writes it, not the data). Closed by default. |
| Expanded row | Click a row to open one card per flaggable metric. Each card has the latest value, its σ, and bars for each week or month over the gray band. Bars outside the band are lighter green or red, and the latest bar is the darkest. Hovering a bar shows its period, value and σ. Cards fill the row (three to a row at desktop width). There's a Weekly / Monthly toggle. Only one row is open at a time, and every row starts closed (v1.11). |
| Width | Columns = 2 + N + 3. The table fills the page width (max 1360px) and scrolls sideways below about 880 + 108 × N px. A list with 5 or 6 metrics uses narrower columns (metric 92px, trend 160px with a smaller sparkline, Read from 150px; the driver label under the pill may wrap), so it fits a 1440px window without scrolling sideways; 1–4 metrics keep the wider columns. |

## Visual system

- **Design system:** Carbon Arc Rebrand Design System. Light Gray 200 background `#EDEDED`, white cards, 24px card radius, pill controls, no shadows.
- **Type:** the reports' open-license faces: Hanken Grotesk for text and the H1, DM Mono for labels and numbers. Not the licensed Marund faces, and **never a dotted face** (Doto or MD Thermochrome).
- **Orange `#FF7125` is the brand accent only:** the active threshold button. It never means "down".
- **Green/red:** green uses Evergreen. The red (`#D92D20` / `#B42318` / `#FAD4D4`) isn't in the design system yet. `"palette": "blueorange"` switches to the on-system alternative.
- **Footer:** the threshold chips, the shading key, one line on how status and shading are set, and `meta.source` (the Carbon Arc dataset(s) and the "data through" date) stay visible; everything else is in Sources & methods.

## Not in this template

- **No next-earnings column.**
- **No breadth indicator** (e.g. "2 of 5 signals out").
