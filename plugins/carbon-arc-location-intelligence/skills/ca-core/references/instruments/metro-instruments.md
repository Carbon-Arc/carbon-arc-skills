# Metro-area instruments: what reaches a metro area, how, and what it supports

Read before Gate 1 on a place run. Dated priors from one pilot (Oct 2026): every route below was confirmed
by a call that returned rows, but `get_filter_options` answered inconsistently for the same route with and
without `location_resolution`, so **only a returned row confirms a route**. Before declaring any route
dead, vary each parameter once (`carbonarc-mcp` `references/troubleshooting.md`).

| Dataset (catalog name) | Side | Route to the metro area | Supports | Does not support |
|---|---|---|---|---|
| Credit Card – US Complete Panel: spend, transactions (626, 627) | Residents | The metro-area node directly (`cbsa` entity, `location_resolution: "cbsa"`). Returns residents' total card spend. | Year-over-year and the gap; purchases and average purchase (spend ÷ transactions, one panel); weekly ratios | Dollar levels across places; anything about visitors |
| Same panel, Constant Shopper (765) | Residents | Metro-area node, **only with `location_resolution: "cbsa"` passed**: the filter lookup without it fails | Checking that panel churn is not driving a trend | |
| Same panel, cardholders (628) | Residents | Metro-area node; **always returns an online / in-person split, which cannot be added**; filter `transaction_method: ["Physical"]` | The growth split, on the in-person basis, **direction only** | Population or arrivals: the count falls everywhere as the panel's coverage shifts |
| Same panel, by category (626 on a `category` entity) | Residents | Category entity + `filters: {"cbsa_name": [...]}`. Confirmed on the pilot for grocery, home improvement, general merchandise, automotive, apparel, gas stations, drug stores, home furnishing, online retail and hotels | Category gaps after the break check | A category across a known break (`card-panel.md`, trap 4) |
| Same panel, by brand (626 on a `service`, `retailer` or `product` entity) | Residents | Brand entity + `cbsa_name` filter | Brand baskets that stand in for a broken category | Any single brand as "the category" |
| Foot Traffic: visits and store count (45862, 45863) | Places | **Metro areas**: category entity + `cbsa_name` filter; not attached to the metro-area node. One call with every metro area in `cbsa_name` returns one row per metro area (count them). The US from the same category entity at `location_resolution: "us"`; the country node rejects `cbsa_name`, and no all-chains series exists by metro area. **Districts**: ZIP entities directly at `location_resolution: "zip"` (ZIP totals only, located at the store). Store count takes `aggregate: "mean"` | **Visits per location only** (`carbonarc-mcp` `references/datasets/foot-traffic.md`): ranked across metro areas in a trend run; read for timing and checked against a published figure before any size claim in an event run | Closures or openings (the store count is not a closure count). Which kinds of place return enough locations differ by metro area: the series probe decides, every run |
| Housing Permits: permit count (308) | Places | Metro-area node; `permit_classifier` filter for the type (re-roofing, demolition, new construction…) | **Only after the Census permits check passes** (`loc-big-ticket`; permit records doubled against a Census decline on the growth pilot). **Each place against its own history**, indexed to its pre-event quarters, at quarterly grain | Counts across places; homes (it counts permit records); the latest two quarters (slow fill) |
| SMB Workforce: average net salary (3741 all industries; 232350 by industry) | Employers | Metro-area node for all industries, several metro areas per call; the same node takes `naics_2` filters for one industry | **Worker-weighted full-time pay only** (the pull shape in `carbonarc-mcp` `references/datasets/smb-workforce.md`), after the stability check for the subject and each comparison metro area; the staffing share against the US as a lean (`loc-payroll`) | Worker counts as employment or a level; employer counts; an industry read whose former-worker row carries real weight (industry counts are cell averages) |
| Vehicle Registration (309) | Residents (registrant) | **TV market (DMA) entity** directly, `date_resolution: "month"` only, New and Used split; the US node as baseline. Not on the metro-area node; `zip_code` or `state` filters also reach it, with ZIP history starting in 2025 | New-vehicle growth across markets in years that pass the national level check, and the new-vehicle share within each market (`carbonarc-mcp` `references/datasets/vehicle-registration.md`, `loc-big-ticket`) | Households or buyers; a year that fails the level check; a market whose coverage steps |
| Extreme Weather Data (wind) | Place | Metro-area node | Dating a wind event | Rain or floods (not in it); anything after Jun 2025 |

## Batching and response shapes

- **One metro area per monthly pull** (about 90 rows over 45 months, because every card insight comes back
  split online and in person); two per quarterly pull. A pull can come back with an
  online / in-person split on some batches and not others; **sum the split before any arithmetic**
  (`card-panel.md`, trap 1).
- **A table without a `CBSA NAME` column cannot be split by metro area.** On the pilot one batch of two
  comparison metro areas came back merged into a single series; drop that batch and say how many comparison
  metro areas the read rests on.
- A weekly pull can run one week past the requested end date; drop that week with the partial ones.
- **Count the places in every response that lists several.** A call naming several metro areas, markets,
  brands or categories can come back short with no error, and the same entities drop each time: Hotel &
  Lodging in a three-category call (Nov 2026), and Restaurants, Hotel & Lodging and Restaurant Delivery in
  every multi-category call on a later run (Dec 2026), and Quick Service Restaurant from a seven-category call
  (Dec 15 2026). Re-pull the missing ones alone, and pull those four on their own from the start.
- **Metro-area names are the 2020 delineation.** The metro-area nodes and `cbsa_name` values carry the
  names in use before the 2023 Census update (a Houston or Atlanta suffix can differ from the current
  ranking table's). Match a Census ranking to the node by principal city and state, and check the
  county list when the names differ.
- **Keep responses near 100 rows.** A larger response can come back as a written summary instead of the
  table; split the call by place or period until the raw table returns.

## The size floor

At monthly grain, a metro-area series under roughly $50K a month (card) in the smallest comparison metro
area moved too much on the pilot to read. Check it at the series probe, before the full pull, and name any
series that fails it.
