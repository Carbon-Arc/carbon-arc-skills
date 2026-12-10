# Vehicle Registration

> Part of `carbonarc-mcp`, listed in `references/dataset-notes.md`. Read before the first pull on
> Vehicle Registration (insight 309): vehicle sales, dealers, auto repair and other vehicle-linked
> businesses. Checked against live data on 2026-11-28 unless a trap says otherwise. Each trap ends with a
> one-call re-check, because these facts have a shelf life.

---

## What it is

New and used vehicle registrations, keyed to the **registrant's** address. Insight 309 takes `month`
only, `aggregate: "sum"`, and `sold_as` (New, Used), `state`, `dma_name` and `zip_code` filters. National
history starts in October 2022. It is not attached to the metro-area node: reach a place through the
`state`, `dma_name` or `zip_code` filter, or a make or model entity.

**It counts vehicles, not households or buyers.** A registration also rises on a replacement, a second
car, a lease ending or a business address. Never write *arrivals*, *in-migration* or *households*.

## Traps

1. **2026 falls well short of published sales.** New registrations came to about 96% of published US
   light-vehicle sales in 2024 (15.30M) and 95% in 2025 (15.47M against 16.26M), then 89% for January to
   September 2026 (10.70M against 11.99M). Registrations read −10.1% against the same months of 2025;
   published sales read −2.0%. **Check each year's level against published sales, not once.** *(Oct 2026:
   most states ran short in 2026 while one state matched its published trend.)* Read a 2026 change only in
   a state whose level passes the check, or as a mix within a month (share by make or body style), never
   as national growth.
   **A growth rate needs both of its years to pass, at similar ratios.** A year passes when national new
   registrations come to 93% or more of published sales; a growth rate between two years holds only when
   their two ratios are within about 2 points of each other. 2025 against 2024 (95% and 96%) holds; 2024
   against 2023 (about 92% to 97% on a Dec 2026 check) reads several points high everywhere.
   *Re-check:* 309, `sold_as: ["New"]`, `us`, monthly, summed for January to the latest month, against the
   Bureau of Economic Analysis light-vehicle sales (FRED `LTOTALNSA`) for the same months.
2. **ZIP history is short.** *(Oct 2026, place pilots; not re-run on 2026-11-28.)* ZIP rows start inside
   2025, so a ZIP read is first half against first half, never a long trend, and no event before 2025.
3. **New and used both return.** A tearsheet labeled "new registration" carried a used value too; check
   both values return before splitting.
4. **Markets: the TV market (DMA) entity works directly, and some markets step.** *(Nov 2026, a
   large-metro pilot:)* 309 on DMA entities, monthly, New and Used split, returned every market asked for.
   But one market's total stepped up 52% in a single year while the US did not (coverage, not cars), and
   another's used counts swung by up to 28% a year against steady new counts. Run a coverage check per
   market before comparing growth, and read the new-vehicle share (new ÷ new + used within one market) where
   used counts are steady: a coverage change that hits both evenly cancels in the share.
   *Re-check:* 309 on the market's DMA entity, monthly, three years: year-over-year total against the US.
5. **Early growth rates can rest on a thin base.** The first months of a long pull compare against a year
   when coverage was thinner (one market read +45% in January 2024). Start any growth trend where the prior
   year's level is stable.

## Never

- Households, buyers, arrivals or population from a registration count.
- A ratio with card or any other dataset, such as registrations per cardholder (Part B rule 12a).

## Reader sentence

*"Vehicles registered to addresses in the area, new or used. It counts vehicles, not households."*
