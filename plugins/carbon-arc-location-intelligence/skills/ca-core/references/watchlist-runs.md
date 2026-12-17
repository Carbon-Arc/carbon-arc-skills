# Watchlist runs: what every Carbon Arc watchlist shares

Read by a watchlist entry skill (the one the request reached), never on its own. This file holds the run
mechanics that are the same for every watchlist: the folder and the builder, the grains, pull and save, the
checks every list runs, calibration, events, the repeat run, how the page reads, publishing and the shared
config. The entry skill holds what is particular to its subject (what a row is, how rows and controls are
chosen, the subject's own checks) and the order of its gates; where a step is shared, it points here by
section. Where the entry skill and this file differ, the entry skill wins.

A watchlist is **a monitor, not a report**: the page is the template in `carbon-arc-report-v2/watchlist/`,
filled by the builder, and nothing else goes on it.

---

## 1. The two kinds of run, the folder and the builder

| Run | When | Gates | Billed calls |
|---|---|---|---|
| **Setup** | a new list, a row added, a dataset, place or control changed | all four, in full | the history, at three grains (§2) |
| **Repeat** | "run my watchlist" on an unchanged list | one line: the planned pulls | the newest 8 weeks, the newest 2 complete months, and the month to date where the list pulls it (re-pulled each run, so late data is replaced) |

Repeat runs are **attended**: the person starts each one and confirms the one-line pull list. A change of
any kind (a row, a dataset, a control) is a setup run for that row.

**A watchlist is one folder** that carries everything the next run needs, so any later session can refresh
it from "run my <name> watchlist". Create it at setup, where the person keeps their files (default
`Carbon Arc/watchlists/<slug>/` in their home or project folder; ask once if unclear), and tell them where it
is:

```
watchlist.json            the list: rows, controls, lags, events, artifact URL; no pull dates
data/week/ month/ day/    one CSV per insight, grain and run: <run date>_<insight>_<grain>.csv
pulls/<run date>.json     each run's planned calls (written by plan)
snapshots/<run date>.json each run's newest weeks, for the revision log
<slug>-watchlist.html     the page
```

**The builder** is `ca-core/scripts/build_watchlist.py`, the one engine every Carbon Arc watchlist runs on.
Find it once per session and call it as `python3 "$WL"`:

```bash
WL=$(find ~/.claude/plugins -type f -path '*carbon-arc-location-intelligence*/skills/ca-core/scripts/build_watchlist.py' ! -path '*/.trash/*' 2>/dev/null | head -1)
```

**If `$WL` comes back empty**, the plugin was installed somewhere other than `~/.claude/plugins` (the
desktop app keeps plugins in its own folder, under a name that does not contain the plugin's). Set `WL` to
`../ca-core/scripts/build_watchlist.py` relative to the folder the entry skill was loaded from (its base
directory), and check the file exists before running it. Never use a copy from another plugin or from
`.trash/`.

Its commands are `plan` (the pull list), `save` (one response into its CSV, with checks), `calibrate` (the
list's flag lines) and `build` (the page). **It computes every number on the page**: never compute one by
hand, never retype a number, never write the pull list by hand. Its module docstring documents the config;
the entry skill's `references/example-config.json` is a worked example with placeholder ids.

`plan` derives each run's calls from `watchlist.json` and what is already in `data/`: full history for
anything new (setup), else the re-pull windows above. Every window is aligned to its grain and sized to the
dataset's rows per call: the size it was tested at, at that location resolution (card 330 at US level, POS and
Amazon revenue 170, app users 165), else about 100; a list's own `rows_per_call` wins
(`carbonarc-mcp/references/pull-sizing.md`). A call past about 250 rows comes back in the MCP's large-response
layout (a written summary above the table, thousands separators); `save` reads it like any other. Rows that need the same window of the same insight share a
call up to that size, so a weekly refresh makes a few calls per insight and grain, not one per row. The MCP's
rate limit on data pulls (`framework_to_insight`: 12 at once, then 120 an hour, shared by everyone in the
organization) is what sets how long a run takes; `plan` prints the estimate. Lookups (`search_entities`,
`get_insights_from_entity`, `get_filter_options`) have their own, far higher limits and never bind at
watchlist sizes. Within a grain folder, files are read in name order and a later file replaces an earlier one
for the same date, so each re-pull simply supersedes.

**A series first saved by a probe** (a feasibility or total probe saved into `data/`) holds only its recent
weeks or months. `plan` backfills its history: when a series' earliest saved row is later than the history
window's start and no earlier pull list in `pulls/` asked back that far, it adds the missing span. A series
that was asked for its history and simply starts late (a brand that launched recently) gets only its re-pull.
So keep `pulls/`: it is how the planner tells the two apart.

## 2. The grains

Each grain is pulled at that grain; never build one from another (weeks summed into "months" give some
months five weeks and some four, and the wrong days at the edges).

| Grain | What it feeds | Window |
|---|---|---|
| **week** (`date_resolution: "week"`) | the headline value, its σ, the 1Y reading, the trend, the Weekly view | from at least two and a half years back (the two-year check needs 104 weeks plus a year of range) to the newest week. Windows **start on a Saturday and end on a Friday**: card weeks run Saturday–Friday, and a window that cuts one returns a partial week under the full week's date |
| **month** (`date_resolution: "month"`) | the Monthly view's year overlay; monthly context metrics | from three years back (11 months shown, against the same months one and two years earlier) to the newest month. Windows start on the 1st and end on a month end |
| **day** (`date_resolution: "day"`) | the Monthly view's month to date, one figure per metric under the chart (only where `pull_grains` includes day: a company list's default, not a Location list's) | this month from the 1st to today, and the same weekdays 364 days earlier |

**Datasets differ.** Before the plan, a series probe pulls a few weeks of each weekly dataset that is not card
to read which weekday its weeks end on; record it in `week_end` (Mon=0; default 4, Friday). A dataset with no
daily grain gets `grains`. A control read from another insight goes in the metric's source as
`control_insight` (or `control_ratio`). Card is asked for one combined row per period at week and day; whether
the monthly pull keeps the online and in-person split is the setting `split_grains` (§11).

## 3. Pull and save

Make each planned call with `framework_to_insight`, passing its `args` unchanged, save the response text to a
file, then `python3 "$WL" save pulls/<run date>.json <index> <response file>`. Calls run in parallel through
subagents, each given a slice of the indexes, within the rate limit.

`save` parses the table and writes nothing unless every row checks. It refuses:
- **a prose summary** instead of the table: split the call (its rows first, then its window) and re-pull;
- **a date outside the window**, or a week not ending on the dataset's week end;
- **a row outside the call's filters** (another place than the call's), and two rows for one entity, date and
  method;
- **a call for several rows without an entity ID column** (it files each row under its entity by that ID);
- **a response cut short**: a period missing between an entity's first row and the window's end (the MCP's
  size limit drops rows and keeps the dates). Re-pull it smaller, and lower that dataset's `rows_per_call`.

It prints **`NO ROWS`** for an entity that came back empty from a shared call: re-pull it alone before
reading it as missing. An entity a shared call drops every time goes in `pull_alone`, so every later call pulls
it on its own. An entity confirmed empty by a call of its own goes in `absent` as `"insight:entity"`, so later
runs stop re-pulling its history; `plan` prints what it skips.

**A subagent often cannot save a response mechanically** (the result is not written to a file, and it may not
read its own transcript), so it writes the table out by hand, and `save`'s parse and window checks do not catch
a mistyped value. Ask each subagent to say how every file was written. Before Gate 3, check every hand-written
file: its rows against the same rows in the previous pull (the revision log does this on a repeat run; a
revision of more than 10% on a large row needs a reason, such as late fill or a restatement shared by the
whole row), and one total against a series saved another way (a month's weekly rows against the monthly
pull). Never retype a number yourself.

## 4. Checks every list runs at Gate 3

Run `build` once for its log. The entry skill adds its subject's own checks; these apply to every list.

- **Fill comes from `data_library`, per dataset.** Read each dataset's tearsheet `lag` (free; e.g. card
  `T + 3 Days`, foot traffic `T + 5 Days`) and record it as `"fill": {"<insight>": {"lag_days": N}}`, with the
  run date as `as_of`. The builder sets each fill date to the newest date pulled, no later than the run date
  less the lag. Never set a dataset's fill from another dataset's lag, and never from judgment: a hand-set
  date needs the person's say-so at this gate. The fill date drives both views: the Weekly view stops at the
  last Friday on or before it; the month to date runs from the 1st to the fill date itself.
- **`CATEGORY BREAK?`**: a category whose YoY ran apart from both sides for a year (a step that reverses when
  it laps). Look at it against the known breaks (`carbonarc-mcp/references/datasets/card-panel.md`); a
  confirmed break is handled as the entry skill says (rebuilt from brands, excluded, or started after).
- **`FILL WARNING`**: the controls the rows are read against dipped together in the newest weeks (the only
  control, or two-thirds or more of two or more). It puts a Data note on the page (`meta.warning`) in plain
  figures: each dipping control's YoY for the two newest weeks, its range in the four weeks before, and
  whether each week held since the last run. **A warning, not an override**: a shared dip can be data still
  arriving or a real move, and one snapshot cannot tell which. The next run's revision log settles it, and
  the next run's note says so.
- **`SHARED MOVE?`**: two-thirds or more of the rows (at least 4) sit past the edging line the same way on
  one metric, on the weekly σ or, where the list has one, on 1Y σ. That is more likely one move than many: a
  change in the panel's coverage, or something every row shares. The builder logs it and adds a sentence to the
  Data note in plain figures (how many rows, and their σ range). Look at it before reading the flagged rows one
  by one, and say so when reporting them. It never changes a status.
- **Context data that moves in step across unrelated rows** is the panel, not demand. Drop the column or read
  it against its own category; never show it as each row's YoY.
- A confirmed data break on a row goes in `excluded` (`[{"name", "reason"}]`, listed on the page) until a year
  has passed, or stays with a one-line reason.

## 5. Calibrate the flag lines

`python3 "$WL" calibrate watchlist.json` scores every flaggable weekly metric of every row at each of the
last 52 weekly cutoffs, the same way the row is scored, and sets the **flag line** where 5% of those readings
fall beyond it and the **edging line** where 10% do (rounded to 0.1σ; never below ±2.0σ and ±1.5σ). Fewer than
400 readings keeps ±2.0σ and ±1.5σ, and says so. It writes the lines and their evidence to the config's
`calibration`, and the page states them.

**Never set the lines by hand, and never calibrate on a weekly run**: lines that move every week absorb the
very swings the page is there to show. The lines are set per list because σ on a gap that drifts, read through
overlapping 4-week windows, runs wider than its label by an amount that depends on the list (one pilot list had
16% of a year's readings beyond ±2.0σ, and its own 95th percentile at ±2.7σ). One pair of lines per list: per
metric they came out nearly the same, and per row a year holds too few independent readings. Adding or
dropping a row, a control or a flaggable metric means recalibrating; `build` reminds (§8).

## 6. Events, from the data

Events explain moves the page shows; they are never collected up front or offered for approval before any
data exists. Run `build` once for its log, then search the web (`ca-events` where shipped, for the method)
only:
- for each **flagged or edging** row, around the week its run beyond the normal range began (the Why it's
  flagged view marks it);
- for a clear step or spike on any row's charts that the row's σ does not cover (a jump on last year's line).

Record each as `{"entity": id, "date": "YYYY-MM-DD", "label": "…"}`, with its source. A calendar event that
moves every row on one dataset is `"entity": "all"` with `"metrics": [key]`, so it marks that column only. A
move with no event found gets no marker.

**The builder keeps a marker only where the series moves at its date**: one reading of the change across the
date (the 4 weeks starting in the event's week against the 4 weeks before, as a z against the same changes over
the year before), past the list's flag line. A named event is tested on the row's scored series (its gap to
the control); an `"all"` event on the row's own YoY. Every other event is logged `EVENT DROPPED` with its z,
or as `not enough history` (events more than about 22 months back). **Never add an event to fill a chart, and
never re-date one to make it pass.**

## 7. Gate 4

Show the calibrated lines and the share of readings beyond each; the builder's log (each flagged row's z and
two-year z, its 1Y reading where the list has one, and the entry skill's own checks); the events kept and
dropped (`EVENT KEPT` / `EVENT DROPPED`); and the notes it wrote. Approve, then `build` and publish (§10).

## 8. The repeat run

1. **Find the folder** (ask where it is if the session does not know) and read `watchlist.json`.
2. Set `as_of` to today and run `plan`. Show its summary as one line (calls by grain and the windows) and pull
   on a yes, as in §3.
3. **Events**: `build` once for its log, then search only around this week's flagged and edging moves (§6),
   and add any to `events`. Say in chat which the builder dropped.
4. `build`, then update the artifact at `artifact_url` (never a new one, so the link stays the same). `build`
   uses the saved lines and never changes them. It prints `CALIBRATION:` when the rows, controls or flaggable
   metrics have changed since the lines were set, and once the lines are 13 weeks old, with the share of
   readings since then beyond the flag line (about 5% is expected). Pass the reminder on in chat; recalibrate on
   a yes (§5) and show the new lines before building.
5. **If `build` prints `DATA NOTE`**, `watchlist.json` carries a Data note written by hand at an earlier run.
   It publishes unchanged unless you re-check it: rewrite it from this run's plain figures and revision log, or
   delete it, then build again. *(One list published a setup note calling the newest week "likely data still
   arriving" a week after the re-pull showed that week had held.)*
6. **Report in chat**, first anything that changed since last week, then any revision bigger than 1%, then
   each flagged row in one line (the metric, its σ, when the move began), then each 1Y flag in one line where
   the list has them (the metric, its 13-week average gap against the year-ago range), then what the entry
   skill adds. The builder writes `snapshots/<run date>.json` and compares the newest weeks with the latest
   **earlier** snapshot, so a rebuild in the same week still sees last week's values. Values that rose since
   last week were still arriving, so the log measures each dataset's real fill lag over time; if revisions
   keep exceeding the tearsheet lag, raise it with the data team rather than quietly widening the lag.

## 9. How the page reads

The builder computes every number; the entry skill says what a row and its control are for its subject.

- **Value**: the 4-week YoY ending at the weekly cutoff (weekly metrics), or the latest complete month's YoY
  (monthly context metrics).
- **σ (z)**: for a metric read against a control, the gap (the row's YoY less the control's) against that gap's
  mean and spread over the prior 52 weeks; for a row with no fair control, its own YoY against its own prior 52
  weeks, and `sigmaDefinition` says which rows are; the page then says a dip every row shares can flag it. **Every sales metric is read against the same control**:
  spend against the control's spend, transactions against its transactions, ticket against its spend over its
  transactions; so the control is pulled for every sales insight the list shows, at every grain. σ answers
  "did this change recently?": a move that has lasted months sits inside its own normal range and reads normal.
- **1Y σ and the switch** (a list whose `long_line` is a number, §11): "is this far from where it sat a year
  ago, and has it stayed there?" The gap's average over the last 13 weeks against its mean and spread over the
  52 weeks that ended a year before the cut, past `long_line` (default ±2.0σ, never calibrated: a 13-week
  average read weekly gives about four independent readings a year). The page then carries a "Score the list
  by" switch and **opens on 1Y**: it sets the status pills, the sort and the cells' σ to 1Y or Weekly, each with
  its own flag-line chips; the open row is the weekly charts in either mode. On Weekly a 1Y-flagged row's note
  leads with "1Y: …"; the builder logs `1Y FLAG`. Say which view a flag comes from when reporting it. A move
  older than a year fades from it (the year-over-year gap then compares the move with itself): say so when a 1Y
  flag disappears. A break dated 52 to 104 weeks before the cut skews that row's 1Y reading: add a one-line note
  to the row when one does.
- **Why it's flagged**, above the cards in the Weekly view: per flagged metric, the row's YoY against its
  control's as two lines, then the gap the σ is measured on (or the row's own YoY) as 30 weekly bars with the
  normal range shaded and a dashed line where the current run outside it began. It answers "where did this flag
come from?", which the overlays cannot when the control moved and the row did not. The Monthly view draws the same
  cards on 18 calendar months with a monthly σ against the 12 months before the latest; it can differ from the
  row's weekly σ, and the page says so.
- **An open row shows one thing first**: a flagged row opens on one title line and the Why it's flagged cards;
  the year overlays sit behind a "Show levels against one and two years earlier" button, closed by default. A
  row with no Why it's flagged view shows its overlays straight away.
- **Weekly and Monthly views are year overlays**, so a YoY that is only strong or weak against last year shows
  as last year's line spiking or dipping. Weekly: the last 13 weeks as three lines of rolling 4-week totals
  (Current, 1Y ago, 2Y ago); the last point of Current against the last point of 1Y ago is the row's value.
  Monthly: the last 11 complete calendar months as three lines of levels, this year against the same months one
  and two years earlier; the card's headline is the latest month's YoY with its Y/2Y. Under each chart: the
  row's σ and the gap to the control on one and two years; the Monthly card adds the month to date's YoY (to the
  fill date, against the same weekdays 364 days earlier; 13 days never share a scale with full months, so it
  stays off the lines). The overlays have no σ of their own: the row's σ is the weekly one. Dated events are rings on the line whose year carries
  them. Each metric sets `levelFormat` (`money`, `count`, `price`). **Levels are panel dollars or counts, which
  drift with the panel: shape and comparison only, never a size claim.**
- **Context metrics** are shown, never flagged.
- **Checks the builder runs**, writing a row note only when one changes how the row reads: lapping a weak or
  strong year (a flagged or edging metric whose two-year change is inside its range); and the entry skill's own
  checks. It refuses week dates that are not the dataset's week end, and a dataset with no fill lag or date.
- **Flag and edging lines** are the list's calibrated lines (§5); the footer chips offer the flag line and one
  step either side. A list with no calibration uses ±2.0σ and ±1.5σ. The page **names both lines with their
  values wherever a band or count depends on one**: the Edging status, the tinted cells and the gray dashed rule
  use the edging line; the Flag status, the filled cells, the red dashed rule and the Why it's flagged bands use
  the flag line. Unnamed, "±2.3σ" on a chip and "±1.9σ" in a header read as numbers that do not reconcile.
- **One list, built to scan**: sorted by largest σ, a status pill per row (Flag ↓/↑, Edging ↓/↑, Normal) naming
  the metric that set it, every metric cell showing its value and σ (filled past the flag line, tinted past the
  edging line), dashed rules where the list crosses each line, and a Read column carrying the row note. Every
  row starts closed. Nothing on the page singles out one row as the reader's own.
- **Compare, above the list**: every row's YoY on one axis with the list's median dotted, so a reader can set
  rows against each other instead of one at a time. It opens on the five largest σ and holds up to five lines,
  each its own color, every row treated alike; it reads the series the builder already writes for Why it's
  flagged, so nothing new is pulled; its axis fits the data, pinning only one-off spikes. `compare` in the
  config changes the opening rows (`{"defaults": [...]}`) or hides it (`{"show": false}`). Its **Share of set**
  switch draws each row's share of the list's combined spend or transactions over the last 52 weeks and 36
  months: a share of the rows on the list, never of a market or of all spending; say so if a reader treats it as
  one.
- **Title and subtitle**: `meta.title` is a short list name (the entry skill says how to name it);
  `meta.subtitle` is the period only ("4 weeks to {cut} vs a year earlier"): no row count and no data date (the
  page prints "Data to <fill>" itself). No `eyebrow`.
- **What stays on screen**: the list, the Data note, the flag-line chips, the shading key and the source line.
  The σ definition, `meta.note` (controls, method changes, excluded rows, how the lines were set) and the full
  source go in a Sources & methods section at the bottom, closed by default. A sentence goes in the Data note
  only if a reader would misread this week's flags without it.
- **The Data note gives plain figures a reader can tie out**: a control's year-over-year change for each week,
  its range in the weeks before, and whether each week held when pulled again. Never a derived measure such as
  points below a median (*one list's note said spend ran "8 to 17 points below its recent pace", and the
  reader could not find those numbers anywhere on the page*). The builder writes its warning this way; write one by hand only when it cannot, in the
  same form.
- **One note per row**: the one about the row's biggest move. The builder logs the others.
- **Your own notes, where they earn it**: the builder's checks are a floor. After a build, read the log and the
  page; when a reader would misread a row without a line, add one as `note` on that row in `watchlist.json`: an
  edging row with a clear reason in the data, or a large move the σ does not flag (e.g. "Not flagged, but the
  spend gap fell 60 pts in 13 weeks"). Only what the data shows, one short line, no causes it cannot support. A
  note carries into every later run, so re-read it each run and remove it once it no longer holds. Notes and
  statuses use the σ the page shows (one decimal). **A note never changes a row's status**: the reader sees
  the flag and the reason together.

## 10. Publishing

The page is a file the person keeps and re-opens weekly. Fill only the template's data block (the builder does
this) and set `meta.illustrative` to `false`. Publish as an Artifact on the first build, save its URL in
`watchlist.json` as `artifact_url`, and update that artifact on every repeat run, so the link stays the same
week to week.

The page's look belongs to the template, on every model and every viewer: never edit its CSS, colors, fonts or
markup, and never apply the report formats' font or palette rules to it (they do not hold here, and the native
page fails them by design). Before publishing, run the build gate on the page,
`python3 "$CA/verify_build.py" <page>.html` (add `--template=<path>` for a list with its own `template`). On a
watchlist page it checks only that everything outside the data block matches the template byte for byte, plus
the AI line; if `template_intact` fails, rebuild with `build_watchlist.py build`, never fix the page by hand.

## 11. Config

`watchlist.json` in the list's folder; the builder's module docstring is the full reference, and the entry
skill's `references/example-config.json` a worked example. Shared fields:

- **Run**: `as_of` (the run date); `files`, a folder per grain (`week`, `month`, `day`); `snapshots` (a
  folder); `page` (the output file); `artifact_url`; `template` (only to use another template).
- **Fill and pulls**: `fill` per insight (`{"lag_days": N}` from its tearsheet, or a date set by hand at Gate
  3); `absent` (`"insight:entity"` pairs with no rows; one pilot name had no ad data); `pull_alone` (entities a shared call drops);
  `rows_per_call` per insight (overrides the dataset's tested size; set it only from a test, or lower it after a
  cut-short response); `week_end` per weekly insight;
  `grains` per insight where it lacks one; `rows_per_period` per insight where a period returns more than one
  row; `split_insights`.
- **Rows and metrics**: `names` (each row: `id`, `name`, `control`, optional `note`, `group`); `carc_ids` (a
  list-local id mapped to its real Carbon Arc id, where two list ids share one); `representations` where an
  entity is not a `service` (categories are inferred); metrics with their source insight (or a ratio of two),
  their `z` basis (`basket` against the control, or `own`), `control_insight` or `control_ratio`, `aggregate`
  where it is not `sum`; column groups, trend and tail columns; `excluded`; `events`; `compare`.
- **Controls**: `controls`, by name; the kinds each subject uses are in its entry skill.
- **Lines**: `calibration` (written by `calibrate`, never by hand: `flag`, `edge`, `from`, `to`, `readings`,
  `share_beyond_flag`, `share_beyond_edge`, `calibrated_on`, `note` when the defaults were kept, and `list`, what
  it was calibrated on); `long_line` (§9).
- **Meta text** may use `{cut}` (the weekly cutoff) and `{fill}` (the lead dataset's fill date), filled in at
  build.

**Settings whose default comes from the plugin** (`package`, set by the entry skill; a list's own value wins):

| Setting | What it does | Company Intelligence | Location Intelligence |
|---|---|---|---|
| `deep_dive_reports` | the reports a row may hand off to, as a new run; `[]` for none | the insights report and the earnings preview | none |
| `long_line` | a number turns on the 1Y reading and the page's Weekly / 1Y switch, which opens on 1Y; `null` turns it off | off | 2.0 |
| `split_grains` | the grains at which card is pulled split into online and in person (for an online-share break check) | month | none (one combined row at every grain) |
| `row_noun` | what the builder's own sentences call a row | names | categories |
| `pull_grains` | the grains pulled unless an insight's `grains` says otherwise; day feeds only the Monthly card's month to date | week, month, day | week, month |
