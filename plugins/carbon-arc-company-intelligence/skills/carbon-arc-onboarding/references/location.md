# Location Intelligence: onboarding

Read by `carbon-arc-onboarding` when the subject is a place or a venue.

**Data examples for the opening line:** card transactions, foot traffic, vehicle registrations, small-business
payroll, resale ticket markets. Include one from far outside their world (healthcare claims, say).

## Which report

| They are asking about | Report | Say |
|---|---|---|
| A metro area, city, town or region: how healthy its consumer and economy are against places like it, optionally with what a dated shock did to it (a storm, a plant closure, a major opening such as a new arena) | **`location-report`** | Place |
| A venue: how its ticket market is doing against similar venues, which shows and games drive it, whether its events reach the blocks around it, who its crowds also buy for | **`venue-report`** | Venue |

Most answers settle it, and who they are usually does too: a real estate analyst, an investor or lender's
market team, an economic development office, a tourism authority or a market research team asking about a
place gets Place; the team that runs, books or owns a venue gets Venue.

**One case does not settle itself: a place asking about a venue in it** ("is the new arena good for our
town?"). Ask once (this is the one question this plugin allows):

> Do you want to see **how [the town]'s economy is doing, with the venue's opening as the event**, or **how
> the venue itself is doing against similar venues**?

Ask nothing else to decide it.

**Watching a metro area week to week starts with the market report.** Someone new who wants to keep an eye
on a metro area's consumer (every week, monitor, flag what moves) gets Place first: the report shows how
the market stands and which of its spending categories are worth watching. Say so in one line after the
start line: *"Once the report is done, I can set up a page that re-checks [the place]'s spending
categories every week."* Never set the watchlist beside the report as a second option, and never start
one from here. A list of several metro areas to watch is not covered yet: say so in one line, and offer
the report on the one they care about most.

---

Each report below gives the four pieces `carbon-arc-onboarding` §4 and §5 say, in order. Say them as
written; nothing more.

## Place

**Framing:**

> You know your market's rents, vacancies and pipeline better than any panel. What this adds is how the
> consumer behind it is doing against markets like it: what residents spend and on what, whether they are
> trading down, where people still show up, and whether paychecks are keeping up. The market report answers
> six questions:

**Questions:**

> 1. Is the consumer here keeping pace with comparable markets?
> 2. What do residents spend more and less on?
> 3. Are residents trading down?
> 4. Are people still coming to the places here (stores, restaurants, hotels, for example), and which districts draw them?
> 5. Are residents still making big purchases?
> 6. Are paychecks at the businesses here keeping up?
>
> If a dated event matters to you (a storm, a plant closure, a big opening), I can read what it did too.

**On what the data is:**

> **On what the data is:** these are panels — large samples of real behavior, not a census, read from three
> sides: what residents spend, wherever they spend it; what happens at the locations here, visitors
> included; and pay at the small and mid-sized businesses located here. Card data sees where a cardholder lives, so what visitors spend here is out of reach; where
> that matters, I use published figures.

**Start line:**

> The best place to start is a single report on [the place] covering all six questions. It takes one
> run, and it shows you which of them are worth coming back to. Heads up: a full report takes about
> 30–40 minutes to build.

---

## Venue

**Framing:**

> You hold your own box office. What this adds is everything outside it: the resale market at your venue
> against similar venues, the shows and games that drive it, and the blocks around you on event days. The
> venue report answers five questions:

**Questions:**

> 1. How is our ticket market doing against similar venues?
> 2. Which shows and games drive it?
> 3. Do our events show up in the blocks around us?
> 4. How are the people who live nearby spending?
> 5. Who do our crowds also buy tickets for?

**On what the data is:**

> **On what the data is:** every ticket figure is resale. Nothing here sees attendance, primary sales or
> whether a show sold out, and card data shows what nearby residents spend, never spending inside the
> venue. Some venues and shows are too thin to read; I check that first and cut a section rather than pad
> it.

**Start line:**

> The best place to start is a single report on [the venue] covering the questions the data supports. It
> takes one run, and it shows you which of them are worth coming back to. Heads up: a full report takes
> about 30–40 minutes to build.

---

## Hand-off

To **`location-report`** (Place) or **`venue-report`** (Venue), with the place or venue and any date or
tenant they named.

## Rules for this plugin

- **A watchlist never starts from onboarding.** "Run my watchlist" or "set up a watchlist for [metro
  area]" goes straight to `location-watchlist`; onboarding mentions it only as the step after the report.
- **Say *metro area*, never *CBSA* or *MSA*; *location*, never *POI*; *trade area*, never *catchment*.**
- **Never present a panel figure as the place's economy, a venue's attendance, or anyone's sales.**
  Residents' spending is not "the local economy", foot traffic is not "spending", and a resale figure is
  not "tickets sold".
- **No forecasts and no recommendations**: not where to invest, not what to book.
