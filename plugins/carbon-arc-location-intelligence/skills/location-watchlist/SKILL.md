---
name: location-watchlist
description: "Use this skill when someone wants to keep an eye on a metro area's consumer week to week: set up a watchlist of spending categories (groceries, restaurants, general merchandise and others) for one metro area, re-run 'my watchlist', or ask which of a market's categories moved enough to need a closer look. It builds one page that flags the categories whose residents' card spending, transactions or ticket moved outside their normal range against US consumer spending. Not for a one-time read of how a market is doing: that is location-report. Not for watching a list of companies or brands: that is Carbon Arc Company Intelligence, a separate Carbon Arc plugin; if it is not installed, say in one line that it is a separate plugin they can add, and offer nothing from this plugin in its place."
metadata:
  author: Carbon Arc
  version: '0.6.0'
---

# Location watchlist

The orchestrator for a market watchlist: one metro area, a saved list of 5–10 spending categories, read
every week. A list of several metro areas is not covered yet: say so in one line, offer the watchlist on the
one they care about most, and make no call until they pick one. It answers one question per category: **did residents' spending in this category pull ahead of or fall
behind the US consumer's, more than usual?** It is a monitor, not a report: the page is
the template in `carbon-arc-report-v2/watchlist/`, and nothing else goes on it.

**Three steps, in this order, before anything else:**

1. Invoke **`ca-core`**, and follow it throughout.
2. Read **`ca-core/references/readers/real-estate-analyst.md`** and record `reader: real-estate-analyst` in
   `watchlist.json` (ca-core §1).
3. Read **`ca-core/references/setup-location.md`** ("Resolve the place", "Category reads and the brand
   basket") and **`ca-core/references/instruments/metro-instruments.md`** (the category route, the size floor,
   the response traps).
4. Read **`ca-core/references/watchlist-runs.md`**: the run mechanics every watchlist shares (the folder and
   the builder, grains, pull and save, fill, calibration, events, the repeat run, how the page reads,
   publishing, config). This file holds what is particular to a metro area's categories, and the order of the
   gates; where a step is shared it points there by section (§).

**Modules this watchlist runs:** none. The page hands no category to another report (No deep dive, below). Subject angles (`ca-core` §9) do not apply to a watchlist page.

**What a row is.** Each row is one Carbon Arc category read on residents' card spending (626 spend, 627
transactions, ticket as spend ÷ transactions) at the metro area, wherever residents spent it: never the
area's stores' sales, and every label says *residents*. Its control:

- **Spend, transactions and ticket: US card spending outside the list** (the US node's total less the list's
  categories in the US; the same insights; its ticket is its spend over its transactions). A category pulling ahead of the US wallet flags even when the whole
  country shares the move (a gas price spike), which a consumer-health list exists to show, and so does a move
  across all of the metro area's spending, which a metro list exists to show. Every row reads against the same
  series, no listed category is in it, and the metro area is about 1% of it, so one row's move cannot move
  another's benchmark: when gas jumps, gas flags and groceries does not.
  Ticket reads against the same benchmark so every metric is measured one way. That benchmark's ticket is a
  blend of everything outside the list, so a shift in that mix moves every row's ticket gap a little; read a
  ticket flag on one row as the category, and a ticket move on most rows as the benchmark first.
- **The end column, US gap: the same gap built in the US** (the US category against the same benchmark). A
  row whose US gap is close to its own moved with the country; one whose US gap is flat moved on its own (its
  own gap less the US gap is the metro area against the same category in the US).

Two things follow, and the page says both (`meta.note`). Adding or dropping a category changes every row's
benchmark, so the list recalibrates. And calendar shifts (Easter, back to school, tax refunds) that hit a
category harder than the wallet now flag; the US gap shows them as national. Two more are read before any
single row: **when most rows flag the same way, read it as the metro area first** (all of its spending moved,
or the panel's coverage of it did; the builder's `SHARED MOVE?` says when, `watchlist-runs.md` §4), and a US move in a category *off* the list
shows on every row, the other way. *(Comparison metro areas, median of 3–5, are an option a
reader can ask for, at about three times the setup pulls; choose them as `location-report` does.)*
*Rejected:* the other categories on the list as each other's control (different seasons and trends); the
same category in the US for ticket (Dec 15 2026: one benchmark for every metric); the same category in
the US for spend and transactions (a move the whole country shares cancels out of the gap, so
a national gas spike never flags); the metro area's own total less the list (Dec 15 2026, replaced the same day:
it cancels any move the whole metro area shares, which a metro list exists to show; kept as a total control
at the metro place for a list that wants it); the total less the row alone (gas is then inside groceries' benchmark, so a
gas spike puts groceries behind with its own YoY unchanged; kept as `"less": "row"` for a list whose categories
leave too little outside them).

## Runs and the folder

Two kinds of run, setup and repeat, in one folder per list, on the shared builder (`watchlist-runs.md` §1).
Set `"package": "location"` in `watchlist.json`; its defaults (§11 there) give the list the 1Y reading and the
page's Weekly / 1Y switch, one combined online and in-person row at every grain, weeks and months with no
month to date, and no deep dive.

## Setup run

1. **Resolve the place** to its metro-area node (`cbsa` representation) and the exact `cbsa_name` filter
   value (`get_filter_options` on 626, a category entity, `location_resolution: "cbsa"`; free), and the US
   node (`country`), which is the total. A city or county is read through its metro area; say which.
   Names use the 2020 delineation (`metro-instruments.md`).
2. **The categories.** Offer the **consumer-health preset**, never force it, by these category names:
   *Traditional Grocers*, *Discount Merchandise Retail*, *Quick Service Restaurant (QSR)*, *Gas Stations*,
   *Passenger Airlines*, *Apparel & Accessories Retail*, *Home Improvement Retail*, *Hotel & Lodging*. The
   analyst adds or drops any. Resolve each with `search_entities` (`category`, free), choosing for any other
   category the one that matches how residents spend (a store format) over a sector label; **never reuse an id from an
   example or an earlier list**, ids are resolved live every setup. 5–10 rows; a list over 10 gets one
   suggestion to start with the 8 they most want to watch (a first build is about 10 pulls a category, plus about 5 for the US total).
3. **Probe before Gate 1** (billed: one call for the categories together, and one each for those below that
   are pulled alone): 626 for the categories at the metro area, `date_resolution: "month"`, the last three complete months. It
   shows every category returns rows, sizes each against the **floor** (roughly $50K a month,
   `metro-instruments.md`; a category under it is named as too thin and left off), and shows where the data
   ends. **Count the categories in the response**: a multi-category call can drop some with no error, and
   Restaurants, Quick Service Restaurant, Hotel & Lodging and Restaurant Delivery drop every time; re-pull
   those alone and list them in `pull_alone` (with their US ids), so every later call pulls them on their own.
   **Probe the US total the same way** (billed, one call): the US node with the categories' US ids on 626, the
   same three months, one combined row per month. It is a control only if it is built like the US categories it
   is less: every category below it in every month, the categories together below it, each category's share of
   it believable (groceries a large share, no category near the whole), and **at least 30% of the total outside
   the list**: what is left is every row's benchmark, and a thin one is noise. A list that leaves too little
   drops a large category, or reads each row against the total less its US category (`"less": "row"`), saying
   that one row's national move then shows on the others. The shape that returns it: the US node as a
   `country` entity at `location_resolution: "us"`; set it in `representations`. If the total fails these checks,
   say so at Gate 1 and read every metric against the US category instead (`control` is the US category, the
   `national` field comes out, and the end column shows the US category's YoY). The probes hold only three
   months; `plan` backfills each series' history (`watchlist-runs.md` §1).
4. **Write `watchlist.json`** from `references/example-config.json`: `package: "location"`; `places` with the
   metro area (`cbsa`, its `cbsa_name`, a `label`) and the US (`us`); `place` the metro area; each category's
   US control as a **list-local id** in `entity_places` (`"US"`) and `carc_ids` (mapped to the same real id),
   since a row and its control are one Carbon Arc category at two places, and the US node the same way. The
   builder refuses two list ids for one real id at the same place. Controls: `"US total": {"total": <the US
   node's list id>}` with a `label` and `"less": "list"`; each category control as before. Each row:
   `"control": "US total"` and `"national": "<its US category>"` (the builder subtracts each row's US
   category from the US total, never the row); the US node's `representations` (`country`); and the tail
   `{"what": "national_gap", "total": "US total", "format": "text"}`.
5. **Gate 1**: the place and its filter value, the categories with the probe's monthly size, any left off
   and why, each US category's share of the US total from the probe and the share left outside the list, the
   control (US spending outside the list, for spend, transactions and ticket alike, with the US gap beside
   it), grain, and what the list cannot see: the area's stores' sales, visitors' spending, and any category
   outside the list.
6. **Gate 2: the standing pull list** (`watchlist-runs.md` §2). `python3 "$WL" plan watchlist.json`; show its
   summary with the call count and time at the rate limit (the 8-category preset with the US total is about 52
   calls, about 20 minutes). Card spend and transactions take 170 rows a call (`"rows_per_call": {"626": 170,
   "627": 170}`, tested Dec 2026); keep it unless a call comes back cut short, then lower it. A Location list
   pulls weeks and months only, with no month to date; a reader who wants "this month so far" on the Monthly
   card can have it with `"pull_grains": ["week", "month", "day"]`, at about half again the calls.
7. **Pull and save** (`watchlist-runs.md` §3). `save` refuses a row for another metro area than the call's
   filter; a category missing from a shared call (`NO ROWS`) is re-pulled alone and added to `pull_alone`.
8. **Gate 3**: run `build` once for its log: the checks every list runs (`watchlist-runs.md` §4), and these
   for a place:
   - **`TOTAL CHECK`** (a US category at or above the US total in a week, the categories together at or above it,
     or a category's share of it stepping 1.5x against a year earlier) means the total is not built like its
     rows: stop and re-probe it; never build on it. `TOTAL CHECK` also fires when spending outside the list is
     under 30% of the total (setup step 3). **`TOTAL SHARES`** lists each category's share of the total
     and the share outside the list: confirm they are believable. **`TOTAL BREAK?`** (the total's own YoY ran
     apart for a year) moves every row's gap; start the list after it (`drop_before`).
   - `CATEGORY BREAK?` (a row's own YoY ran apart for a year) and **`UNEQUAL BREAK?`** (the row's level against
     US spending outside the list stepped): a remap between categories, or a change in the panel's coverage
     of the metro area, moves the row and not its benchmark, so it reads as a move for a year; this check is
     required. Look at the known breaks first (`card-panel.md`: restaurants' in-person step, Aug 2024, which
     Quick Service Restaurant does not carry (checked Dec 2026); apparel, Q3 2024). A confirmed break is
     rebuilt as a brand basket (`loc-spending-mix` step 5, 6+ national chains, the same chains in the US) or
     moved to `excluded` with its month.
   - **`FILL WARNING`**: every row is read through the US total, so it alone decides the Data note. A late fill
     the metro area has and the US does not is not caught there: it shows as most rows dipping in the newest
     weeks, so when they do, check the metro area's newest weeks against the last run's snapshot before calling
     it a move.
   - **Online and in-person are never split**: every pull asks for one combined row (a Location list's default;
     a combined monthly row equals the split's sum, tested Dec 2026), so a Location list has no online-share
     break check. Never describe the split: the panel files some purchases under the wrong method (a grocery
     probe came back with online at about 2.4 times in person).
9. **Calibrate** (`watchlist-runs.md` §5). Adding or dropping a category changes every row's benchmark, so the
   list recalibrates.
10. **Events, from the data** (`watchlist-runs.md` §6): around each flagged or edging category's move, look
    for a storm, a plant closure or layoff, a major opening or closure, a tax or price change, a local calendar
    event.
11. **Gate 4** (`watchlist-runs.md` §7).
12. **Build**, publish (`watchlist-runs.md` §10), and save `artifact_url`.

## Repeat run

As in `watchlist-runs.md` §8. Offer no report on a flagged category (No deep dive, below).

## How the page reads, for a place

The page is as `watchlist-runs.md` §9 describes, with the 1Y switch on and the page opening on 1Y. What a
metro area's list adds:

- **Value and σ**: each category's 4-week YoY; σ is its gap to the YoY of US spending outside the list (for
  ticket, that spending's spend per transaction).
- **1Y and breaks**: `CATEGORY BREAK?` and `UNEQUAL BREAK?` dates that fall 52 to 104 weeks before the cut make
  that row's 1Y reading unreliable; add the one-line note.
- **US gap**: the same spend gap built in the US, in points, so a reader can tell a national move from the
  metro area's own.
- **Labels say *residents***: every row is what residents spent, wherever they spent it.
- **Share of set** is each category's share of the listed categories' spending for the metro area, never of all
  spending.
- **Title**: `meta.title` names the place, "<Metro> consumer watchlist"; the subtitle is the period only.

## No deep dive

A Location page ends each open row at its charts: a Location list's default `deep_dive_reports` is empty, so the
builder writes no deep dive and refuses `deep_dive` on a row; never set it. After a run, report the flags in chat
and offer no report on a flagged category; if the reader asks for one, that is a new request, routed as any
other.
