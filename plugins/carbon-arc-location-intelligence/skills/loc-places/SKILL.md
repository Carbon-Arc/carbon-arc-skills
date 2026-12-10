---
name: loc-places
description: "Use this skill when someone wants to know whether people are coming to the places in a metro area: visits to its hotels, restaurants, stores and attractions against comparable metro areas, which shopping districts in the core city draw the most visits, and how long a slump after a shock such as a storm lasted. It reads foot traffic as visits per location, which also sees visitors, and tests it against a published local figure such as lodging tax before it says anything about the size of a slump. It does not read spending: for what residents spend, use loc-residents. For a full report on a metro area, use location-report; on a venue, venue-report."
metadata:
  author: Carbon Arc
  version: '0.5.0'
---

# Places: are people coming, and how long did a slump last?

Invoke **`ca-core`** first and follow it throughout. The subject is a **place**, so the setup is
**`ca-core/references/setup-location.md`**, with **`ca-core/references/instruments/metro-instruments.md`**.
Read both, and `carbonarc-mcp`'s `references/datasets/foot-traffic.md`, before pulling. This file is
the run order.

---

## What it answers

1. **Are visits to the area's locations moving with comparable metro areas**, ahead, or behind?
2. **For a shock: when did visits drop, and how many months until they were back** inside their normal
   range?
3. **Which kinds of place recovered first** (lodging, restaurants, retail), where each passes its checks.
4. **Trend run: is the place getting more or fewer visits per location than comparable metro areas**, kind
   of place by kind of place?
5. **Districts: within the core city, which ZIP codes draw the most visits per location**, and which are
   gaining.

## The one rule of this module

**Foot traffic is shown only as visits per location.** Visits are divided by the store count from the
same pull family; raw visits never appear. **In an event run** the series reads timing until it passes the
external level check: a size claim ("visits fell 12%") needs a published figure for the same place and
months that the series matches (`setup-location.md`, "The external level check"). **A venue run keeps
this rule** with the check in `setup-venue.md`. **In a place report's trend run** the
read is a comparison: each metro area's change in visits per location against the others' and the US,
on the same panel and window. It ranks; it never states how many visits a place gets.

## Before anything

- **Have the setup**: the metro area, the comparison metro areas, the kind of run, the event dates, and the
  published local figures retrieved for the external level check.
- **Re-survey live**: foot traffic is reached through a category entity filtered by `cbsa_name`, not the
  metro-area node. Confirm with one returned row per category before promising a tab
  (`metro-instruments.md`).
- **For a venue run** (`venue-report`), the place is the venue's ZIP and each comparison venue's ZIP, and
  the setup is `setup-venue.md` with `instruments/venue-instruments.md`: the route is the ZIP node, and the
  comparisons are the venue groups, not metro areas. Floors and checks apply unchanged.

## Run order

Steps 1 to 5 are the event run, and **every venue run** (event or trend, at the venue's ZIP, unchanged).
A place report's trend run takes steps T1 to T4 instead; the districts step (D) runs in either kind of
place run, as the report's default for a large core city or when the reader asks where in the core people
go.

**1. Series probe**: visits (45862, `sum`) for each candidate category, subject only, a few recent months.
A category with no rows for the subject is dropped and named.

**2. Visits and store count** (45863, `mean`) for each surviving category, every metro area, monthly, two
metro areas per pull.

**3. Visits per location**, then the gap to comparable metro areas and its normal range
(`setup-location.md`).

**4. The external level check** (event run): the published local figures beside visits per location for the same
months, in a table, **with the correlation of the two year-over-year series by quarter**. Record the
verdict: size and timing, timing only, or drop.

**5. How long**: for an event run, the months from the event until the gap is back inside its normal range,
counted month by month (a month back inside the range in the middle of a run is said, not hidden).

**If the check fails on direction, the tab is built from the published figures instead**, as Census
permits replace permit records in `loc-big-ticket`: the tourism authority's monthly counts (visitors, room
nights, air passengers, gaming or lodging tax), and BLS leisure and hospitality jobs for the subject and
every comparison metro area. Every chart is marked as public data. The failed check goes on the method
page as a table, never in the tab. *(On the visitor-economy pilot, visits per hotel location fell 4% to 5%
in a year when visitors rose 3% to 4%, and visits per casino location rose while visitors fell 8% to 9%;
the tab was built from the published counts and jobs.)*

**T1. Starting categories and the floor.** Start from the kinds of place the question is about. (On the
large-metro pilot: restaurants, hotels and lodging, apparel stores and fitness centers, with coffee
chains, general merchandise and movie theaters probed and found thin.) The series probe returns the store
count: **a category with fewer than
about 100 tracked locations in the subject is too thin to rank** and is named as left out.

**T2. One call per category for every place.** The category entity with `cbsa_name` listing the subject
and every comparison metro area, `location_resolution: "cbsa"`, quarterly over the latest eight complete
quarters, returns one row per metro area. **Count the metro areas in every response**: a list can come back
a place short with no error. Add the US from the same category entity at `location_resolution: "us"`.
Visits (45862, `sum`) and store count (45863, `mean`) for each.

**T3. The ranking.** Visits per location over the latest four quarters against the prior four, per metro
area, per category. Four against four removes the season.

**T4. Read the ranking, not the level.** Where the subject sits among the comparison metro areas in each
kind of place, and where it sits against the US. A category where every place moved the same way says
something about the category, not the subject.

**D. Districts**, inside the core city (the city the reader names, or the metro area's principal city):

1. **The ZIP list**: `ontology` ("What zip codes are in <city>?") or `search_entities` with the `zip`
   representation. Leave out single-building, post-office-box and unpopulated ZIPs. Keep it under 100.
2. **Pull the ZIP entities directly**, visits and store count, `location_resolution: "zip"`, quarterly
   over the latest eight complete quarters, about eight ZIPs per call. Foot traffic at a ZIP is located
   at the store, unlike card at a ZIP, which is the cardholder's home. ZIP totals only: there is no
   category cut at this grain.
3. **The floor**: a ZIP with fewer than about 20 tracked locations is shown but left out of the ranking.
   A ZIP that returns no rows is named.
4. **The index**: each ZIP's visits per location over the latest four quarters, indexed to the average
   across the ZIPs read (= 100). **The change**: latest four quarters against the prior four, never one
   quarter against the one before (seasonality is not fully removed at ZIP grain).
5. **No map by default.** The MCP returns no coordinates, placement is never from memory, and this
   module downloads nothing from outside Carbon Arc (no Census or other public geography file, and
   never an offer to fetch one). The ranked table is the districts view. Draw a tile map only when the
   reader supplies each ZIP's placement themselves (a coordinate file or a layout); then snap each ZIP to
   the free grid cell nearest its scaled point, placing the most crowded ZIPs first.
6. **Labels**: a neighborhood name for each ZIP only where a public source gives one, marked as
   approximate; otherwise the ZIP code alone.

## Gates that bite here

**Store count with every visit figure.** **Normal range first.** **The external level check before any
size claim.** **The store count is not a closure count**: the location list dropped a chain's mass
closure, but whether it drops a single closure promptly is untested, so a "no change in locations"
reading is never evidence that nothing closed (`carbonarc-mcp` `references/datasets/foot-traffic.md`).

## What this module will not say

- **Not spending**, and not "the local economy". Visits are visits.
- **Not size, until the external level check passes.**
- **Not that a place closed or reopened** from the store count.

## The evidence

The defaults for this tab (from the place pilots); another form may serve better (`carbon-arc-report-v2`,
"Beyond the default kit").

**Trend run:**

1. **Small multiples, one panel per kind of place**: change in visits per location, latest four quarters
   against the prior four, every metro area as a ranked bar, the subject and the US highlighted, the
   comparison metro areas in gray.
2. **Districts**: the full ranked table (ZIP, neighborhood, index, change, tracked locations), with the
   index as a bar in each row. Every ZIP in the ranking is in the table; no inner scroll that hides
   rows. A schematic tile map sits beside it only when the reader supplied the ZIP placement (step D5).

**Event run:**

1. **The monthly gap in visits per location**, one line per kind of place (two or three), zero line, event
   marked, normal ranges in the subcaption.
2. **The external level check** as a table: period, published figure, published change, visits per
   location.
3. KPI tiles: the worst month, the months below the normal range, the location count over the window.

## If this module is run on its own

- **Phase 1a not done** → the place, the event and its dates, the comparison metro areas, and the
  published local figures (lodging tax, hotel occupancy, sales tax) for the external level check.
- **Before writing the tab's copy, run Phase 1b**: each claim against the one published figure it is
  exposed to.

## Output

Standalone: a Brief, not a tab (`ca-core` §8). Inside the report: this tab only. Run `verify_report.py`
and `verify_build.py` before shipping.
