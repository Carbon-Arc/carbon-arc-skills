# Dataset notes: which datasets have house notes

> Part of `carbonarc-mcp`. Read before the first billed pull on any dataset, and look the dataset up by
> the `tearsheet_name` that `data_library` returns.

Most datasets need no notes: read the dataset's `data_library` tearsheet and apply the gates in this
skill. A dataset is listed here only when it has a known trap that produces a wrong number that still
looks right. When a dataset is listed, read its notes before you choose an insight: they say which
insights to use, which to avoid, and how to read what comes back.

| `tearsheet_name` | Notes | Checked |
|---|---|---|
| Medical & Pharmacy Open Claims | `datasets/health-claims.md` | 2026-11-24 |
| Healthcare Closed Claims | `datasets/health-claims.md` | 2026-11-24 |
| Medicare Claims & Commercial Price Transparency | `datasets/health-claims.md`: **do not use** | 2026-11-24 |
| SMB Workforce | `datasets/smb-workforce.md` | 2026-11-30 |
| Credit Card – Health Spend | `datasets/health-spend.md` | 2026-11-28 |
| Vehicle Registration | `datasets/vehicle-registration.md` | 2026-11-28 |
| Foot Traffic | `datasets/foot-traffic.md` | 2026-11-28 |
| Credit Card – US Complete Panel | `datasets/card-panel.md` | 2026-11-29 |
| Amazon Marketplace Intelligence | `datasets/marketplace.md` | 2026-12-16 |
| TikTok Shop | `datasets/marketplace.md` | 2026-12-16 |

## A dataset with no notes

Before planning on a dataset that is not listed, answer four questions from its tearsheet. They take a
minute and catch most of the traps the notes above record.

1. **What had to happen in the world for a row to exist?** Narrowly: "a financed transaction at an
   enrolled provider" is an answer; "dental spend" is not.
2. **Who chose to be in this panel, and can they leave?** If anyone chose, counts and totals partly
   measure the choice.
3. **What does a zero mean?** Complete the sentence *"no rows in this ZIP means ___"*. Anything other
   than "nothing happened" means every absence on the page needs a label.
4. **What is it selected toward?** Name it, then name which statistic it distorts and which divides it
   out.

**Use each dataset at the statistic its construction supports, and describe it by what it counts.**
Where participation can change, counts and totals move with participation and are not publishable;
within-period averages and shares divide it out. A field name is a label, not a definition. If the
answers turn up a trap that would give a wrong number, say so in Method; it is a candidate for notes here.

## Other places that hold dataset facts

- `references/data-state.md`: traps in the catalog itself (look-alike insights on frozen panels, listed
  insights with no rows, spend on a sibling brand node).
- A report package's `ca-core/references/instruments/`, when installed: how a report reaches and uses a
  dataset for its subject (routes, recipes, which tab reads it). Facts about the dataset itself live in
  the notes above.
