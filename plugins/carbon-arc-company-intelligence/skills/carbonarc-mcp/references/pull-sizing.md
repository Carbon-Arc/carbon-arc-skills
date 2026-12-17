# Pull sizing and cost

> Part of `carbonarc-mcp`. Read when building the Gate 2 manifest, and before any pull covering more than one entity or finer than quarter grain.

---

## The result-set cap — an oversized pull is worse than a failed one

**A pull whose result set exceeds what the MCP returns inline comes back as generated prose instead of rows.**
The call still bills, the response still looks like an answer, and the prose is not reliably derived from the
data. This is the one failure mode that does not announce itself: no error is raised, and the narrative reads
like a finding.

The cap is on the size of the returned result, so it is driven by **rows, not entities**: entities x periods x
any dimension the framework adds. A pull crosses it either by listing many entities or by asking for a fine
date resolution over a long window.

- **Size the pull before sending it.** Entity count x period count, doubled if the insight carries a component
  dimension. **Batch to roughly 100 rows**, which keeps you clear of the cap with margin.
- **Coarsen the grain before you drop entities or shorten the window.** A comparison set has to stay
  intact and history is what the analysis is for, but grain is usually negotiable: `quarter` costs a third
  of `month` in rows and answers most trend questions identically. *Verified Sep 2026:* four entities x 76
  months crossed the cap and came back as prose; **the same four at `quarter` returned a clean, fully
  labelled table**, and the coarser grain also suppressed month-level noise that had been tripping the
  panel-break gate 15 times on the same series. Only after coarsening does splitting by entity earn its
  place — several small pulls return real rows, cost less in total, and preserve the history.
- **A returned table missing a column you did not ask it to drop is a cap symptom.** The summarizer
  commonly strips the **date column** while leaving the value columns, so the table looks complete and is
  silently unlabelled. Reconstructing dates from row order works only if the row count matches the stated
  span exactly; if it does not, do not guess — re-pull coarser. Either way, record in the run notes that
  the dates were reconstructed rather than returned.
- **If prose arrives where a table was expected, discard it entirely** and re-pull smaller. Never mine the
  summary for figures and never quote it. Non-negotiable 1 applies: nothing in it was retrieved.

**Retention is sized by its own rule.** At `quarter` grain one call takes up to eight starting quarters
(about 60 rows, each starting quarter followed through the latest closed quarter). At `month` grain one
call takes **one starting month only**: a longer window comes back as a summary with a cut-down table.
The by-generation variants return every generation in one call: about 70 rows for one starting month a year back,
about 25 rows per starting quarter, so eight starting quarters need **one generation per call**, through
the `generation` filter (about 45 rows).

**The limit is on the response's size, not its row count.** Row width depends on the dataset: how many
columns it returns (a transaction-method or place column adds one) and how long its names run. So a row
count proven on one dataset says nothing about another, and ~100 rows is the safe default for any dataset
nobody has tested. *Tested Dec 2026, card spend (insight 626), weekly, one metro area, five short columns:*
165, 198 and 242 rows all returned complete tables, with no summary, and every value matched earlier
96-row pulls exactly; 242 rows of that shape is roughly 25,000 characters. The same day, a US-level weekly
pull (165 rows) and monthly pulls at the metro area and the US (four categories x 36 months, 144 rows, one
combined row a month) also came back whole, and each combined month equalled the online and in-person rows'
sum.

*Tested Dec 16 2026, US level, brand and app rows (8 billed calls):* card spend and transactions weekly, two
brands x 165 weeks (330 rows); card spend monthly with the online and in-person split, four brands x 36 months
(288 rows); card spend daily, nine brands x 15 days (135 rows); convenience-store POS spend weekly, one brand x
165 weeks; Amazon revenue weekly, one brand from its first week (151 rows); app users weekly, one app (two rows a
week, Android and iOS: 314 rows). Every one came back complete. The 330-row card table matched a same-day
8-week pull exactly; POS, Amazon and app values matched earlier saved pulls exactly. **Past about 250 rows the
response changes layout but still carries the table**: a written summary above it ("We were unable to return
the underlying Data in this chat..."), a `VALUE` header, and thousands separators in IDs and values
(`34,561`, `2,568,116.94`), at full precision (the raw layout prints six significant digits, `1.21519e+07`). It
kept the entity ID column where the question asked for "entity ID" and dropped it where it said only "entity".

The watchlist engine sets rows per call per dataset and location resolution (`TESTED_ROWS` in
`build_watchlist.py`, from these tests: card 330 at US level, POS 170, Amazon revenue 170, app users 165 periods;
anything untested 96; a list's own `rows_per_call` wins), its `save` reads both layouts, and it refuses a
response with a period missing, which is how a cut-short table shows itself. A larger row count for another
dataset, or the same dataset at another resolution (a metro row carries a metro-name column), needs its own
test.

Carbon Arc puts the practical limit at roughly **50 pages of output**; batching to about 100 rows stays well
inside it. Past the cap the prose is unreliable and the tables it does emit sometimes lose their labels
entirely. *Observed Sep 2026:* a pull of eleven entities x 56 months x a two-value component split (about
1,200 rows) crossed it, cost roughly twenty times a single-entity pull, and returned a summary that named the
wrong leader and reported the row count as a transaction count. Single-entity pulls of 44 to 134 rows returned
clean tables throughout the same run.

## Cost

Billed calls are not uniform, and the spread is wide enough to plan around: a wide affinity pull
(tens of thousands of rows across hundreds of partners) has cost several times a multi-entity series
pull, and many times an ordinary single-entity series. These rules shape how you pull; they are never
turned into a figure for the user (see Gate 2).

- **Pull a wide, expensive insight once at the finest grain you will need, then slice every window out of
  it in code.** Re-pulling to change a window is the most common way to pay twice for a chart that was
  already in hand.
- **Discovery is free.** `search_entities`, `search_insights`, `ontology`, `data_library`,
  `get_filter_options` and the `get_*` traversals cost nothing. Any question you can settle with those,
  settle there first — most failed billed calls in practice are answerable by a free `get_filter_options`.

A call that is slow rather than large is a different problem: see `troubleshooting.md`.
