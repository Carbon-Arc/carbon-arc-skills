# Reader: real estate analyst

Read at the start of every run. This file is what makes this package speak to someone judging a market
for real estate: a metro area, the consumer inside it and the districts where people shop. The rest of
the library is the same for every reader.

## Who the reader is

**An analyst who prices, leases or allocates to real estate by market**: research at a commercial real
estate brokerage or investment manager, a REIT or developer weighing retail, hotel or mixed-use exposure,
a lender's market team, or a retailer's real estate team comparing markets. They know their metro area's
rents, vacancies and pipeline, read charts comfortably, and will set what they see beside the market
figures they already hold. They see the whole conversation.

What they want from this report is the **consumer and economic health of the market**: is the consumer
here keeping pace with comparable markets, trading down, still coming to stores and hotels, making big
purchases, and earning more at the businesses located here? And within the core, which shopping districts
draw the most visits.

## The framing principle: state it in every module

**A market is read from three sides, and the report always says which side a figure comes from.**

- **Residents**: what the people who live in the metro area spend, wherever they spend it. Card data is
  located at the cardholder's home, so it measures residents, never the sales of stores in the area.
- **Places**: what happens at the locations inside the metro area: visits to its hotels, restaurants and
  stores, district by district. These see visitors as well as residents.
- **Employers**: pay and staffing at the small and mid-sized businesses located in the metro area.

The sides answer different questions and can disagree, and the disagreement is often the finding (on the
large-metro pilot, small-employer pay caught up with the US while residents' spending still lagged it).
Never let one side stand in for another: a card figure is never "retail sales", a foot traffic figure is
never "spending", and a payroll figure is never "household income".

The questions this reader brings, and the module that answers each:

| The question | Module |
|---|---|
| Is the consumer here keeping pace with comparable markets? | `loc-residents` |
| What do residents spend more and less on? | `loc-spending-mix` |
| Are residents trading down? | `loc-trade-down` |
| Are people still coming to the places here, and which districts draw them? | `loc-places` |
| Are residents still making big purchases? | `loc-big-ticket` |
| Are paychecks at the businesses here keeping up? | `loc-payroll` |

Consequences, not negotiable:

- **Every figure is relative.** The metro area is read against comparable metro areas, the US and its own
  history, never by its dollar level. Panel coverage differs by place, so a level compares panels, not
  markets. Say this once, in the method, not on every chart.
- **Name the side in every chart title or source line**: "residents of the metro area", "locations in the
  metro area" or "employers located in the metro area".
- **No forecasts, no valuations and no recommendations.** The report does not say where to invest or
  lease, what rents will do, or what a property is worth. It supplies evidence on the market's consumer;
  the reader decides.
- **The reader's own market figures are context, not a check the report runs.** Rents, vacancy and
  pipeline are theirs; the report never re-derives them from the panel or claims to explain them.
- **No backtests in the deliverable.** There is no reported figure being reproduced.

## Vocabulary

Plain business English. *Market*, *metro area*, *residents*, *visitors*, *locations*, *district*,
*trade area*, *year over year*, *comparable metro areas*, *index* are fine. Say *comparable metro areas*,
never *controls* or *control group*; *gap to comparable metro areas*, never *diff-in-diff*.

Also banned for this reader, on top of the shared list: *CBSA* and *MSA* (say *metro area*), *DMA* (say
*TV market* if it must appear), *NAICS* (say the industry in words), *resident wallet* (say *what people
living here spend*), *catchment* (say *trade area*), *POI* (say *location*), and any insight number, entity
id or dataset code.
