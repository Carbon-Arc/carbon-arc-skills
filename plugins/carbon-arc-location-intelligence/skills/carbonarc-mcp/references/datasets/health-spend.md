# Credit Card – Health Spend: financed care at enrolled providers

> Part of `carbonarc-mcp`, listed in `references/dataset-notes.md`. Read before the first pull on any
> Credit Card – Health Spend insight: dental, veterinary, vision, hearing, cosmetic or other elective
> care paid with a patient-financing card. Checked against live data on 2026-11-28. Each trap ends with a
> one-call re-check, because these facts have a shelf life.

---

## What it is

One large card issuer's patient-financing book: care that patients chose to finance at providers that
chose to enroll, mostly dental and veterinary, then vision, hearing, chiropractic and cosmetic. **Not
visits, not claims, not a practice's revenue.** Geography is the **provider's** location, which is rare
and useful: the general card panel's is the cardholder's home. Over-represented in Florida, Texas and
North Carolina, under-represented in New York, California and Illinois (tearsheet).

## Which insights

| Topic | Insights |
|---|---|
| Core Panel | 93212 card spend · 236449 spend per merchant · 236450 transactions per merchant |
| Core Panel by Price Bucket | 93215 card spend · 236454 spend per merchant · 236455 transactions per merchant |

Resolutions: `us` with `state`, `cbsa_name`, `dma_name`, `city_name` and `zip_code` filters.

## Traps

1. **Counts and totals measure enrollment, not care.** A provider that enrolls adds volume; one that
   leaves takes it away, and neither is demand. From Q2 2024 to Q2 2026 total spend moved −2% while spend
   per merchant rose 13%, so the number of providers with a sale each day fell by about an eighth. **Never
   publish spend, transactions or their growth as totals.**
2. **The per-merchant insights are the publishable volume read, and they are computed per day.** Spend
   per merchant read about $1,290–1,360 on weekdays in early September 2026, $1,261 for September and
   $1,287 for Q3: the value is spend ÷ providers with a sale **that day**, averaged over the days in the
   period. It divides out enrollment, so it can carry a trend. Describe it exactly: *average daily
   financed spend per provider with a sale that day.* It is not revenue per practice, and a provider with
   more sale days counts more often.
   *Re-check:* 236449, `us`, daily for two weeks, then monthly and quarterly over the same span.
3. **Weekends read low.** Saturdays ran about a quarter below weekdays. Compare whole months, or the same
   month a year earlier, so the weekday mix matches.
4. **A ZIP with no rows has no enrolled provider, not no care.** A local series that stops is a provider
   leaving. Compare a place with itself over time; never compare levels across places, because enrollment
   differs by state.
5. **Selected toward care people cannot pay for at once.** An average case size moves with what was
   financed as readily as with price. Use within-period shares (by price bucket) and averages, and say
   what they are a share of.

## Never

- Totals, counts or their growth, as demand, market size or a practice's sales.
- One place's level against another's.
- A ratio with any other dataset (Part B rule 12a).

## Reader sentence

*"Financed care at providers who offer this payment plan. Providers choose to take part, so a ZIP with no
volume has no participating provider, not no care."*
