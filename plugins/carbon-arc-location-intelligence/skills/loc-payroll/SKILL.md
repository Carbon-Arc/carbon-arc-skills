---
name: loc-payroll
description: "Use this skill when someone wants to know whether paychecks at the businesses in a metro area are keeping up: full-time pay growth at small and mid-sized employers located there against comparable metro areas and the US, and whether those employers are keeping their staff relative to the country. It reads payroll records located at the employer, as take-home pay after tax withholding. It does not see large employers, household income or any one business's payroll. For residents' spending, use loc-residents. For a full report on a place, use this package's report skill."
metadata:
  author: Carbon Arc
  version: '0.5.0'
---

# Payroll: are paychecks at the businesses here keeping up?

Invoke **`ca-core`** first and follow it throughout. The subject is a **place**, so the setup is
**`ca-core/references/setup-location.md`**, with **`ca-core/references/instruments/metro-instruments.md`**.

This is the report's one read from the **employer side**: pay and staffing at small and mid-sized
businesses **located in** the metro area, whoever works there and wherever they live.

## What it answers

1. **Is full-time pay at the area's small and mid-sized employers growing faster or slower** than at
   comparable metro areas' and the US's?
2. **Is the area's pay level drifting** against the US (its premium or discount)?
3. **Are those employers keeping their staff relative to the US**: the area's share of the panel's
   full-time workers, as a lean?

## The one rule of this module

**Pay is worker-weighted full-time net pay; staffing is only a share of the US.** Read
`carbonarc-mcp` `references/datasets/smb-workforce.md` before the first pull and follow its pull shape
exactly: fix `employee_type` to Full Time, split `active_worker` into its two rows, pull the worker count
on the same filters, and weight the two rows by workers. A plain average of the rows, or the current
workers alone, is not pay. Worker counts follow the payroll provider's client base, so they are never a
level and never jobs.

## Before anything

- **Have the setup**: the metro-area node, the comparison metro areas and the US.
- **Read the filters live** (`get_filter_options`, metadata mode) on the all-industry wage and count
  insights for the metro-area node, and note the latest refresh date. Never splice two refreshes.

## Run order

**1. Pay and worker count, every place.** All-industry average net salary (3741) and worker count (3739)
on the metro-area nodes (`location_resolution: "cbsa"`, several in one call) and the US
(`country`, `location_resolution: "us"`), quarterly over at least three years plus one, Full Time,
`active_worker` split. Ask in `question` for one row per place, quarter and active-worker value. **Count the
places and rows in every response.**

**2. Weight.** Per place and quarter: pay = (pay of each row × its workers) summed ÷ workers summed.

**3. The stability check** (the geography test in the dataset notes), for the subject and each comparison
metro area: the year-over-year gap to the US may change by no more than about 10 points between
consecutive quarters. A place that fails is left out of the pay charts and named.

**4. Pay growth**: each quarter against the same quarter a year earlier (year-end pay runs far above other
months, so never quarter on quarter), and the latest full calendar year and the year to date against the
same months a year earlier. **The level ratio**: the subject's weighted pay ÷ the US's, first and latest
quarter, as the premium or discount (one panel, one place each side).

**5. Staffing lean**: the subject's full-time total (both rows) ÷ the US total, per quarter, indexed to
the first quarter of the window, and the gap in year-over-year change to the US. Every comparison metro
area the same way.

**6. An industry read, only if it passes.** Pay by industry (232350 with 232347) reaches a metro area
through the metro-area node with `naics_2` filters. **At industry grain the worker counts are averages over
small cells**, so the near-empty former-worker row can carry a tenth or more of the weight and its pay
swings the series. Run the stability check on each industry; read an industry only if it passes and its
former-worker weight is small, and otherwise cut it in one clause on the method page.

## Gates that bite here

**The pull shape from the dataset notes, every time.** **The stability check before any place is
compared.** **Same quarter a year earlier, never quarter on quarter.** **Never a worker count as a level or
as jobs; never employer counts.** **Never divide pay by anything from another dataset.**

## What this module will not say

- **Not household income**, residents' earnings or what large employers pay.
- **Not gross pay or labor cost**: this is take-home pay after withholding.
- **Not jobs added or lost.** Staffing is a lean against the US.
- **Not whether the area's businesses pay too much or too little**, and no forecast of wages.

## The evidence

The defaults for this section (from the large-metro pilot); another form may serve better
(`carbon-arc-report-v2`, "Beyond the default kit").

1. **Pay growth over time**: year over year by quarter, one line per place (the subject on top, the US
   dashed, comparison metro areas in gray).
2. **Two periods per place** as a dumbbell: the latest full year and the year to date, sorted by the later.
3. **Staffing share** indexed to the first quarter (= 100) for every metro area, the subject highlighted,
   a dashed line at 100, end labels.

## If this module is run on its own

- **Phase 1a not done** → the place and the comparison metro areas.
- **Before writing the section's copy, run Phase 1b**: set the direction of the staffing lean beside
  published metro-area payroll jobs (BLS, on FRED) and say whether they agree.

## Output

Standalone: a Brief, not a tab (`ca-core` §8). Inside the report: this section only. Run `verify_report.py`
and `verify_build.py` before shipping.
