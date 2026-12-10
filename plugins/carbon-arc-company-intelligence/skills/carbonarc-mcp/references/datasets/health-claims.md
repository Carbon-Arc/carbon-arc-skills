# Health claims: open and closed

> Part of `carbonarc-mcp`, listed in `references/dataset-notes.md`. Read before the first pull on any
> claims insight: how a drug or procedure is trending, its share of market, or what payers pay for it.
> Checked against live data on 2026-11-24. Each trap ends with a one-call re-check, because these facts
> have a shelf life.

---

## Which dataset

| Tearsheet | Use it for | Never for |
|---|---|---|
| **Medical & Pharmacy Open Claims** | Recent volume, growth and share of market for drugs, procedures and services. Weekly; national by default, down to ZIP only after the geography test | Dollars: its charges are what the provider asks for, not what is paid. Splitting Medicare from commercial on medical claims. Any mix across plan types |
| **Healthcare Closed Claims** | What payers allow and pay: cost, price, differences by plan type. Volume back to 2024, and a second check on open claims | The latest months. The market's payer mix. Anything below state |
| **Medicare Claims & Commercial Price Transparency** | **Do not use.** Frozen since June 2025 (insights 17588–17593 and its pricing topics) | Everything |

**Claims are read at the national level by default.** Plan every claims read as US-only, and say so at
Gate 1. A state, metro or ZIP read is allowed only after it passes the geography test below, run on that
geography for that series. Both datasets add and lose providers or contributors place by place, so a
local series can triple or empty out while the US series stays clean.

**The geography test** (one call per series, before any local pull goes on the Gate 2 list): pull the
series monthly over the whole window **at the geography and at US in the same call**, plus office visits
(63031, `pcodecategory` 116) at that geography for open medical claims. The local read passes only if:

1. **No step of 50% or more between consecutive quarters** that the US series does not show.
2. **The geography's share of the US series holds steady**, within about a fifth of its average across
   the window.
3. **For open medical claims, the series moves with local office visits.** A step in both is the panel
   gaining or losing a provider, not demand.
4. **No known hole falls inside the window** (pharmacy April–June 2025, open trap 5).

If it fails, read the US level only, and say in one clause that the local panel is not stable enough to
read. Show the test's result at Gate 3. A pass makes the place readable only as its own trend over time,
never as a level against another place.

**Never publish a mix across plan types.** A split of volume by line of business (what share of a
drug's fills are Medicare, Commercial or Medicaid; how that split differs between brands; how it moved;
which plan type "drives" a change, meaning each one's share of total growth) is
true of the market only if each plan type entered the panel in its real-world proportion, and neither
dataset is built that way. Open claims sees the plan types its PBMs and providers happen to process; closed
claims sees the plan types its contributors insure (about 42% Medicaid). So no chart, table, finding or
subject angle (`ca-core` §9) may rest on shares across plan types, even when the rows add back exactly to
the total. Adding back proves the split is complete, not that it is representative. Plan type stays
usable as a **filter**, compared only within itself:

- one plan type's trend over time ("Medicare fills of each brand, quarter over quarter"); several plan
  types' growth rates may sit side by side, each computed within itself, never summed or weighted;
- brands' share of market **within** one plan type ("among Medicare fills, each brand's share");
- price or cost per claim by plan type, read side by side (closed claims).

*(Nov 2026: a drug-maker report charted "Medicare is now 44% to 59% of each brand's fills" from open PBM
fills. The rows added back to each brand's total, which made the chart look sound; it was withdrawn.)*

**Anchor volume and share on open claims; closed claims is the delayed second source.** Read the two side
by side, never added or divided (Part B rule 12a). When both move the same way by a similar amount, that
is the corroboration. When they disagree, check closed claims for a contributor change first (closed
trap 1).

---

## Open claims

**Consistent panel only. Never the core panel** (house rule, Nov 2026). The core topics carry the same
insight labels, so confirm `topic_label` says "Consistent Panel" before any pull. Core look-alikes to
avoid: 604, 45513, 45521, 63027, 83454, 116022, 116030, 237315, 237327, 237363.

| Question | Topic (consistent panel) | Insights | Entity representation |
|---|---|---|---|
| A pharmacy-filled drug: volume, growth, share | Pharmacy Claims – By Drug | 237309 claim count · 237310 patient cost · 237311 average patient cost · 237312 ingredient cost · 237313 average ingredient cost · 237314 units dispensed | `product` |
| A drug given in a clinic (infusion, injection by a clinician) | Open Medical Claims – By Drug | 45525 claim count · 45526 total charge · 45527 average charge · 45528 units billed | `product` |
| A device-based procedure (hip or knee replacement, valve replacement, glucose monitors…) | Open Medical Claims – By Medical Segment | 45517 claim count · 45518 total charge · 45519 average charge · 45520 units billed | `medicalsegment` |
| Broad service volume (office visits, imaging, labs, surgery by body system) | Open Medical Claims – By Macro Category | 63031 claim count · 63032 total charge · 63033 average charge | `pcodecategory` |
| Volume by condition, or by age group or sex | Open Medical Claims – By Diagnosis | 237367 claim count · 237368 total charge · 237369 average charge · 237370 units billed | `diagnosis` (ICD-10 category) |

The consistent topics by payer (116034), provider organization (116026) and pharmacy (237321, 237333) are
also attached; they have not been checked by the house, so read their tearsheet first.

**Call shape.**
- **Pharmacy: always pass `source_type: ["PBM"]`.** Never the clearinghouse feed: it carries about 1/18 of
  the PBM volume, fell through most of 2024, and has lost about half its pharmacies.
- **Pharmacy or medical for a drug: pull both once**, US by quarter, and use the side that holds nearly
  all the volume. A clinic-infused cancer drug showed about 50,000 medical claims a quarter against about
  300 pharmacy fills. A drug with real volume on both sides is read on each side separately, never added.
- **Medical segment covers only about 23 procedures.** `get_entities_from_insight` on 45517 with
  `medicalsegment` lists them. Anything else goes to macro category or diagnosis.
- **A split comes back one row per value** when the filter lists every value
  (`line_of_business: [...all values...]`). Check that the rows add back to the unfiltered total before
  using them.

### Open claims traps

1. **Use 2025 onward; the first valid year-over-year is 2026 against 2025.** PBM pharmacy fills fell
   98–99% in June and July 2024 for every drug checked, were partial in August, and ran 25–50% low through
   December. The house rule applies to medical claims too.
   *Re-check:* 237309, PBM, `us`, monthly 2024 for any high-volume drug.
2. **Medical `line_of_business` files Medicare Advantage under Commercial.** Among patients aged 80 and
   over with hip osteoarthritis, 45% of 2025 claims were labeled Commercial, and the largest Medicare
   Advantage carrier's Medicare Advantage claims came to a tenth of its commercial claims. **Never split
   Commercial from Medicare or Medicare Advantage on medical claims.** Original Medicare and Medicaid read
   directionally. For an age split, use the diagnosis topic's `generation` filter instead.
   **Pharmacy `line_of_business` is sound as a filter:** its rows add back to the total exactly, a drug
   used mostly by people over 65 reads 80% Medicare, and the values that carry volume are Commercial,
   Medicaid and Medicare. Its shares across plan types are still not the market's (see "Never publish a
   mix across plan types").
   *Re-check:* 237367 for hip osteoarthritis, `generation: ["Silent Gen (1928-1945)"]`, by
   `line_of_business`, one year.
3. **Recent periods are incomplete for longer than the tearsheet's four weeks.** Medical runs about
   **two months** behind: office visits were flat year over year, then −11% and −23% in the last two full
   months. Pharmacy runs about **one month** behind: the latest full month read 25–40% low. Drop those
   periods. Show any recent move against office visits (63031, `pcodecategory` 116) over the same weeks.
4. **Medical geography is the provider's address, and the panel's providers are unevenly spread.** One
   state had more hip-replacement claims than California, a small state had 16, and one metro tripled in
   a quarter when a provider appears to have joined. **Read medical at US level.** A place is read only
   after it passes the geography test, and then only as its own trend over time.
5. **Pharmacy geography has a hole: state and metro rows are close to empty for April and May 2025, and
   partial in June 2025**, while the US total is complete. No state or metro comparison of April–June
   2026 against 2025.
   *Re-check:* 237309, PBM, by `state`, monthly March–July 2025, for three large states.
6. **Charges are what the provider asks the payer.** The average charge per hip-replacement claim was
   about $15,000–18,000, against about $7,000 allowed in closed claims. Use a charge only as a
   same-procedure year-over-year direction, never as dollars, spend, revenue or price.
7. **Two silent failures.** An entity can pass `discover_frameworks` and return zero rows with no error
   (a provider organization on the by-payer topic did). The diagnosis topic returns one row per full
   ICD-10 code: sum them, and keep the window short enough to stay under the row cap
   (`references/pull-sizing.md`).

---

## Closed claims

Only a core panel exists, and that is fine here. Closed claims come from the insurers who contribute
them, so each contributor's members are seen in every care setting, and the series has no 2024 break: it
can compare against 2024.

| Topic (core panel) | Insights | Entity representation |
|---|---|---|
| Closed Healthcare Claims – By Drug | 222032 total allowed · 222033 total paid · 222034 paid claim count · 222035 total units · 222036 average allowed · 222037 average paid | `product` |
| Closed Healthcare Claims – By Medical Segment | 222038 total allowed · 222039 total paid · 222040 paid claim count · 222041 total units · 222042 average allowed · 222043 average paid | `medicalsegment` |
| Closed Healthcare Claims – By Macro Category | 222044 total allowed · 222045 total paid · 222046 paid claim count · 222047 total units · 222048 average allowed · 222049 average paid | `pcodecategory` |

Filters: `payer_lob` (COMMERCIAL, MEDICAID, MEDICARE, MEDICARE SUPPLEMENT, UNSPECIFIED),
`service_setting`, `state`. Resolutions: `us` and `state` only. Data ends about two and a half months
before today.

### Closed claims traps

1. **A contributor joining or leaving looks like a change in volume, and it happens in January.** In
   January 2025, Medicare Supplement claims fell about a third. In January 2026, Commercial fell 10% for
   an anticoagulant and 18% for hip replacement while Medicare stayed flat. That turned a procedure that
   was growing in open claims into one that was falling in closed claims. **Always split by `payer_lob`
   and read trends within one line.** Before any year-over-year read, check the January boundary in two
   unrelated series: a step in both is a contributor change, not demand. Medicare has been the most
   stable line.
   *Re-check:* 222034 for a widely used drug, by `payer_lob`, quarterly across the latest January.
2. **The payer mix is the contributors' mix, not the market's.** The dataset is about 42% Medicaid. An
   anticoagulant read 17% Medicaid here against 4% in open PBM claims. Never present the split as the
   market's payer mix, and never compare drugs or brands on it ("Never publish a mix across plan types").
3. **Settlement lag.** Pharmacy counts settle in about one month and medical counts in about three. Dollars
   take four to six months (tearsheet). The final month is a stub, since data ends on the first of the
   month: drop it.
4. **Always filter `service_setting`, because the drug topic covers both benefits.** A pharmacy-filled
   drug is 99.98% `RX`. A clinic-given drug splits about 70% `OUTPATIENT` and 29% `PROFESSIONAL`, and one
   administration can produce a line in each, so count one setting for volume.
5. **Allowed per claim is a price index, not a unit price.** It is gross of manufacturer rebates, and a
   claim mixes 30- and 90-day fills. Read it within one drug, one payer line and one setting. Paid sits
   below allowed; the gap is the member's share. **Compute it as total allowed ÷ paid claim count** (for a
   drug, 222032 ÷ 222034, same filters), not from the average insight: the two agreed within 0.5% for a
   pharmacy-filled drug, but the average can be an average of sub-group averages, which drifts on a broad
   procedure category. A GLP-1 drug's allowed per claim moved from about $1,135
   to $1,194 (commercial), $1,268 to $1,383 (Medicare) and $893 to $982 (Medicaid), 2024 to mid-2026.
6. **State is where the contributors are, not where people are.** One Midwest state had 14,000
   hip-replacement claims in 2025, against about 1,000 in a far larger Southern state. A state is read only
   after it passes the geography test, and then as its own trend over time, within one payer line.
7. **A paid claim is one service line,** not one patient or one episode of care. Enrollment and
   per-member figures are in the catalog but are not available through the MCP.

---

## Reader sentences

- **Open claims:** *"Claims submitted by a fixed group of providers and filled through pharmacy benefit
  managers. They show direction and share within that group, not national totals."*
- **Closed claims:** *"Settled claims from the insurers who share their data. What each plan type pays is
  reliable; volume moves when an insurer joins or leaves."*
