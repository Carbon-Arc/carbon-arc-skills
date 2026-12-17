# Marketplace sales: Amazon and TikTok Shop

> Part of `carbonarc-mcp`, listed in `references/dataset-notes.md`. Read before the first pull on Amazon
> Marketplace Intelligence or TikTok Shop sales. Moved here from the brand setup on 2026-12-16; the
> category controls were checked that day, the rest carries its original dates. Each trap ends with a
> one-call re-check where one exists, because these facts have a shelf life.

---

## What they are

| Dataset (source chip) | Topic | Revenue | Items sold | History, cadence, lag |
|---|---|---|---|---|
| Amazon Marketplace Intelligence | Amazon Product Sales – Core Panel | **225014** | **225017** | US, Mar 2024 on; weekly (Sun–Sat) and monthly; brand weeks land about 9 days after they close |
| TikTok Shop | TikTok Shop Product Sales – Core Panel | **57697** | **57698** | US from Jul 2023; daily; about 3 days' lag |

Also attached, for a specific question rather than a main series: Amazon sales **by seller** (225022) and
**by revenue type** (228913: sold by Amazon itself or by third-party sellers), and TikTok Shop sales **by
shop** (57699). Confirm the call shape on the first call of a run (`location_resolution` and the
resolutions the response lists); do not assume it from this file.

- **Both are modeled estimates** built by a vendor from public listings and sales signals. A level is an
  estimate: quote it as "estimated revenue on Amazon", never as the brand's sales. Growth, share of a peer
  set within one marketplace, and the shape of a series are the reads.
- **Each is one channel.** Neither is the brand's US sales, and neither sees the stores that stock it. Name
  the marketplace in every title, caption and sentence that carries a figure.
- **Never add the two marketplaces together, and never compute a share across them.** Two vendors and two
  methods: the sum is not a total and the quotient is not a mix (`ca-core` §4 rule 10). Show them side by
  side.
- **Price is revenue ÷ items sold**, from the same pull. Do not use the average-price-per-listing insights
  (225011, 57236): a mean across listings breaks revenue = items × price.
- **Amazon history starts in March 2024**, so year-over-year starts in March 2025. Say where the window
  starts and why rather than cutting silently.

## Category controls: the two marketplaces store them differently

A brand read against its category needs the category's own sales on the same marketplace, and the two
datasets keep them in different places.

- **Amazon: a separate insight pair.** The brand insights (225014 / 225017) do not attach to category
  nodes. Category sales are their own topic: **225035 revenue, 225034 items sold**, on category nodes such
  as Skin Care (266) and Beauty & Cosmetics (32). A watchlist reads it as `control_insight`, or
  `control_ratio` for price per item.
- **TikTok Shop: the same insights, on the category node.** 57697 / 57698 attach to category nodes
  directly; Skin Care (266) and the much broader Household & Personal Products (341) both carry them.
- **Check narrowest first, against each marketplace's own insights.** One `discover_frameworks` call with
  the candidate categories and all four insight ids (225035, 225034, 57697, 57698) shows which category
  each marketplace carries. A category missing on one marketplace may still be there on the other.
  *(Setup evals, Dec 2026: one run in three told a brand team Amazon had no skin-care category and read
  every brand on its own history; another fell back to Household & Personal Products for TikTok Shop when
  Skin Care was there. Both picked a wrong control and every later check would still pass.)*
- **A combination that does not come back may be an entitlement, not an absence.** `discover_frameworks`
  omits a combination "not available for your account" the same way as one with no data. On another Carbon Arc connection
  (Dec 16 2026) the Amazon category pair did not attach to Skin Care at all. If a category control is missing,
  say which marketplace and that it may be the account, rather than that the category does not exist.
- *Re-check (free):* `discover_frameworks` with Skin Care (266, `category`) and insights 225035, 225034,
  57697, 57698; all four should return.

## Traps

- **The latest weeks can restate.** Compare the last two complete weeks with the run-rate before them,
  and cut where they fall away instead of reading the drop (the fill-lag check, `gating.md`).
- **TikTok Shop sellers rename and re-register their shops**, which makes a shop look new and its growth
  look unlimited. Build series on the product-brand topic (57697 / 57698), never the by-shop topic; use by
  shop only to name who sells the brand.
- **A new seller or a stock-out is a step, not demand.** A step in an Amazon series gets the defect sweep
  (`ca-core` §4 rule 9) and the by-seller cut before it is read as a change in demand.
- **Distribution moves marketplace share.** A launch at a large retailer can pull buyers off a
  marketplace with no sign of it in the data. Mark dated distribution changes on the chart (`ca-core` §4
  rule 14) and read marketplace share alongside them.
