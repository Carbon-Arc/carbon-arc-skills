# Credit Card – US Complete Panel

> Part of `carbonarc-mcp`, listed in `references/dataset-notes.md`. Read before the first pull on any
> insight from this panel (spend, transactions, cardholders, average ticket, constant shopper,
> retention, shared shoppers). Checked against live data on 2026-11-29 unless a trap says otherwise.
> Each trap ends with a one-call re-check, because these facts have a shelf life. How a subject uses the
> panel (benchmarks, cohorts, retention, shared shoppers) stays in that subject's instrument files.

---

## What it is

US card transactions from several providers, about 8.8 million cards in 2024 (tearsheet). Two panels sit
under it: the **core panel** (cards with a transaction in the quarter and in the two latest closed
months) and the **constant panel** (cards with a transaction every month). The vendor restates and
reweights the panel monthly, so levels move for reasons that are not demand: read ratios and growth, not
dollar levels across places. Over-represented in Iowa, Ohio and Washington. Lag about three days.

**Geography is the cardholder's home, not the merchant.** A state, metro or ZIP cut is what residents of
that place spent, wherever they spent it: a resident-wallet read, never a store's or a trade area's
sales.

**Card sees the merchant, not the item.** A brand sold through other retailers is invisible here; card
fits a brand that is its own merchant, and specialty retail dominated by a few named merchants. Spend at
a delivery app or marketplace spans every merchant on it, so it is never differenced against one brand
to size leakage.

## Which insights

| Read | Insights |
|---|---|
| Spend, transactions, cardholders | 626 spend · 627 transactions · 628 cardholders ("users") |
| Average ticket | derived: spend ÷ transactions from 626 and 627, so the identity closes; do not pull 629 (trap 2) |
| Like-for-like trend | 765 spend on the constant panel, with its transactions and ticket siblings |
| By payment service (wallets, buy-now-pay-later, delivery and ticket platforms) | 630, filter `payment_type` |
| Retention | 124734 and 232620 |

**Look-alikes to avoid.** Several US card panels publish insights with identical labels: a complete
panel (this one), a historic-only detailed panel, a panel of younger cardholders and a single-issuer
private-label panel. **347 is the detailed panel and stops on 2025-08-29**; the retention insights
576–581 (churn, retained, churned, new loyal customers) sit on the same frozen panel. Read
`tearsheet_name` and the last date in `data_library` or `discover_frameworks` before the first billed
call (`references/data-state.md`).

## Traps

1. **Every insight comes back split online and in person, and neither half is a business measure.**
   Spend (626), transactions (627), cardholders (628) and average ticket (629) all returned a
   `TRANSACTION METHOD` split on a two-entity US pull and on a single-entity quarterly pull. *(The
   earlier note said only 627 split; that no longer holds.)* The online half is card-not-present
   activity, not a company's digital, app or delivery sales: a fast-casual chain read 37% online by
   transactions. **Sum the two rows for spend and transactions, and hold that basis across every
   comparator.** Where one call returns a total and another the split, the total must equal the sum.
   **The `question` decides the split, not a filter**: with `transaction_method` unset, a question that
   names the transaction method gets the two rows, and one that asks for "online and in-person combined
   into a single total; do not split by transaction method" gets one row per period, equal to the two
   rows' sum to rounding (626, a category at `cbsa`, weekly, eight weeks, Dec 2026). Ask for the total when
   the split is not used: it halves the rows, so a long history needs half the calls. Untested on 628,
   where a total would not be a sum (trap 3).
   *Re-check:* 626 and 627 for one brand and one category, `us`, quarterly, two quarters, once asking for
   the method and once for the combined total.
2. **Ticket is summed spend ÷ summed transactions; never average 629's two rows.** For the same chain in
   Q3 2026, spend ÷ transactions gave $22.27; a plain average of 629's online and in-person values gave
   $23.28, 4.5% high, because online orders are larger and fewer. (Within one method 629 agreed with
   spend ÷ transactions to 0.5%, but deriving the ticket keeps it on the same basis as spend and
   transactions.) Spend per cardholder is spend per customer, not a ticket.
3. **Cardholders cannot be added across the split.** A person who shops both ways is in both rows, and
   no call returns an unsplit total to check against. Where a cardholder count is needed, filter one
   method (`transaction_method: ["Physical"]`) and use the same filter on spend and transactions for
   every comparator. Read cardholder counts for direction only: they move with the panel.
4. **Categories can break, and the restaurants category did.** In August 2024, in-person restaurant spend
   stepped down about 15% at US level and **stayed down**; online restaurant spend did not move. The
   year-over-year reads −8% to −18% from August 2024 to July 2025, then looks normal from August 2025
   only because it laps the lower base. So **a year-over-year inside Aug 2024–Jul 2025, and any level,
   index or two-year comparison that spans August 2024, is contaminated**. It hit places unequally:
   Phoenix read −10% to −17% year over year through it, Columbus stayed within ±6%. It shows on the
   constant panel too (in-person −13% to −16% from Q4 2024 to Q2 2025), so switching panels does not fix
   it: it is a change in how merchants map to the category, not panel churn. *(The earlier note said it
   hit every metro area and "recovered a year later"; neither holds.)*
   *Re-check:* 626 on the Restaurants category, `us` plus two metro areas, monthly from July to
   September of 2024, split by method.
   **Apparel broke too, in Q3 2024.** On two large-metro runs (Nov and Dec 2026, different metro sets) the
   apparel category's year-over-year jumped the same way in every place checked (8 of 8 on the second) in
   Q3 2024 and reversed in Q3 2025: the break pattern. Treat apparel as broken across Q3 2024 on the same
   terms as restaurants until a re-check says otherwise.
   *Re-check:* 626 on the apparel category, `us` plus two metro areas, monthly from June to October of
   2024, split by method.
5. **Check every category comparison for a break before using it**: the category's year-over-year in every
   geography in the read, month by month, split by method. A same-sign step in many places in the same
   month, places with no news included, is a break, not demand. **When a category breaks, build it from
   brands rather than drop it:**
   - Pick brands present in the subject and every comparison (national, not regional), across the
     category's main formats (for restaurants: quick service, coffee, fast casual, pizza, casual dining).
   - Probe at quarterly grain first: one call shows every brand returns rows and whether the brands share
     the break. If they share it, the basket cannot stand in; say so.
   - Break-check the summed basket in every geography, then drop one brand at a time: a claim that moves
     materially without one brand is about that brand.
   - Name it for what it is: "spending at N national [category] chains", and say what it misses
     (independent businesses).
   *(Oct 2026, a place pilot: a 14-chain restaurant basket showed no step in August 2024 in any metro
   area, and its recovery month matched restaurant foot traffic per location.)*
6. **A window that runs past the data returns a partial last week under the full week's date.** Weeks run
   Saturday to Friday and are labeled by the Friday. With data through 2026-11-25 (a Wednesday), the week
   labeled 2026-11-27 read −23% year over year against −3% to −7% for the full weeks before it. Read
   `table_max_date_implemented_date` in the response metadata and drop any period it cuts.
   *Re-check:* 627 for one brand, `us`, weekly over the latest nine weeks and the same weeks a year
   earlier.
7. **Shared-shopper insights exist for some brand pairs and not others.** Check the pair before promising
   the read, and state the fallback (the brand setup's shared-shopper instrument file).

## Never

- A dollar level compared across places, or a ZIP read as a trade area.
- The online half as digital, app or delivery sales; an average of 629's two rows as the ticket.
- Cardholders added across the split, or read as population or customers gained.
- A category comparison across a known break without the basket (trap 4 records one, as of Nov 2026).
- A ratio with any other dataset (Part B rule 12a).

## Reader sentence

*"Card spending by a large panel of US cardholders, located where they live. It shows how much and how
often people spend at a business, not what they buy there."*
