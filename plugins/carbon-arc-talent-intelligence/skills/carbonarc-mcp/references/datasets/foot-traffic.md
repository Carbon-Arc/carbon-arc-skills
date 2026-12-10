# Foot Traffic

> Part of `carbonarc-mcp`, listed in `references/dataset-notes.md`. Read before the first pull on Foot
> Traffic (insights 45862 visits, 45863 store count). Checked against live data on 2026-11-28 unless a
> trap says otherwise. Each trap ends with a one-call re-check, because these facts have a shelf life.
> How each subject reaches it (a brand, a metro area, a venue's ZIP code) stays in that subject's
> instrument file.

---

## What it is

**Modeled** visits to chain locations, from mobile-device signals attributed to places, **normalized for
seasonality, weather and holidays** (tearsheet). Located at the place, so it sees visitors as well as
residents. Chain brands only: independent businesses are not in it. Over-represented in California, Texas
and Florida. Its floor is the metro area (a venue's ZIP node is the one finer route).

## The rule

**Present visits only as visits per location**: divide visits (45862, `aggregate: "sum"`) by the store
count (45863, `aggregate: "mean"`) from the same entity, geography and grain, in the same pull family.
Never show raw visits. Pull the peers' store counts too, or the ranking cannot be checked.

## Traps

1. **Raw visit growth is mostly the location list.** *(Aug 2026, a brand pilot:)* visits read +6.5% while
   tracked stores grew +6.3%, so visits per store were flat, and the raw series had inverted the peer
   ranking. A list can also freeze: one chain's list stopped at the same count for four months in 2026.
   Cross-check a brand's store count against its disclosed unit count; a gap that widens is a stale list.
2. **The list does drop a mass closure, so store count is not a closure count.** A party-supply chain
   that liquidated in early 2025 went from 730 tracked locations in February to 59 in April and 18 from
   December, and its visits fell from about 6.5 million a month to 0.2 million. Whether a single closure
   leaves the list promptly is untested. **Never read openings or closures from the store count.**
   *Re-check:* 45863, `us`, monthly, for a chain known to have closed most of its stores.
3. **It cannot answer a seasonality question, and it damps sharp moves.** The normalization removes
   season and holiday effects and may soften one-day events. *(A brand pilot:)* normalized foot traffic
   moved about 5.6 times less than reported comparable sales, correlated with them at −0.39 and agreed on
   sign in 1 of 8 quarters. Read it for **rank and direction only**, never as a size or an implied comp.
4. **Size needs an external check.** Before visits per location say anything about size, test them
   against a published figure for the same place and months (lodging tax, sales tax). *(Oct 2026:)* visits
   per hotel location fell 12% year over year in a month when the published lodging tax fell 45%. Where
   only timing matches, the series reads timing only.
5. **Visitor profiles arrive as JSON strings** that need parsing, and the device panel carries regional
   skew.
6. **At ZIP grain the season is not fully removed.** *(Nov 2026, a large-metro pilot:)* ZIP entities return
   visits and store count at `location_resolution: "zip"`, located at the store (unlike card at a ZIP,
   the cardholder's home), but a core city's ZIPs ran about 20% lower in Q1 than in Q4 despite the
   normalization. Compare a ZIP only with the same quarters a year earlier (latest four against the prior
   four), and index ZIPs to their own average rather than reading visit counts.
   *Re-check:* 45862 and 45863 on eight ZIP entities, quarterly, two years: Q1 against the prior Q4.
7. **The location list can freeze.** *(Nov 2026:)* the store count for Q3 2026 equalled Q2 2026 exactly in
   every series checked. Visits per location still reads; a flat store count is not stable supply.
   *Re-check:* 45863, any category at `us`, monthly, the latest six months: identical values month to
   month.
8. **Categories can be thin even in a large metro area.** *(Nov 2026:)* a category tracked 9 locations in
   the largest metro area checked. Read the store count at the series probe and leave out a category with
   fewer than about 100 locations in the subject.

## Never

- Raw visits; size before the external check; closures or openings from the store count.
- Spending: foot traffic is visits, never dollars.
- A ratio with card or any other dataset, such as spend per visit (Part B rule 12a).

## Reader sentence

*"Modeled visits to chain locations, adjusted for season and weather. It shows timing and direction, not
how many people came."*
