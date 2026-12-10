---
name: company-watchlist
description: "Use this skill when someone wants to keep an eye on a list of companies or brands week to week: set up a watchlist, re-run 'my watchlist', or ask which names on a list moved enough to need a closer look. It builds one page that flags the names whose card spend, transactions, ticket or other attached sales data moved outside their normal range, measured against the name's Carbon Arc category, and hands any flagged name to a deeper report. Not for a full read of one company against its rivals: that is company-insights-report. Not for what a listed company's quarter is tracking at: that is company-earnings-preview."
metadata:
  author: Carbon Arc
  version: '0.5.0'
---

# Company watchlist

The orchestrator for a watchlist: a saved list of 5–30 companies or brands, read every week, that answers
one question. **Did anything on my list move enough to need a closer look?** It is a monitor, not a
report: the page is the template in `carbon-arc-report-v2/watchlist/`, and nothing else goes on it.

**Three steps, in this order, before anything else:**

1. Invoke **`ca-core`**, and follow it throughout.
2. Fix the reader. A list of tickers for a fund or an equity question → read
   **`ca-core/references/readers/investor.md`**; a brand's own team watching itself and its competitors →
   **`corporate.md`**. If the request does not make it plain, ask once (ca-core §1). Record it in
   `watchlist.json` as `reader`, and on a corporate list the reader's own company as `own` (onboarding asks
   which name is theirs); both only shape each row's deep dive, never the page.
3. Read **`ca-core/references/setup-brand.md`** (the data map) and, for an investor list,
   **`setup-equity.md`**.

**Modules this watchlist runs:** none on the page; each row hands its name to `company-insights-report`, or `company-earnings-preview` for a ticker on an investor list, as a **new run**, never inside this one (Deep dive, below). Subject angles (`ca-core` §9) do not apply to a watchlist page; an idea
for one name goes in that name's deep dive.

## The two kinds of run

| Run | When | Gates | Billed calls |
|---|---|---|---|
| **Setup** | a new list, a name added, a dataset or control changed | all four, in full | the history, at three grains (below) |
| **Repeat** | "run my watchlist" on an unchanged list | one line: the planned pulls | the newest 8 weeks, the newest 2 complete months, and the month to date (re-pulled each run, so late data is replaced) |

Repeat runs are **attended** in v1: the person starts each one and confirms the one-line pull list. A
change of any kind (a name, a dataset, a control) is a setup run for that name.

## The watchlist folder

A watchlist is **one folder** that carries everything the next run needs, so any later session can refresh
it from "run my <name> watchlist". Create it at setup, where the person keeps their files (default
`Carbon Arc/watchlists/<slug>/` in their home or project folder; ask once if unclear), and tell them where it is:

```
watchlist.json            the list: names, controls, lags, events, artifact URL; no pull dates
data/week/ month/ day/    one CSV per insight, grain and run: <run date>_<insight>_<grain>.csv
pulls/<run date>.json     each run's planned calls (written by plan)
snapshots/<run date>.json each run's newest weeks, for the revision log
<slug>-watchlist.html     the page
```

The pull list is never written out by hand. `build_watchlist.py plan` derives it from `watchlist.json` and
what is already in `data/`: full history for anything new (setup), else the re-pull windows above. Every
window is aligned to its grain and sized to about 100 rows. Names that need the same window of the same
insight share a call up to that size (a weekly re-pull carries about five names a call), so a weekly refresh
makes a few calls per insight and grain, not one per name. The MCP's rate limit on data pulls
(`framework_to_insight`: 12 at once, then 120 an hour, shared by everyone in the organization) is what sets
how long a run takes; `plan` prints the estimate. Lookups (`search_entities`, `get_insights_from_entity`) have
their own, far higher limits and never bind at watchlist sizes. Within a grain folder, files are read in name
order and a later file replaces an earlier one for the same date, so each re-pull simply supersedes.

## Setup run

**Suggest a smaller first list, once.** A first build pulls about three years of history: roughly 10 pulls
for each name and each control category, plus about 5 more per name for monthly context such as foot traffic
or ads. One hour holds about 130 pulls. So when a **new** list has more than **8 names** (more than **5** with
monthly context), suggest once, before any billed call, starting with the 8 (or 5) they most want to watch
and adding the rest later, in plain words: *"The first build pulls three years of history, so 8 names builds
in under an hour; each name added later costs only its own history."* If they want the whole list, go
ahead: a longer list takes longer to build, never fails, and the weekly refresh stays under an hour even at
30 names. Never drop a name they asked for. Names added to an existing list get no suggestion, and a list
under the threshold gets no word about its size. The exact
count and time come from `plan` at Gate 2.

1. **Resolve every name** with `search_entities` (free). Which node a name is read on follows the reader:
   - **Corporate list:** the **brand node**, not the ticker, when the ticker carries other brands; the
     feasibility probe shows it (one pilot ticker carried 41% more spend than its brand).
   - **Investor list:** the **ticker roll-up**, resolved on the symbol, since that is the company that
     reports. Probe the ticker and its brands together and show at Gate 1 the roll-up against the sum of
     its brands and each brand's share of panel spend (`equity-panel.md`): the row's YoY is weighted by
     panel spend, not by reported revenue. Rows are company totals, so a control is the category of the
     ticker's main format. List a multi-brand ticker's brands in its `brands`: the builder pulls and reads
     each like the ticker (same control, metrics and grains), and the expanded row gets a brand picker that
     redraws the same cards for the brand picked, with its contribution in points to the ticker's YoY on the
     spend and transactions cards. A brand never changes the row's status. Brands too small to read are left
     out; the ticker still carries them.
   - Ids are unique only within a representation: a ticker and a category can share one. The builder
     refuses a name and a control with the same id; give the control a list-local id in `carc_ids`.
2. **Build each name's data map** (`setup-brand.md`). The sales row is probed before Gate 1 with the
   standard feasibility probe, all names in one call. Names on different datasets are fine; the page never
   ranks one against another.
3. **Pick each name's control.** σ for the sales metric measures the name against a control, so a move that
   hit the whole category does not flag every name in it.
   - **Default: the name's Carbon Arc category** (`search_entities` with `category`, free), the narrowest
     one that fits its format, confirmed on the same dataset (`discover_frameworks`). Where the format has
     no category (a restaurant pilot found none for family dining), use the nearest broader one and say so
     at Gate 1.
   - **A brand basket only where the category breaks.** Card categories can break: a step in the
     category's YoY that reverses a year later (`carbonarc-mcp/references/datasets/card-panel.md`, traps 4 and 5). The builder flags
     a suspected break at Gate 3. If it is confirmed, replace that category with a basket of **at least 6
     national brands** in the same format, each resolved and confirmed on the same dataset. The builder
     refuses a smaller basket.
   - **A peers control where the category cannot serve and the list itself can.** When a category is too
     small to be a control (the builder prints `CATEGORY TOO SMALL?` at Gate 3: its level is below a name it
     controls) or does not hold the list's format, and the list has **at least 7 names in that format**,
     read each of them against the others: tag them with one `group` and give them
     `{"peers": "<group>", "label": "<what they are, plural>"}`. Each name leaves itself out, so 6 or more
     remain; the builder refuses fewer. Peers are read from the names' own pulls: no extra calls, no
     list-local ids. Say at Gate 1 why the category could not serve. *(Coffee pilot: the coffee
     category was about a tenth of the largest chain's spend and tripled over two years.)*
   - **How a basket or peers control combines its brands** (`aggregate`). **Peers default to `median`**: the
     median of the members' own YoYs, so each brand counts once and the largest one does not set every
     other name's baseline (coffee pilot: on summed spend one chain was most of the control,
     its own moves flagged up to 4 other names at once in 15 weeks of a year, and the median removed every
     one). A basket standing in for a broken category stays `sum` (its default), so it reads like the
     category it replaces; set `median` on a basket only for the same reason as peers.
   - A name with no fair control (common on marketplace datasets) is read against its own history, and the
     list's `sigmaDefinition` says which names are.
4. **Gate 1**: names, nodes, data map per name, controls, grain, what is absent.
5. **Gate 2: the standing pull list**, at three grains, for every name and every control. Each grain is
   pulled at that grain; never build one from another (weeks summed into "months" give some months five
   weeks and some four, and the wrong days at the edges).

   | Grain | What it feeds | Window |
   |---|---|---|
   | **week** (`date_resolution: "week"`) | the headline value, its σ, the trend, the Weekly view | from at least two and a half years back (the two-year check needs 104 weeks plus a year of range) to the newest week. Windows **start on a Saturday and end on a Friday**: card weeks run Saturday–Friday, and a window that cuts one returns a partial week under the full week's date |
   | **month** (`date_resolution: "month"`) | the Monthly view's year overlay; monthly context metrics | from three years back (11 months shown, against the same months one and two years earlier) to the newest month. Windows start on the 1st and end on a month end |
   | **day** (`date_resolution: "day"`) | the Monthly view's month to date | this month from the 1st to today, and the same weekdays 364 days earlier |

   **Datasets differ** (beauty pilot: card weeks end Friday, marketplace weeks Saturday; a
   marketplace's category revenue is its own insight; a marketplace may have no daily grain). Before the
   plan, the **series probe** pulls a few weeks of each weekly dataset to read which weekday its weeks end
   on; record it in `week_end`. A control read from another insight goes in the metric's source as
   `control_insight`; an insight without a grain gets `grains`. Each column reads to its own fill date.
   Run `python3 scripts/build_watchlist.py plan watchlist.json` and show its summary as the pull list,
   with its last line's call count and time at the rate limit; it
   sizes every call to about 100 rows (`references/pull-sizing.md`), packing names that share a window into one
   call, and writes `pulls/<run date>.json`.
   Gate 2 lists pulls only: events come after the data (step 9).
6. **Pull**: make each planned call with `framework_to_insight`, passing its `args` unchanged, save the
   response text to a file, then `python3 scripts/build_watchlist.py save pulls/<run date>.json <index>
   <response file>`. `save` parses the table, refuses a prose summary (split the call, its names first and
   then its window, and re-pull), checks every date is inside the window and every week a Friday, files each
   row under its name by the row's entity ID (a call for several names without that column is refused), and
   appends to the call's CSV. It prints `NO ROWS` for a name that came back empty from a shared call: re-pull
   that name alone before reading it as missing. Never retype a number. Calls run in parallel through subagents, each given a slice of indexes.
   **A subagent often cannot save a response mechanically** (the result is not written to a file, and it may not
   read its own transcript), so it writes the table out by hand, and `save`'s parse and window checks do not catch
   a mistyped value. Ask each subagent to say how every file was written. Before Gate 3, check every hand-written
   file: its rows against the same rows in the previous pull (the revision log does this on a repeat run; a revision
   of more than 10% on a large row needs a reason, such as late fill or a restatement shared by the whole name), and
   one total against a series saved another way (a month's weekly rows against the monthly pull).
7. **Gate 3**: coverage per name, **category breaks** and **fill**.
   - **Fill comes from `data_library`, per dataset.** Read each dataset's tearsheet `lag` (free; e.g. card
     `T + 3 Days`, foot traffic `T + 5 Days`) and record it in the config as `{"lag_days": N}`, with the
     run date as `as_of`. The builder sets each fill date to the newest date pulled, no later than the run
     date less the lag. Never set a dataset's fill from another dataset's lag, and never from judgment: a
     hand-set date needs the person's say-so at this gate.
   - The builder prints `CATEGORY BREAK?` for any category whose YoY ran apart for a year. Look at it; if it
     is a break, swap that category for a 6+ brand basket (a short second pull list).
   - It prints `CATEGORY TOO SMALL?` for a category whose last 12 months are below a name it controls. A
     category smaller than one of its own members is not that member's market; use a peers control (step 3)
     or a basket.
   - It prints `NAME BREAK?` for a name whose own level steps 3x or more between two 8-week blocks, or whose
     online share of spend collapses or appears from almost nothing. That is a change in how the panel sees
     the name, not demand, and its YoY and σ are wrong for the year after. Confirm it, then move the name to
     `excluded` with the reason (the page lists it) until a year has passed, or keep it and say why.
     *(Coffee pilot: one chain's spend stepped up about 40x in one month; another's online spend dropped out
     of the panel.)*
   - It prints `FILL WARNING` when most controls' YoY (two-thirds or more) drops together in the newest weeks, and puts it on the page as a
     Data note above the table (`meta.warning`). **A warning, not an override**: a shared dip can be data still arriving or
     a real industry move (pilot: every restaurant control stepped down 6–12 points from the same
     Saturday, and one snapshot could not tell which). The next run's revision log settles it.
   - **Context data that moves in step across unrelated names** is the panel, not demand (beauty pilot:
     in-store receipts fell 25–34% for three brands together). Drop the column or read it against its own
     category; never show it as each name's YoY.
   - A name with **no rows** on an insight (one pilot name had no ad data), confirmed by a call of its own
     after a shared call's `NO ROWS`, goes in the config's `absent`
     list as `"insight:entity"`, so later runs stop re-pulling its history; `plan` prints what it skips.
   - The fill date drives both views: the Weekly view stops at the last Friday on or before it; the month
     to date runs from the 1st to the fill date itself.
8. **Calibrate the flag lines**: `python3 scripts/build_watchlist.py calibrate watchlist.json`. It scores every
   flaggable weekly metric of every name at each of the last 52 weekly cutoffs, the same way the row is
   scored, and sets the **flag line** where 5% of those readings fall beyond it and the **edging line** where
   10% do (rounded to 0.1σ; never below ±2.0σ and ±1.5σ). Fewer than 400 readings keeps ±2.0σ and ±1.5σ, and
   says so. It writes the lines, the weeks they come from, the reading count and the share beyond each line to
   the config's `calibration`, and the page states them. **Never set the lines by hand, and never calibrate on
   a weekly run**: lines that move every week absorb the very swings the page is there to show. Why per list:
   σ on a gap that drifts, read through overlapping 4-week windows, runs wider than its
   label, by an amount that depends on the list (coffee pilot: 16% of a year's readings sat beyond ±2.0σ, and
   its own 95th percentile was ±2.7σ). One pair of lines per list: per metric they came out nearly the same,
   and per name a year holds too few independent readings.
9. **Events, from the data** (free). Events explain moves the page shows; they are never collected up front
   and offered for approval before any data exists. Run `build` once to get its log, then search the web
   (`ca-events` for the method; a price move, a launch, a rebrand, a closure wave, a promotion) only:
   - for each **flagged or edging** name, around the week its run beyond the normal range began (the Why
     it's flagged view marks it);
   - for a clear step or spike on any name's charts that the row's σ does not cover (a jump on last year's
     line).
   Record each as `{"entity": id, "date": "YYYY-MM-DD", "label": "…"}`. A calendar event that moves every name
   on one dataset (a marketplace's sale days) is `"entity": "all"` with `"metrics": [key]`, so it marks that
   column only. A move with no event found gets no marker.
   **The builder keeps a marker only where the series moves at its date**: one reading of the change across
   the date (the 4 weeks starting in the event's week against the 4 weeks before, as a z against the same
   changes over the year before), past the list's flag line. A named event is tested on the row's scored
   series (its gap to the control); an `"all"` event on the name's own YoY, since it moves the control too.
   Every other event is logged `EVENT DROPPED` with its z, or as `not enough history` when the pulls cannot
   score it (events more than about 22 months back, so the two-years-ago lines rarely carry one). Never add
   an event to fill a chart, and never re-date one to make it pass.
10. **Gate 4**: the calibrated lines and the share of readings beyond each; the builder's log (each flagged
   name's z, its two-year z, for a summed basket its drop-one range, for a median control its rank); the
   events kept and dropped (`EVENT KEPT` / `EVENT DROPPED` lines); and the notes it wrote. Approve, then build.
11. **Build**: `python3 scripts/build_watchlist.py build watchlist.json`, then publish (below) and save
   the artifact URL in `watchlist.json` as `artifact_url`.

## Repeat run

1. **Find the folder** (ask where it is if the session doesn't know) and read `watchlist.json`.
2. Set `as_of` to today and run `plan`. Show its summary as one line (calls by grain and the windows) and
   pull on a yes, exactly as at setup step 6.
3. **Events**: `build` once for its log, then search for dated events only around this week's flagged and
   edging names' moves (setup step 9), and add any to `events`. The builder draws only those the series
   shows; say in chat which were dropped.
4. `build`, then update the artifact at `artifact_url` (never a new one, so the link stays the same).
   `build` uses the saved lines and never changes them. It prints `CALIBRATION:` when the names, controls or
   flaggable metrics have changed since the lines were set (recalibrate, as at setup step 8, and show the new
   lines before building), and once the lines are 13 weeks old, with the share of readings since then beyond
   the flag line (about 5% is expected). Pass the reminder on in chat; recalibrate on a yes.
5. Report in chat. Name the flagged names with a deep dive ready, one line each (the metric, its σ, when the
   move began), and offer to start one; on a yes, start it as a new run from that row's `deepDive.prompt`
   (`build ... --json <file>` writes it; the builder also logs `DEEP DIVE` per flagged name). One report at a
   time: each is a run of its own, with its own gates. The builder writes `snapshots/<run date>.json` and compares the newest weeks with the
   latest **earlier** snapshot, so a rebuild in the same week still sees last week's values. Values that
   rose since last week were still arriving, so the log measures each dataset's real fill lag over time. Say in chat, first, anything that changed since last
week, then any revision bigger than 1%; if revisions keep exceeding the tearsheet lag, raise it with the
data team rather than quietly widening the lag.

## How the page reads (the builder owns the arithmetic)

`scripts/build_watchlist.py` computes every number; never compute them by hand.

- **Value**: 4-week YoY ending at the weekly cutoff (weekly metrics) or the latest complete month's YoY
  (monthly context metrics).
- **σ (z)**: for a metric read against a control (category, basket or peers), the gap (name YoY minus control
  YoY) against that gap's mean and sd over the prior 52 weeks; otherwise the name's own YoY against its own
  prior 52 weeks. **Every sales metric is read against the same control** (apples to
  apples): spend vs the control's spend, transactions vs its transactions, ticket vs its ticket (its spend
  ÷ its transactions). So the control is pulled for every sales insight the list shows, at every grain.
  Own history is the fallback only for a name with no fair control; the page then says a dip every name
  shares can flag it.
- **Why it's flagged**, above the cards in the Weekly view: per flagged metric,
  the name's YoY against its control's as two lines, then the gap the σ is measured on (or the name's own YoY,
  for a name with no control) as 30 weekly bars with the normal range shaded and a dashed line where the
  current run outside it began. It answers "where did this flag come from?", which the overlays cannot when
  the control moved and the name did not. The builder writes it. The
  Monthly view draws the same cards on 18 calendar months, with a monthly σ against the 12 months before the
  latest; it can differ from the row's weekly σ, and the page says so.
- **An open row shows one thing first**: a flagged row opens on one title line and the Why it's flagged cards; the year overlays below sit behind
  a "Show levels against one and two years earlier" button, closed by default. A row with no Why it's flagged
  view shows its overlays straight away.
- **Weekly view: a year overlay too**, the same form as the Monthly view: the last 13 weeks as
  three lines of rolling 4-week totals (Current, 1Y ago, 2Y ago). The last point of Current against the last
  point of 1Y ago is the row's value, so a YoY that is really last year's spike is visible as the 1Y ago line
  jumping. Under the chart: the row's σ, the gap to the control on one and two years.
- **Monthly view: a year overlay**, to answer "is it performing poorly just off a strong comp?" The
  last 11 complete calendar months as three lines of levels, this year against the same months one and two
  years earlier, so a weak or strong year ago is visible as last year's line dipping or spiking. The
  card's headline is the latest month's YoY with its Y/2Y; under the chart, the gap to the control on one
  and two years and the month to date's YoY (to the fill date, vs the same weekdays 364 days earlier; 13
  days never share a scale with full months, so it stays off the lines). Dated events (setup step 9) are
  rings on the line whose year carries them, drawn only where the series moves at them. Each metric sets `levelFormat` (`money`, `count`, `price`).
  It has no σ of its own; the row's σ is the weekly one. Levels are panel dollars or counts, which drift
  with the panel, so the lines are for shape and comparison, never a size claim.
  `meta.rangeLabel` is `vs normal` and `sigmaDefinition` says which metrics use which.
- **Context metrics** (foot traffic per location, ad count) are shown, never flagged. Foot traffic is read
  per location only (`datasets/foot-traffic.md`).
- **Checks the builder runs**, writing a row note only when one changes how the row reads:
  - *Lapping a weak or strong year*: a flagged or edging metric whose two-year change is inside its range.
  - *One brand driving a basket* (summed baskets only): dropping one brand moves the row across a line.
  - *Rank among peers* (median controls): the name's place among its members on 4-week YoY, and their median.
    Dropping one brand barely moves a median, so a median control gets the rank instead of the drop-one note.
  - *Category break*: a category control whose YoY stepped and stepped back a year later (Gate 3).
  - *Saturday–Friday weeks*: it refuses non-Friday week dates.
  - *Fill*: it refuses a dataset without a lag or date; it warns, in a Data note above the table, when most controls (two-thirds or more) dip together.
- **Flag and edging lines** are the list's calibrated lines (setup step 8); the page's line chips offer the
  flag line and one step either side. A list with no calibration uses ±2.0σ and ±1.5σ. The page **names both
  lines with their values wherever a band or count depends on one**: the Edging status, the
  tinted cells and the gray dashed rule use the edging line; the Flag status, the filled cells, the red dashed rule
  and the Why it's flagged bands use the flag line. Unnamed, "±2.3σ" on the button
  and "±1.9σ" in a section header read as numbers that do not reconcile.
- **One list, built to scan**: one
  list sorted by largest σ, a status pill per row (Flag ↓/↑, Edging ↓/↑, Normal) naming the metric that set it,
  every metric cell showing its value and σ (filled past the flag line, tinted past the edging line), dashed
  rules where the list crosses each line, and a Read column carrying the row note. Every row starts closed. The
  flag-line chips sit in the footer. Nothing on the page singles out the reader's own brand.
- **Compare, above the list**: one chart of every name's YoY on one axis, with the
  list's median dotted, so a reader can set names against each other instead of one row at a time. It opens on
  the five names at the top of the list (largest σ) and holds up to five lines, each its own color; every name
  is treated alike (no line for the reader's own brand). It reads the series the builder already writes for
  Why it's flagged, so nothing new is pulled. Set `compare` in `watchlist.json` only to open on other names or
  hide it. Its axis fits the data, pinning only one-off spikes. A **Share of set** switch draws
  each name's share of the list's combined spend or transactions over the last 52 weeks and 36 months, from levels
  the builder writes out of the pulls the page already makes (`row.levels`). It is share of the names on the list,
  never market share; say so if a reader treats it as one.
- **Title and subtitle**: `meta.title` is a short list name, written by you from the list,
  never "<brand> and competitive set" (too presentational for a monitor): e.g. "Athletic apparel watchlist",
  "Coffee watchlist", "GLP-1 drug watchlist". Name the space the list covers, not the reader's company; "Retail
  watchlist" only when the list really spans retail. `meta.subtitle` is the period only ("4 weeks to {cut} vs a
  year earlier"): no name count and no data date (the page prints "Data to <fill>" itself). No `eyebrow`.
- **What stays on screen**: the list, the Data note, the flag-line chips, the shading key, and the
  source line. The σ definition, `meta.note` (controls not used, method changes, excluded names, how the lines
  were set) and the full source go in a Sources & methods section at the bottom, closed by default. A sentence
  goes in the Data note only if a reader would misread this week's flags without it.
- **Deep dive**: every open row ends in one block that hands the name to a
  full report as a new run: `company-insights-report`, or `company-earnings-preview` for a ticker on an
  investor list (`deep_dive` on a name overrides). Never a single module: a reader who wants to dig in wants the
  whole read, anchored on what made them look. A flagged row's report is anchored on its **inflection**,
  which the builder dates off the row's own weekly σ series: when the flagged metric with the largest σ crossed
  the flag line, when the move began (the last week before that under 1σ), and the weeks to search for the
  events behind it, from 27 days before the week it began (each week is a 4-week window) to the cutoff, **and
  the same weeks a year earlier** (a YoY move can come from last year's comparison). Events already in `events`
  that fall there are listed. The prompt asks the report to start from those events and read the rest around
  them, and carries the list's competitors, the control, the two-year note and the Data note. It also says how
  much of the move is the control: from the week the move began, the name's own YoY change against the
  control's (`composition`), in one of three cases (they moved apart, the same way, or the control by more), and
  whether the report should test the set as well as the name. A normal row's
  deep dive has no anchor. The page copies the prompt; it cannot start a run.
- **One note per row**: the one about the row's biggest move, a lapped year before a one-brand dependency or a rank.
  The builder logs the others.
- **Your own notes, where they earn it**: the builder's checks are a floor, not a rule about
  which rows may carry a note. After a build, read the log and the page; when a reader would misread a row
  without a line, add one as `note` on that name in `watchlist.json`: an edging row with a clear reason in the
  data, or a large move the σ doesn't flag (e.g. "Not flagged, but the spend gap fell 60 pts in 13 weeks": a
  wide normal range can hide a steady slide). Only what the data shows, one short line, no causes it can't
  support. A `watchlist.json` note carries into every later run, so re-read it each run and remove it once it
  no longer holds. Notes and statuses use the σ the page shows (one decimal).
- A note never changes a row's status. The reader sees the flag and the reason together.

## Publishing

The page is a file the person keeps and re-opens weekly. Fill only the template's data block (the builder
does this). Set `meta.illustrative` to `false`. Publish as an Artifact on first build, save its URL in `watchlist.json` (`artifact_url`), and update that
artifact on every repeat run, so the link stays the same week to week.

## Config

`watchlist.json` in the list's folder (`references/example-config.json` is a worked example, with
placeholder names and ids): `as_of` (the run date); `files`, a folder per grain (`week`, `month`, `day`);
`snapshots` (a folder); `page` (the output file); `artifact_url`; `fill`, per insight id,
`{"lag_days": N}` from its tearsheet (or a date set by hand at Gate 3); `absent` (insight:entity pairs with
no rows); `week_end` per weekly insight (weekday its weeks end on, Mon=0; default 4, Friday); `grains`
per insight where it lacks one; a metric source's `control_insight` (or `control_ratio`, two insights, for a ratio such as price per item whose control is the category's revenue ÷ items on another insight); `aggregate` per insight where it is not `sum` (a store count is `mean`); `brands` per name (investor lists: `[{"id", "name"}]`, pulled at every grain like the names, shown through the row's brand picker; set each brand's representation); `carc_ids` (a list-local id mapped to its real Carbon Arc id, where a name and a control share one); `representations` where
an entity is not a `service` (categories are inferred); `rows_per_period` per insight where a period returns
more than one row (card splits Online and Physical: 2, the default for 626/627); metrics
with their source insight (or a ratio of two) and `z` basis (`basket` = vs the control, or `own`);
`controls` (`{"category": id}`, `{"basket": [6+ ids]}` or `{"peers": "<group>", "label": "..."}`, with an
optional `aggregate` of `sum` or `median`: peers default to `median`, baskets to `sum`; a peers control also
takes `exclude_self`, default true); `group` per name, for a peers control; `calibration` (written by
`calibrate`, never by hand: `flag`, `edge`, `from`, `to`, `readings`, `share_beyond_flag`,
`share_beyond_edge`, `calibrated_on`, `note` when the defaults were kept, and `list`, what it was calibrated
on); `reader` (`corporate` or `investor`; an investor list sends tickers to the earnings preview); `own` (a
corporate reader's company, named in each deep dive's prompt); `deep_dive` per name (overrides which report
its row hands to: `company-insights-report` or `company-earnings-preview`); `excluded` (`[{"name", "reason"}]`, listed on the page); `compare` (optional: `{"defaults": [up to 5 names on the list]}` for the Compare chart's opening names, else the five largest σ; `{"show": false}` hides it); `events` (dated, per name, for the overlay's
markers); names, column groups, trend and tail columns.
The template is the one shipped with this plugin unless `template` names another. The list's state (names,
data map, controls, lags, events) lives in the same file; the pull list is derived from it each run. Meta text
may use `{cut}` (the weekly cutoff) and `{fill}` (the lead dataset's fill date), filled in at build.
