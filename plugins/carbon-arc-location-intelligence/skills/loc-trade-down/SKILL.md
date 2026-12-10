---
name: loc-trade-down
description: "Use this skill when someone wants to know whether the people who live in a metro area are trading down: whether their spending is moving toward cheaper stores (discount grocers, dollar stores, off-price apparel) and away from pricier ones (premium grocers, department stores) faster than the rest of the country. It reads residents' card spending at chains grouped into price tiers within each kind of shopping trip, against the US. For residents' total spending, use loc-residents; for categories, loc-spending-mix. For a full report on a place, use this package's report skill."
metadata:
  author: Carbon Arc
  version: '0.5.0'
---

# Trade-down: are residents moving to cheaper stores?

Invoke **`ca-core`** first and follow it throughout. The subject is a **place**, so the setup is
**`ca-core/references/setup-location.md`**, with **`ca-core/references/instruments/metro-instruments.md`**.

Residents spending more at a discount grocer is not trading down on its own: every chain's growth mixes
demand with its own store openings. Trading down is a **pattern across a ladder**: cheaper tiers growing
faster than pricier ones in the same kind of trip, **more so for the subject than for the US**.

## What it answers

1. **Within each kind of shopping trip** (groceries, everyday goods, apparel), does residents' spending
   grow faster at the cheaper tiers than at the pricier ones?
2. **Is that pattern stronger or weaker than the country's?**
3. **Which chain carries a tier's result**, so one chain's openings are not read as the whole tier.

## The one rule of this module

**Each tier is read against the same tier in the US, never against another tier's level.** A tier is the
sum of its chains' spending by the subject's residents, and its growth is compared with the same chains'
growth among all US cardholders over the same quarters. The subject's chain shares, tier sizes and dollar
levels are never compared with another place's.

## Before anything

- **Have the setup**: the metro-area node, the comparison metro areas, and the window.
- **Build the ladders from what is attached.** Each ladder is one kind of trip, ordered cheaper to
  pricier, two or three tiers, two or three national chains per tier that operate in the subject and
  resolve as brand entities with card rows (`search_entities`, then a probe). The default ladders:
  - **Groceries**: discount grocers, mainstream supermarkets (the regional chains that lead in the
    subject), premium grocers.
  - **Everyday goods**: dollar stores, mass merchants, warehouse clubs.
  - **Apparel**: off-price, then department stores or luxury department stores.

  A chain present in the US but absent or tiny in the subject is replaced, not kept for symmetry. Name
  every chain on the method page; the tiers carry the claims.

## Run order

**1. Series probe**: card spend (626) and transactions (627) for every candidate chain, subject only, two
recent quarters, filtered with `cbsa_name`. A chain with a few hundred transactions a quarter in the
subject is thin: keep it only if its tier has another chain that is not.

**2. The chains for the subject and the US**: each chain entity, quarterly over the latest eight complete
quarters, once with `cbsa_name` for the subject and once at `location_resolution: "us"`. Sum any online /
in-person split first. Count the chains in every response.

**3. Tier growth**: sum each tier's chains, then the latest four quarters against the prior four, for the
subject and the US. Spending and transactions both; average purchase is spending ÷ transactions on the
same panel.

**4. Leave one chain out**, in turn, in every tier. A tier whose lead over the US disappears without one
chain is about that chain: say so in the finding, by its role ("one discount grocer"), not as a tier
result.

## Gates that bite here

**Tier against the same tier in the US.** **Leave one chain out.** **Never compare a chain's dollar
level** or share across places. **A chain's growth includes its own openings and closings**: never read one
chain's growth as residents' behavior.

## What this module will not say

- **Not that residents are poorer or richer.** The ladder shows where spending grows, not incomes.
- **Not a single chain as a tier.**
- **Not "trading down"** unless the cheaper tiers outgrow the pricier ones in the subject by more than they
  do in the US, in more than one ladder. One ladder is a finding about that trip.

## The evidence

The default for this tab (from the large-metro pilot); another form may serve better
(`carbon-arc-report-v2`, "Beyond the default kit").

1. **Tier ladders**: one small panel per kind of trip, tiers left (cheaper) to right (pricier), the subject
   and the US as paired columns on one shared scale, each tier's chains named under it, and one line under
   each panel saying what the ladder shows.
2. **The chain table**: every chain with its tier, spending and transaction growth for the subject and the
   US, and the gap in points.

## If this module is run on its own

- **Phase 1a not done** → the place, the window, and the chains that operate there.
- **Before writing the tab's copy, run Phase 1b**: each claim against the one published figure it is
  exposed to (a chain's announced store openings in the subject, for example).

## Output

Standalone: a Brief, not a tab (`ca-core` §8). Inside the report: this section only. Run `verify_report.py`
and `verify_build.py` before shipping.
