---
name: company-watchlist
description: "Use this skill when someone wants to keep an eye on a list of companies or brands week to week: set up a watchlist, re-run 'my watchlist', or ask which names on a list moved enough to need a closer look. It builds one page that flags the names whose card spend, transactions, ticket or other attached sales data moved outside their normal range, measured against the name's Carbon Arc category, and hands any flagged name to a deeper report. Not for a full read of one company against its rivals: that is company-insights-report. Not for what a listed company's quarter is tracking at: that is company-earnings-preview."
metadata:
  author: Carbon Arc
  version: '0.6.0'
---

# Company watchlist

The orchestrator for a watchlist: a saved list of 5–30 companies or brands, read every week, that answers
one question. **Did anything on my list move enough to need a closer look?** It is a monitor, not a
report: the page is the template in `carbon-arc-report-v2/watchlist/`, and nothing else goes on it.

**Three steps, in this order, before anything else:**

1. Invoke **`ca-core`**, and follow it throughout.
2. Fix the reader. A list of tickers for a fund or an equity question → read
   **`ca-core/references/readers/investor.md`**; a brand's own team watching itself and its competitors →
   **`corporate.md`**. If the request does not make it plain, ask once (ca-core §1). Record it in
   `watchlist.json` as `reader`, and on a corporate list the reader's own company as `own` (onboarding asks
   which name is theirs); both only shape each row's deep dive, never the page.
3. Read **`ca-core/references/setup-brand.md`** (the data map) and, for an investor list,
   **`setup-equity.md`**.
4. Read **`ca-core/references/watchlist-runs.md`**: the run mechanics every watchlist shares (the folder and
   the builder, grains, pull and save, fill, calibration, events, the repeat run, how the page reads,
   publishing, config). This file holds what is particular to a list of companies and brands, and the order of
   the gates; where a step is shared it points there by section (§).

**Modules this watchlist runs:** none on the page; each row hands its name to `company-insights-report`, or `company-earnings-preview` for a ticker on an investor list, as a **new run**, never inside this one (Deep dive, below). Subject angles (`ca-core` §9) do not apply to a watchlist page; an idea
for one name goes in that name's deep dive.

## Runs and the folder

Two kinds of run, setup and repeat, in one folder per list, on the shared builder (`watchlist-runs.md` §1).
Set `"package": "company"` in `watchlist.json`; its defaults (§11 there) give every row a deep dive, no 1Y
reading unless the list sets `long_line`, and card's online and in-person split at month for the
`NAME BREAK?` check. A weekly re-pull carries about five names a call.

## Setup run

**Suggest a smaller first list, once.** A first build pulls about three years of history: roughly 8 pulls
for each name and each control category, plus about 5 more per name for monthly context such as foot traffic
or ads. One hour holds about 130 pulls. So when a **new** list has more than **8 names** (more than **5** with
monthly context), suggest once, before any billed call, starting with the 8 (or 5) they most want to watch
and adding the rest later, in plain words: *"The first build pulls three years of history, so 8 names builds
in under an hour; each name added later costs only its own history."* If they want the whole list, go
ahead: a longer list takes longer to build, never fails, and the weekly refresh stays under an hour even at
30 names. Never drop a name they asked for. Names added to an existing list get no suggestion. A list under
the threshold gets no judgment about its size: you may state the planner's pull count and time as a plain fact
("the first build takes 22 pulls, about 5 minutes"), but never call the list small, quick or large, and never
suggest removing names or features (such as brand pickers) for speed. The exact count and time come from `plan`
at Gate 2.

1. **Resolve every name** with `search_entities` (free). Which node a name is read on follows the reader:
   - **Corporate list:** the **brand node**, not the ticker, when the ticker carries other brands; the
     feasibility probe shows it (one pilot ticker carried 41% more spend than its brand).
   - **Investor list:** the **ticker roll-up**, resolved on the symbol, since that is the company that
     reports. Probe the ticker and its brands together and show at Gate 1 the roll-up against the sum of
     its brands and each brand's share of panel spend (`equity-panel.md`): the row's YoY is weighted by
     panel spend, not by reported revenue. Rows are company totals, so a control is the category of the
     ticker's main format. List a multi-brand ticker's brands in its `brands`: the builder pulls and reads
     each like the ticker (same control, metrics and grains), and the expanded row gets a brand picker that
     redraws the same cards for the brand picked, with its contribution in points to the ticker's YoY on the
     spend and transactions cards. A brand never changes the row's status. Brands too small to read are left
     out; the ticker still carries them.
   - Ids are unique only within a representation: a ticker and a category can share one. The builder
     refuses a name and a control with the same id; give the control a list-local id in `carc_ids`.
2. **Build each name's data map** (`setup-brand.md`). The sales row is probed before Gate 1 with the
   standard feasibility probe, all names in one call. Names on different datasets are fine; the page never
   ranks one against another.
3. **Pick each name's control.** σ for the sales metric measures the name against a control, so a move that
   hit the whole category does not flag every name in it.
   - **Default: the name's Carbon Arc category** (`search_entities` with `category`, free), the narrowest
     one that fits its format, confirmed on the same dataset (`discover_frameworks`). Where the format has
     no category (a restaurant pilot found none for family dining), use the nearest broader one and say so
     at Gate 1.
   - **A brand basket only where the category breaks.** Card categories can break: a step in the
     category's YoY that reverses a year later (`carbonarc-mcp/references/datasets/card-panel.md`, traps 4 and 5). The builder flags
     a suspected break at Gate 3. If it is confirmed, replace that category with a basket of **at least 6
     national brands** in the same format, each resolved and confirmed on the same dataset. The builder
     refuses a smaller basket.
   - **A peers control where the category cannot serve and the list itself can.** When a category is too
     small to be a control (the builder prints `CATEGORY TOO SMALL?` at Gate 3: its level is below a name it
     controls) or does not hold the list's format, and the list has **at least 7 names in that format**,
     read each of them against the others: tag them with one `group` and give them
     `{"peers": "<group>", "label": "<what they are, plural>"}`. Each name leaves itself out, so 6 or more
     remain; the builder refuses fewer. Peers are read from the names' own pulls: no extra calls, no
     list-local ids. Say at Gate 1 why the category could not serve. *(Coffee pilot: the coffee
     category was about a tenth of the largest chain's spend and tripled over two years.)*
   - **How a basket or peers control combines its brands** (`aggregate`). **Peers default to `median`**: the
     median of the members' own YoYs, so each brand counts once and the largest one does not set every
     other name's baseline (coffee pilot: on summed spend one chain was most of the control,
     its own moves flagged up to 4 other names at once in 15 weeks of a year, and the median removed every
     one). A basket standing in for a broken category stays `sum` (its default), so it reads like the
     category it replaces; set `median` on a basket only for the same reason as peers.
   - **On a marketplace dataset, find the category control before reading a name on its own history.**
     The two marketplaces keep category sales differently (Amazon as its own insight pair, read as
     `control_insight` or `control_ratio`; TikTok Shop on the brand insights, on the category node): check
     the candidate categories, narrowest first, against each marketplace's own insights in one
     `discover_frameworks` call (`carbonarc-mcp` `references/datasets/marketplace.md`, "Category controls").
     *(Setup evals, Dec 2026: one run told a brand team Amazon had no skin-care category; another fell back
     to a household category on TikTok Shop when skin care was there.)*
   - A name with no fair control after that search is read against its own history, and the list's
     `sigmaDefinition` says which names are.
4. **Gate 1**: names, nodes, data map per name, controls, grain, what is absent.
5. **Gate 2: the standing pull list**, at three grains, for every name and every control (`watchlist-runs.md`
   §2). **Datasets differ** (beauty pilot: card weeks end Friday, marketplace weeks Saturday; a
   marketplace's category revenue is its own insight, read as `control_insight`, or `control_ratio` for a ratio
   such as price per item; a marketplace may have no daily grain): run the series probe there first. Each
   column reads to its own fill date. Run `python3 "$WL" plan watchlist.json` and show its summary, with its
   last line's call count and time at the rate limit. Gate 2 lists pulls only: events come after the data
   (step 9).
6. **Pull and save** (`watchlist-runs.md` §3).
7. **Gate 3**: coverage per name, breaks and fill: the checks every list runs (`watchlist-runs.md` §4), and
   these for a list of names:
   - **`CATEGORY BREAK?`** on a category control: if it is a break, swap that category for a 6+ brand basket
     (a short second pull list).
   - **`CATEGORY TOO SMALL?`**: a category whose last 12 months are below a name it controls is not that
     member's market; use a peers control (step 3) or a basket.
   - **`NAME BREAK?`**: a name whose own level steps 3x or more between two 8-week blocks, or whose online
     share of spend collapses or appears from almost nothing. That is a change in how the panel sees the name,
     not demand, and its YoY and σ are wrong for the year after. Confirm it, then move the name to `excluded`
     with the reason until a year has passed, or keep it and say why. *(Coffee pilot: one chain's spend stepped
     up about 40x in one month; another's online spend dropped out of the panel.)*
   - **`FILL WARNING`** reads the controls together (*pilot: every restaurant control stepped down 6–12 points
     from the same Saturday, and one snapshot could not tell late data from a real industry move*).
   - **Context data in step across unrelated names** (*beauty pilot: in-store receipts fell 25–34% for three
     brands together*) is dropped or read against its own category.
8. **Calibrate the flag lines** (`watchlist-runs.md` §5). *(Coffee pilot: 16% of a year's readings sat beyond
   ±2.0σ, and its own 95th percentile was ±2.7σ.)*
9. **Events, from the data** (`watchlist-runs.md` §6; `ca-events` for the method: a price move, a launch, a
   rebrand, a closure wave, a promotion). A marketplace's sale days are an `"all"` event on that dataset's
   column.
10. **Gate 4** (`watchlist-runs.md` §7), adding for a summed basket its drop-one range and for a median
    control the name's rank.
11. **Build**, then publish (`watchlist-runs.md` §10) and save `artifact_url`.

## Repeat run

As in `watchlist-runs.md` §8. Then, in chat, name the flagged names with a deep dive ready, one line each (the
metric, its σ, when the move began), and offer to start one; on a yes, start it as a new run from that row's
`deepDive.prompt` (`build ... --json <file>` writes it; the builder also logs `DEEP DIVE` per flagged name).
One report at a time: each is a run of its own, with its own gates.

## How the page reads, for a list of names

The page is as `watchlist-runs.md` §9 describes. What a list of companies and brands adds:

- **Controls**: a category, a 6+ brand basket where the category breaks, peers (the other names in the same
  `group`, median by default), or the name's own history where no control is fair. `meta.rangeLabel` is
  `vs normal`, and `sigmaDefinition` says which metrics use which.
- **Context metrics** (foot traffic per location, ad count) are shown, never flagged. Foot traffic is read
  per location only (`datasets/foot-traffic.md`).
- **The builder's checks for names**, each writing a row note only when it changes how the row reads:
  - *One brand driving a basket* (summed baskets only): dropping one brand moves the row across a line.
  - *Rank among peers* (median controls): the name's place among its members on 4-week YoY, and their median.
    Dropping one brand barely moves a median, so a median control gets the rank instead of the drop-one note.
  - *Category break* on a category control, and `CATEGORY TOO SMALL?` and `NAME BREAK?` at Gate 3.
  - **One note per row**: a lapped year before a one-brand dependency or a rank.
- **Compare treats every name alike**: no line or color for the reader's own brand.
- **Title**: `meta.title` is a short list name, written by you from the list, never "<brand> and
  competitive set" (too presentational for a monitor): e.g. "Athletic apparel watchlist", "Coffee watchlist",
  "GLP-1 drug watchlist". Name the space the list covers, not the reader's company; "Retail watchlist" only
  when the list really spans retail.
- **1Y** is off on a company list unless `long_line` is set (`watchlist-runs.md` §9, §11).

## Deep dive

Every open row ends in one block that hands the name to a full report as a new run:
`company-insights-report`, or `company-earnings-preview` for a ticker on an investor list (`deep_dive` on a
name overrides, within `deep_dive_reports`). Never a single module: a reader who wants to dig in wants the
whole read, anchored on what made them look. A flagged row's report is anchored on its **inflection**,
which the builder dates off the row's own weekly σ series: when the flagged metric with the largest σ crossed
the flag line, when the move began (the last week before that under 1σ), and the weeks to search for the
events behind it, from 27 days before the week it began (each week is a 4-week window) to the cutoff, **and
the same weeks a year earlier** (a YoY move can come from last year's comparison). Events already in `events`
that fall there are listed. The prompt asks the report to start from those events and read the rest around
them, and carries the list's competitors, the control, the two-year note and the Data note. It also says how
much of the move is the control: from the week the move began, the name's own YoY change against the
control's (`composition`), in one of three cases (they moved apart, the same way, or the control by more), and
whether the report should test the set as well as the name. A normal row's deep dive has no anchor. The page
copies the prompt; it cannot start a run. `reader` and `own` shape only the prompt, never the page.

## Config, for a list of names

The shared fields are in `watchlist-runs.md` §11. A list of names adds: `reader` (`corporate` or
`investor`; an investor list sends tickers to the earnings preview); `own` (a corporate reader's company,
named in each deep dive's prompt); `brands` per name (investor lists: `[{"id", "name"}]`, pulled at every
grain like the names, shown through the row's brand picker; set each brand's representation); `deep_dive` per
name (overrides which report its row hands to: `company-insights-report` or `company-earnings-preview`);
`controls` as `{"category": id}`, `{"basket": [6+ ids]}` or `{"peers": "<group>", "label": "..."}`, with an
optional `aggregate` of `sum` or `median` (peers default to `median`, baskets to `sum`; a peers control also
takes `exclude_self`, default true); `group` per name, for a peers control; `aggregate` per insight where it is
not `sum` (a store count is `mean`). The online and in-person split at month (`split_grains`, the company
default) feeds the online-share `NAME BREAK?` check.
