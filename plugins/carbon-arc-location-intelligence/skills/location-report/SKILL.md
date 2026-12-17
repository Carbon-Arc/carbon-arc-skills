---
name: location-report
description: "Use this skill when someone wants a report on a market's consumer and economic health: how a metro area's consumer is doing against comparable metro areas, even when they name a city or town rather than the metro area. It reads what residents spend and on what, whether they are trading down, visits to the area's stores, restaurants and hotels and which shopping districts in the core city draw the most, big purchases (vehicles, building permits) and pay at the area's small employers, and it can read a dated shock such as a hurricane, a plant closure or a major opening when asked. Use it for real estate, market research, economic development or tourism questions about a metro area, even if they only ask how their market is doing. Not for a company or brand's own performance: that is Carbon Arc Company Intelligence. Not for a venue's own ticket market or the blocks right around it: that is venue-report."
metadata:
  author: Carbon Arc
  version: '0.6.0'
---

# Market report

The orchestrator. Runs the location modules once each and assembles them into one report on a metro
area's consumer and economic health, for an analyst who judges markets for real estate.

**Three steps, in this order, before Phase 0 and before anything else:**

1. Invoke **`ca-core`**, and follow it throughout.
2. Read **`ca-core/references/readers/real-estate-analyst.md`** and record `reader: real-estate-analyst`
   (ca-core §1).
3. Read **`ca-core/references/setup-location.md`** and
   **`ca-core/references/instruments/metro-instruments.md`**, the subject setup.

**Modules this report runs:** `loc-residents` · `loc-spending-mix` · `loc-trade-down` · `loc-places` · `loc-big-ticket` · `loc-payroll`. Invoke no other module in this run, even one installed alongside: a module not on this list belongs to a different analysis type, and its method does not fit this report.

**Format: Light by default** (`carbon-arc-report-v2`, `light/FORMAT.md`): one scrolling page, a KPI
strip, numbered parts and sections, a Finding and a Read with care closing each section, Sources & method
at the end. Build the tabbed **Report** instead only when the reader asks for it. **Sections:** one part
per module that found something publishable, each with one to three numbered sections, plus any
subject-angle section Gate 1 approves (`ca-core` §9). Two to three charts per section. **Four honest parts
beat six padded ones.**

**The order of work.** This skill resolves the place, chooses the comparison metro areas, probes and runs
Gate 1. It writes **no pull rows itself**: every row in the Gate 2 pull list comes from a module, written
after that module was invoked (Phase 3).

---

## Before Phase 0: is this the right report?

- **The subject is a company, brand or store's own performance** → this package does not cover it. Say in
  client voice that Carbon Arc Company Intelligence does (`ca-core` §7). Run nothing.
- **The subject is a place** (a metro area, a city, a county, a region) → continue. A county or city is read
  through its metro area unless the reader insists; say which (`setup-location.md`, "Resolve the place").
- **The subject is a venue** (an arena, stadium, theater or convention center) → this is `venue-report`,
  not this report. Say so in one line and hand over; run nothing here.
- **The reader asks for one module directly** ("just residents' spending") → that module runs on its own
  and builds a Brief (`ca-core` §8).
- **The reader wants to keep watching categories week to week** ("set up a watchlist", "run my
  watchlist") → that is `location-watchlist`, not this report. Say so in one line and hand over.

## Phase 0: the place, the question, and whether an event is in it

1. **Get the frame in one message**, asking only for what the request did not give: the place, the
   question (how the market's consumer is doing, or a narrower one), and the core city for the districts
   read if it is not obvious.
2. **The kind of run is a trend run by default.** An event (a storm, a plant closure, an opening) is
   **optional**: read it only when the reader names one or asks for it. When Phase 1a surfaces a dated
   shock inside the window that would move the place, **offer it once at Gate 1** as an event read; the
   report ships without it if the reader declines. With an event, the event-run rules in
   `setup-location.md` apply to the series it touches (comparison metro areas outside its footprint, the
   normal range, the external level check before a size claim); the rest of the report stays a trend run.
3. **Resolve the place** to its metro-area node, and survey what attaches to it (`ontology`) and what
   reaches it through a category, brand, TV market or ZIP route (`metro-instruments.md`). Free calls only.
4. **Record the setup** per `ca-core` §2 and `setup-location.md`, in the conversation.

## Phase 1a: research, before any pull

Only these, every one web-verified with a source URL, nothing from training data:

1. **The place's counties**, from a public source, and **its TV market** (for vehicles).
2. **The comparison metro areas' basis**: the published ranking the question calls for
   (`setup-location.md`, "Choose comparable metro areas").
3. **Dated events across the five families** (`ca-core` §3), each with a predicted observable: shocks in
   the window that would move the place or a comparison metro area. These decide whether to offer an
   event read, and which comparison metro areas a shock would contaminate.
4. **For an event read only**: the event's dates and footprint from a public record, and the published
   local figures for the external level check (`setup-location.md`).
5. **An idea past the base case, only if one stands out** (`ca-core` §9): what this market has that its
   comparison metro areas do not (one dominant employer or attraction, a visitor season, a port), each
   tied to an insight the survey found attached.

**Phase 0 to Gate 1 is one stretch, with no stop in between** once the frame is in hand. "Approve each
step" means `gates: on`: the four gates, and nothing more.

## Phase 2: comparison metro areas, shown before anything is measured

Choose them by `setup-location.md`, "Choose comparable metro areas", and show them with one line each on
why, **and the nearby metro areas left out and why**. The US is always the baseline.

**The feasibility probe** (the one billed call before Gate 1): residents' card spend (626) on the subject
and comparison metro-area nodes, `date_resolution: "month"`, `location_resolution: "cbsa"`, from the first
day of the month three months back to today. A metro-area node accepts only `cbsa`, so this replaces the
standard `us` shape (`carbonarc-mcp`, the probe rule). It shows that every place returns rows and where the
data ends.

Then **Gate 1**, once, for the whole report (`carbonarc-mcp`): the place, its counties and TV market, the
comparison metro areas and those left out, the datasets and which side each sees (residents, places,
employers), the core city for districts, grain and window, any event offered, what the question needs that
the data cannot see. No pull list yet.

## Phase 3: run the modules

In this order, each contributing **one part**:

| | Module | Part question (phrase it for the place in front of you) |
|---|---|---|
| 1 | `loc-residents` | Is the consumer here keeping pace with comparable markets? |
| 2 | `loc-spending-mix` | What do residents spend more and less on? |
| 3 | `loc-trade-down` | Are residents trading down? |
| 4 | `loc-places` | Are people still showing up, and which districts draw them? |
| 5 | `loc-big-ticket` | Are residents still making big purchases? |
| 6 | `loc-payroll` | Are paychecks at the businesses here keeping up? |

Parts 1 to 3 read card spending and form one group in the report ("Card spending"); each module is one
section inside it. `loc-residents` runs first because its timing is the reference the other parts are
read against. In `loc-places`, run the districts step for a core city large enough to hold 20 or more
ZIP codes with chain locations, or when the reader asks.

### The loop: each module writes its own rows

1. **Invoke the module.** It opens by invoking `ca-core`, already loaded, so that is a no-op.
2. **Read every file its opening lines and "Before anything" name.**
3. **Write its Gate 2 rows** from its run order, filling **Method from** with the step or file section
   each row comes from. Series probes come first in each module's group.
4. Next module.

Then present the whole list once at Gate 2, run the pulls, and clear Gates 3 and 4 once over all of them.
When the first pull returns, read `carbonarc-mcp`'s `references/response-handling.md` before using any
series. **At build, before each part, re-read that module's "The evidence" section.**

A long pull list can run in the background, paced to the rate limit, as long as every call is exactly the
approved row: the gates are not skipped by delegating the calls. **Count the places in every response
that lists several**: a multi-place call can come back one short with no error.

### At Gate 3

Per series: its size at its grain (the card floor, the foot traffic location floor, the ZIP floor), the
break check for categories, the coverage check for vehicles, the Census check for permits, the stability
check for payroll, and for an event read the external level check, then the verdict (keep, timing only,
rebuild as a brand basket, or drop).

A rebuild decided at Gate 3 (a brand basket for a broken category, say) can be approved there in the same
answer, provided Gate 3 names its probe and its rows and their count. It needs no separate Gate 2 stop.

### At Gate 4, before the findings table is shown

Check every row for:
- **The trend-run tests**: average gap, consistency and direction (`setup-location.md`); for an event
  read, outside its normal range.
- **Survives leave-one-out** on comparison metro areas (and on brands or chains, for a basket or a tier).
- **Names its side** (residents, places or employers).
- **Windows match**: no rebound month a year after an event inside an average.

When a later step re-bases a figure (for example, permits indexed to a different baseline), the changed
figure goes back to the reader before it ships, with what changed and why.

**Subject angles approved at Gate 1** write their rows as their own group after the module groups
(`ca-core` §9); one that deepens a module lands in that module's part, one that asks a new question gets
a section after the module parts. Each is cut on the same terms as a module.

## Phase 4: the top of the page, written last

The headline is the report's question ("How healthy is the <place> consumer?"), the lede answers it in
two or three sentences and leads with where the sides disagree when they do, and the KPI strip carries
the three or four figures that prove the lede, each from a part below. Each part opens with a one-paragraph
answer to its own question. In the tabbed Report, this is the Summary tab.

**What "keeping pace" is measured against.** Every verdict (headline, lede, part answers) is judged
against the comparison metro areas, the gap statistic in `setup-location.md`, and states the US beside it.
When the two disagree (ahead of the comparison metro areas, behind the US), say both in the same
sentence; never pick the flattering one.

## Phase 5: build and verify

Per `ca-core` §8, `carbon-arc-report-v2` `light/FORMAT.md` and `references/build-notes.md`. Then, without
exception:

```bash
CA=$(find ~/.claude/plugins -type d -path '*carbon-arc-location-intelligence*/skills/ca-core/scripts' ! -path '*/.trash/*' 2>/dev/null | head -1)
python3 "$CA/verify_report.py" <report>.html
python3 "$CA/verify_build.py"  <report>.html
```

Both must pass. Open the page in a browser with every section visible, at desktop and phone width: no
empty mounts, no label collisions, no chart overflowing its card, no sideways page scroll, fonts loaded.
Then paste the render script a second time at the end of the page and check every chart still draws
(`light/FORMAT.md`, "The render script runs in its own scope").

**After the report is delivered**, offer in one line in chat to keep watching the market: a page that
re-checks the metro area's spending categories every week against the US consumer (`location-watchlist`),
started as a new run, never inside this one. Offer it once, after the page is published, and only on a
metro area. Start nothing unless they say yes.

## Sections ask, answers lead

Every part and section header is a question the reader would ask about their market. Every section's
answer opens with the claim ("Not quite.", "Yes.", "Mostly."), and every chart title states what it plots.
The section chips at the top and the part headers must match.
