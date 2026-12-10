---
name: loc-big-ticket
description: "Use this skill when someone wants to know whether people in a metro area are still making big purchases: new-vehicle registrations against comparable markets, whether buyers are shifting from new cars to used, and how much is being built or repaired (building permits by type against the place's own history, including the size and length of a rebuild after a shock such as a storm). It reads vehicle registrations, which count vehicles rather than households, and permit records, which count filings rather than homes. For residents' card spending, use loc-residents. For a full report on a place, use this package's report skill."
metadata:
  author: Carbon Arc
  version: '0.5.0'
---

# Big-ticket purchases: are people still buying cars and building?

Invoke **`ca-core`** first and follow it throughout. The subject is a **place**, so the setup is
**`ca-core/references/setup-location.md`**, with **`ca-core/references/instruments/metro-instruments.md`**.

Two datasets, read in this order: **vehicles first**, because registrations reach every metro area and
compare across places as growth; **permits second**, and only where they pass the Census check. Either
part can be cut on its own; the section ships if one survives.

## What it answers

1. **Are residents registering more or fewer new vehicles** than comparable markets and the US?
2. **Are buyers shifting from new to used**: the new-vehicle share of all registrations, against the same
   share elsewhere?
3. **Is building or repair activity of a given type above or below the place's own usual pace**, and for
   a shock, how large was the rebuild and how long did it last?

## The one rule of this module

**Vehicles count vehicles, permits count filings.** A registration also rises with a replacement, a second
car or a lease ending, so it is never households, buyers or people moving in. A permit record is a filing,
not a home or a project. Vehicles compare across places only as **growth and shares within each place**;
permits compare only with **a place's own history**.

## Before anything

- **Have the setup**: the metro area, the comparison metro areas, the kind of run and, for an event run,
  the event dates.
- **Read `carbonarc-mcp` `references/datasets/vehicle-registration.md`** before the first vehicle pull: the
  years that match published sales, and the national level check.
- **Vehicles reach a market through its TV market (DMA) entity**, not the metro-area node: resolve each
  place's DMA with `search_entities` (`dma`), and say on the method page that a TV market reaches past
  the metro area (`metro-instruments.md`).
- **Permits**: the `permit_classifier` values for the subject (`get_filter_options`), and which comparison
  metro areas have permit records at all.

## Run order

### Vehicles

**V1. Series probe**: Vehicle Registration (309), the subject's DMA, `date_resolution: "month"` (the only
one it accepts), New and Used split, a few recent months.

**V2. Every market and the US**, monthly, at least three years back so every growth rate has a full prior
year, New and Used split. Count the markets in every response.

**V3. The coverage check, per market.** A market whose total registrations step up or down by a third or
more in a year while the US does not, or whose used counts swing far more than its new counts, has a
coverage change, not a market change: leave it out of the claims it would distort and name it. Early
months whose prior year was thin inflate growth: start the trend where the prior year is full.

**V4. New-vehicle growth**: each market's calendar-year growth in the latest pair of years that passes
the national level check (both years at 93% or more of published sales, their ratios within about 2
points: `vehicle-registration.md`, trap 1), and the rolling three-month year-over-year trend. A year that fails the level check
nationally is shaded and never carries a claim.

**V5. The new-vehicle share**: new ÷ (new + used) within each market, same months of each year. A coverage
gap that hits both evenly cancels in the share, so the share can use a year the growth rate cannot; a
market whose used counts are erratic is left out of the share.

### Permits

**P1. The Census check, before any permit record is used.** Retrieve the Census building-permits series
for the subject and each comparison metro area (published monthly by metro area; FRED carries it). Compare
the direction of each place's permit records against Census over the same window. **If they disagree in
direction for the subject, the permit records are not used**: read the published Census permits instead,
marked as public data, with the same own-history index. **Read every place on one basis**: when the
subject passes but a comparison metro area fails, read that metro area from Census too, or leave it out of
the permit read and name it; never set records for one place beside Census for another. If Census is
unavailable for a place, say its permit trend is untested.

**P2. Permit count** (308) on the metro-area nodes, quarterly, filtered to the types the question needs,
every metro area, two per pull.

**P3. Drop the latest incomplete quarter** and say that the next most recent may still be filling.

**P4. The index** to each place's own baseline (an event run: the four quarters before the event; a trend
run: the first year of the window), and for an event run **the multiple** in the first quarters after the
event (average of those quarters ÷ baseline average), the subject beside each comparison metro area.

**P5. Coverage check**: a type rising steadily in every place from the start of the window is coverage
growth, not building. Drop it and say why.

## Gates that bite here

**Vehicles: growth and shares only, never counts across markets.** **The national level check decides
which years carry claims.** **Permits: own history only, partial quarters out.** **A comparison metro area
that moves as much as the subject in a later year ends the clean permit comparison**: describe that year,
do not measure it.

## What this module will not say

- **Not households, buyers or people moving in** from registrations.
- **Not homes, projects or dollars of construction** from permits.
- **Not a count compared across places**, for either dataset.
- **Not a growth claim from a year that fails the national level check.**

## The evidence

The defaults for this section (from the place pilots); another form may serve better
(`carbon-arc-report-v2`, "Beyond the default kit").

1. **New-vehicle growth over time**: the rolling three-month year-over-year line per market (the subject on
   top, the US dashed, comparison markets in gray), any year that fails the level check shaded.
2. **New-vehicle growth in the latest clean year** as ranked bars.
3. **The new-vehicle share** as a dumbbell per market: the earlier year's share and the latest, with the
   change in points.
4. **Permits, where they pass**: the index by quarter, one line per metro area, baseline = 100, the first
   quarter after any event marked; for an event run, the multiple as bars.

## If this module is run on its own

- **Phase 1a not done** → the place, its TV market, the comparison markets, and for permits any published
  local figure on permits issued or repair activity.
- **Before writing the section's copy, run Phase 1b**: each claim against the one published figure it is
  exposed to (published national vehicle sales; Census permits).

## Output

Standalone: a Brief, not a tab (`ca-core` §8). Inside the report: this section only. Run `verify_report.py`
and `verify_build.py` before shipping.
