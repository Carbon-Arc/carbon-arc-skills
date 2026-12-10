# SMB Workforce: payroll wages at small and mid-sized employers

> Part of `carbonarc-mcp`, listed in `references/dataset-notes.md`. Read before the first pull on any
> SMB Workforce insight: local wages, wage growth, or anything about workers at small businesses.
> Checked against live data on 2026-11-28; the pull shape and traps 1, 3, 4 and 6 on 2026-11-30 (refresh
> of 2026-11-23). Each trap ends with a one-call re-check, because these facts have a shelf life.

---

## What it is

Payroll records from one payroll provider's small and mid-sized employer clients, keyed to the
**employer's** location. That makes it the one local, business-side signal for a small business: unlike
the card panel (keyed to the cardholder's home), a local wage read describes businesses in that market.
It does not see any one business's own payroll. Firms under five employees are undersampled, and the
panel is over-represented in New York, Massachusetts and California (tearsheet).

**Use it for wage levels and wage trends. Never for how many people work somewhere**; worker counts give
at most a relative read against the US (trap 1).

## Which topic

| Question | Topic | Insights |
|---|---|---|
| Wages in one industry (the usual read for a small business) | **Core Panel – by NAICS** | 232350 average net salary · 232347 worker count. Filters `naics_2`, `naics_4`, `naics_6` |
| Wages across all industries in a place | Core Panel | 3741 average net salary · 3739 worker count. Filters `cbsa_name`, `state`, `city_name`, `zip_code` |
| Gross pay, and a cross-check on the net series | Consistent Employee (workers with at least a year of tenure) | 3746 average trailing-twelve-month gross income · 3747 average net salary · 3744 worker count. No industry cut |

Every insight takes `aggregate: "mean"` only.

**The pull shape: set every grouping filter, split the active flag, weight by workers.** A filter left
unset is not "all workers": the response is a plain average of its groups, each counted once however
many workers it holds (trap 3). Which grouping filters an insight offers depends on its topic, so read
them live: before the first billed pull on each insight, call `get_filter_options` in metadata mode
(free).

- **`employee_type`: fix one value, or split and keep each type as its own series.** `Full Time` is the
  base case; `Part Time` or `Seasonal` fit seasonal or event staffing. Never combine types into one
  figure: their pay is not comparable. Label each series for the workers it holds.
- **`active_worker`: always split, never fix.** Pass `["Yes", "No"]` and ask in `question` for one row per
  value: with filters unset or several values passed, the wording decides whether rows come back split or
  collapsed. Pull the matching worker count with the same filters (3739 with 3741; 232347 with 232350),
  then combine: pay = (pay_Yes × workers_Yes + pay_No × workers_No) ÷ (workers_Yes + workers_No). Label it
  **full-time net pay**. A trend on `Yes` alone is a trend on today's stayers (trap 3).
- **Any other grouping filter** (Consistent Employee adds `generation`, seven values, and
  `household_size`, three, with no "all" value): fix one value, or split and combine only by worker
  weights on the same filters, never a plain average. Whether `active_worker` means the same on
  Consistent Employee is untested.

Filters that choose the subject (place, industry code) are the read's cut, not groups: set them as the
question needs. Pull counts and pay from the same refresh, by quarter; record the `Last Data Refresh`
date, and never splice series from different refreshes (trap 3).

**Industry and place in one call.** With the US as the entity, the by-NAICS topic offers industry filters
but no geography filter. **With a metro area as the entity it does offer them** (`naics_2` → `naics_4` →
`naics_6`, confirmed on a large metro area, 2026-12-01; an earlier note said it did not). The industry's
**category** as the entity with a `cbsa_name` or `state` filter also works; test each category: some do
not build (`references/troubleshooting.md`).

## Traps

1. **Counts move with the panel and with the active flag; only a relative read survives.** Counts are
   means over the period, and the panel follows the payroll provider's client base. **Never publish a
   count level, and never read a count as employment.** On 2026-11-30 the US full-time total (active plus
   inactive) ran −1.6% to −3.6% a year from Q1 2025 to Q3 2026, while the BLS payroll survey showed US
   jobs up about 1%: the national figure is client churn as much as hiring. **Never use an active-only
   count** (it grows by construction: US active full-time 74,000 to 224,000 from 2019 to 2026, trap 3).
   **What survives, labeled "full-time workers on the panel's payrolls":** the full-time total (both
   `active_worker` rows added) for a metro area **against the US**, as the gap in year-over-year change or
   as the metro's share of the US total, indexed. Panel-wide changes cancel; metro-specific client churn
   does not, so present it as a lean, never a count of jobs. *(Boston's share, indexed to 2023 Q1 = 100,
   slipped from about 103.6 in 2024 to 100.8, and its total lagged the US every quarter from Q1 2025, by 0.3–2.3
   points a year; BLS showed Boston payroll jobs flat to −0.4% in 2025 against about +1% nationally, the
   same direction. Chicago held about 104–105.5; New York about 97–99.5.)* **Employer counts (3738):
   never.** A firm with active and former workers sits in both rows, so the rows cannot be added, and
   panel firm size is drifting (US full-time workers per employer 7.5 in 2019, 10.8 in 2026) as small
   clients leave, so dividing by employers mixes panel make-up into the read.
   *Re-check:* 3739, `us` and one metro area, quarterly, three years, `employee_type` Full Time,
   `active_worker` split.
2. **Year-end pay distorts November and December.** National average net salary runs about 1.55–1.6 times
   the January–October level every December (2022 to 2025), and November runs 5–9% high. **Leave out
   November and December, or compare them only with the same month a year earlier.**
   *Re-check:* 3741, `us`, monthly, two full years.
3. **`active_worker` is today's status applied to history, and the default averages it at equal
   weight.** A worker paid in 2019 who has since left is `No` for 2019. The share of US full-time
   workers flagged inactive falls smoothly with the quarter they were paid: 57% (2019 Q1), 46% (2022 Q1),
   31% (2024 Q1), 16% (2025 Q1), under 1% from Q4 2025, the same curve in Boston, Chicago and New York.
   *(Confirmed only as a pattern within one refresh; the proof is a past quarter's inactive count rising
   at the next refresh.)* Three consequences:
   - **Active-only pay is survivor-biased.** US full-time active pay grew −1.9% to +3.8% a year
     (2024–2026), about 2 points below the worker-weighted series. *(This replaces the "active full-time
     net pay" base case these notes set earlier on 2026-11-30.)*
   - **The default wage breaks, and the break moves.** With filters unset, a wage insight returns the
     plain average of the eight employee type × active worker rows (US, matched to the dollar in ten
     quarters). As the inactive row shrinks to a handful of recent leavers (US about 1,500 full-time; Boston about
     35) its pay jumps (US $47,700 to $90,600; Boston $56,000 to $123,000), and at half the weight it lifts
     the series: the US full-time two-row average "grew" 13–38% a year from Q3 2025. It is not a 2025
     event: as the data ages the break moves forward, and **every refresh revises history**.
   - **Worker-weighted full-time pay is clean.** US +2.1% to +4.5% a year from 2024 to 2026, no break
     (Q3 2026: $57,394, +3.8%). Gross pay on the earlier active-only filter (3746) ran +4.2%; not yet
     re-pulled weighted.
   The earlier readings, that net pay stepped up while gross stayed flat and that the inactive flag
   "changed in mid-2025", both came from the default average.
   *Re-check:* 3739 and 3741, `us`, quarterly, from 2019, `employee_type` Full Time, `active_worker`
   split: the inactive share by quarter, and the weighted series.
4. **Single-month spikes inside an industry come from the same row.** Accommodation and food net pay
   (232350, `naics_2` 72) read $41,400 in September 2026 on the default average, against $26,000–32,000
   in the other months of 2026; the full-time inactive row read $94,800 that month. Weight it with 232347
   (it takes the same filters); the weighted industry series has not yet been checked. Prefer quarters or
   a trailing three months: a metro area and industry cell holds far fewer workers.
5. **It is net pay.** Average net salary is after tax withholding: not gross pay, and not what the
   employer pays in total. Never call it "labor cost". Gross pay exists only as trailing-twelve-month
   gross on the Consistent Employee topic, with no industry cut. Say which one a chart shows.
6. **Run the geography test before any place below state, on worker-weighted pay.** On the default
   average the comparison failed: Boston's year-over-year gap to the US moved 16–25 points in a quarter,
   Chicago's 29. On worker-weighted full-time pay (2024–2026) the largest move was 3.2 points (Boston),
   3.0 (Chicago) and 2.4 (New York): all pass. Boston paid 1.15–1.24 times the US and grew 1–3 points a
   year slower for the four quarters to Q3 2026. *(Oct 2026: three place pilots saw comparison metro areas
   swing tens of points, −27% to +22% within a year, on the default average; not re-run weighted.)* A
   narrow industry at city or ZIP grain is still unproven.

7. **Worker weighting breaks at industry grain.** *(2026-12-01, a large metro area, four consumer-facing
   industries, quarterly:)* 232347 counts are averages over small cells, so the former-worker row, a
   handful of workers in the latest quarters, came back at about a tenth of the active row's count instead
   of well under 1% of workers, and its pay (about $106,000 against $52,000) lifted the weighted retail
   series 10% in a year. Active-only pay is no fix: at metro level its gap to the US differed from the
   weighted gap by up to 2.4 points. Two of the four industries also failed the geography test (14-point
   swings). **Read an industry only if its weighted series passes the geography test and the former-worker
   row's share of the count is close to the all-industry share for the same place and quarter**; otherwise
   cut the industry. *Re-check:* 232350 and 232347, one metro area, one `naics_2`, quarterly, Full Time,
   `active_worker` split: the former-worker row's count share against 3739's for the same place.

**The geography test** (a pay call and its count call, before any metro read goes on the Gate 2 list):
pull worker-weighted pay for the metro area and for the US over three years, by quarter, and compute each one's year-over-year. The
metro read passes only if:

1. **Its gap to the US changes by less than about 10 points between consecutive quarters.**
2. **No quarter's basis is a handful of workers.** Print the full-time total beside the cell.
3. **Both series are worker-weighted full-time pay from the same refresh** (trap 3). A default-average or
   active-only series fails.

If it fails, read the state, or the all-industry wage for the metro area if that passes, and say in one
clause that the local industry series is not stable enough to read. Show the result at Gate 3.

## Never

- A pull with a grouping filter left unset, groups combined by a plain average, or a trend on
  `active_worker` Yes alone (trap 3).
- A worker count as a level, as employment, or for the US alone; employer counts in any form (trap 1).
- Series from different refreshes spliced together (trap 3).
- A wage divided into anything from another dataset (no wage-to-sales ratios; Part B rule 12a).
- Whether a business pays too much or too little, or a forecast of wages.

## Reader sentence

*"Pay at small and mid-sized employers that use one payroll provider, located where the employer is.
Wage levels and trends are readable; worker counts only as a place against the country."*
