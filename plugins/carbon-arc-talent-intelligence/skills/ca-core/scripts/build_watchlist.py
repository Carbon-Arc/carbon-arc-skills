#!/usr/bin/env python3
"""Build a Carbon Arc watchlist page from pulled series and a list config.

Usage (a watchlist is one folder: watchlist.json, data/week|month|day/, snapshots/, pulls/):
  python3 build_watchlist.py plan      WATCHLIST.json [--as-of YYYY-MM-DD]  this run's pull list -> pulls/<as_of>.json
  python3 build_watchlist.py save      PLAN.json INDEX RESPONSE.txt         one call's response -> its CSV in data/
  python3 build_watchlist.py calibrate WATCHLIST.json                       the list's flag lines -> its "calibration"
  python3 build_watchlist.py build     WATCHLIST.json [OUT.html] [--json OUT.json]
  (python3 build_watchlist.py WATCHLIST.json OUT.html still builds.)

A refresh is plan -> one framework_to_insight call per planned entry -> save each response -> build. The plan
re-pulls the newest 8 weeks and 2 complete months every run, so late-arriving data is replaced; within a grain
folder, files are read in name order (named <pull date>_<insight>_<grain>.csv), so the newest pull wins.

Which plugin a list belongs to: config "package", "company" (default) or "location". It only picks the defaults
below (PACKAGE_DEFAULTS); every behavior reads its own setting, and a list's own setting wins:
  setting            company                                            location
  deep_dive_reports  company-insights-report, company-earnings-preview  none (rows carry no deep dive)
  long_line          none (no 1Y reading)                               2.0 (the 1Y flag and the page's 1Y switch)
  split_grains       month (the online-share check)                     none (one combined row at every grain)
  row_noun           names                                              categories (the builder's own sentences)
  pull_grains        week, month, day                                   week, month (no month to date)

Places (a Location list reads one metro area's categories against the same categories in the US): config
"places" names each place with its location_resolution and filters, e.g.
  "places": {"Metro": {"location_resolution": "cbsa", "filters": {"cbsa_name": ["<name>"]}, "label": "<label>"},
             "US": {"location_resolution": "us"}},
  "place": "Metro",                     every entity's place unless entity_places says otherwise
  "entity_places": {"9000817": "US"},   a list-local id read elsewhere; "carc_ids": {"9000817": 817} maps it
so a row and its control are one Carbon Arc entity under two list ids. Every call is at one place; save refuses a
row outside the call's filters, and two rows for one entity, date and method. A list with no places reads
everything at "location_resolution" (default "us"). A name that is a control category's entity is pulled as a
category, and gets two break checks of its own (its series, and its level against its control's).
"pull_alone": [list ids] puts each in a call of its own (entities a shared call drops with no error).
"rows_per_call": {insight: rows} lets a dataset's calls run past the default ~96 rows; the MCP's limit is on the
response's size, so set it only for a dataset tested at that size (card 626 and 627 at 170). save refuses a
response with a period missing between an entity's first row and the window's end, whatever the size.

A total control (a Location list's spend and transactions): {"total": <id>, "label": "..."} names a place's
total card spending (the US node, "representations": {"<id>": "country"}, or a metro-area node, "cbsa"). Every row
is read against the total less every category on the list scored against it (spending outside the list), period
by period (TotalLess), each category taken off at the total's place: a metro row read against the US total takes
off its "national" US category, never itself. One listed row's move (gas prices) cannot move another's benchmark; "less": "row" reads each row
against the total less itself instead (the rest of the whole wallet; a large listed move then shows, the other
way, on every other row). A ratio is the total's numerator less the parts' over its denominator less theirs. Per name, "control_for": {metric
key: control name} reads one metric against another control (ticket against the same category in the US),
and "national": the name's US category control. Tail {"what": "national_gap", "total": "<US total control>",
"format": "text"} writes the same gap built in the US ("+5.1 pts"), so a reader can tell a national move from
the place's own. Setup checks: TOTAL CHECK (a row at or above its total, the rows together at or above it, a
row's share of it stepping 1.5x against a year earlier: the total is not built like its rows; or spending outside
the list under 30% of the total: too thin a benchmark), TOTAL SHARES
(each row's median share, for Gate 3), TOTAL BREAK? (the total's own series), and UNEQUAL BREAK? against the
total less its parts. A total some name is scored against decides the late-data warning alone. Company lists
never name these fields and run as before.

Standard library only. Reads the CSVs a watchlist run saved (one row per date x entity x insight, with an
optional transaction_method or platform column that is summed; card is pulled as one combined row per period
except at month, see split_call), computes every number the template shows,
and writes the template with its data block filled. The template's contract is in
shared/carbon-arc-report-v2/watchlist/CONTRACT.md; this script owns how each number is calculated.

Three grains, each from its own pulls (config "files": {"week": [...], "month": [...], "day": [...]}):
  week   Saturday-Friday weeks dated by the Friday. The headline value, its z, the trend and the Weekly view.
  month  calendar months. The Monthly view's complete months, and monthly context metrics.
  day    the month to date for the Monthly view's latest bar.

Fill lag is per dataset (config "fill": {"<insight id>": {"lag_days": N}}, N from the dataset's data_library
tearsheet; config "as_of" is the run date): the fill date is the newest date pulled, no later than as_of less
the lag. A date string instead sets it by hand. Weekly reads stop at the last Friday on or before it; the
month to date stops at the date itself. A dip the controls share in the newest weeks is a warning on the
page, never an override, stated in plain YoY figures with whether each week held since the last run's snapshot;
with config "snapshots", each run logs how last run's values were revised.

What it computes, per name and metric:
  value  4-week YoY % ending at the weekly cutoff (weekly metrics) or the latest complete month's YoY
         (monthly context metrics)
  z      z="basket": the gap (name YoY minus its control's YoY; the control is a Carbon Arc category, or a
         6+ brand basket where the category breaks) against that gap's mean/sd over the prior 52 weeks;
         z="own": the name's YoY against its own prior 52 weeks; None for context metrics
  history.weekly   a year overlay of the last 13 weeks: rolling 4-week totals this year, 52 and 104 weeks earlier,
                   with each week's 4-week YoY and two-year change (and the gap to the control on both)
  history.weekly.<metric>.why  the "Why it's flagged" view (template v1.8): 30 weeks of the name's YoY, its
                   control's YoY, the gap (or own YoY) the z is measured on, each week's z and the normal range
  history.monthly.<metric>.why the same view on calendar months, with a monthly z of its own (normal range =
                   the 12 complete months before the latest); it can differ from the row's weekly z
  history.monthly  a year overlay (kind "years"): the last 11 complete calendar months as three lines of
                   levels (this year, a year earlier, two years earlier), each month's YoY and Y/2Y (and the
                   gap to the control on both), the month to date's YoY (vs the same weekdays 364 days
                   earlier), and markers for the config's dated events. It shows whether a strong or weak
                   YoY is the year-ago comparison: the reader sees last year's line dip or spike

1Y flag (any list whose "long_line" is a number; Location lists by default): per flaggable weekly metric, metrics[key].z1y and .long ({avg, base, sd, unit}): the
gap's average over the last 13 weeks against its mean and spread over the 52 weeks ending a year before the cut.
Past config "long_line" (default 2.0, never calibrated) it sets row.long ({metric, key, z, note}), leads row.note and logs
"1Y FLAG". It never changes the row's status; the weekly z reads against the last 52 weeks, so a move that has
lasted months is its own normal there and this is the read that still sees it. The page also gets
meta.longLine and meta.longThresholds, for the template's Weekly / 1Y switch (v1.15), which opens on 1Y.

row.deepDive (template v1.14; lists whose "deep_dive_reports" is not empty): the one report a row hands off to,
as a new run (the insights report; an earnings preview for a ticker on an investor list; config "deep_dive" per
name overrides, within "deep_dive_reports"), with the prompt that starts it. A list with none writes no deep dive
and refuses "deep_dive". The prompt is written for the company reports.
A flagged row's is anchored on its inflection: from the largest flagged metric's weekly z series, when it crossed
the flag line, when the move began (the last week before that under 1σ), the weeks to search for the events
behind it and the same weeks a year earlier, and the config's events that fall in them. Config "own" names the
reader's company, for the prompt; "reader": "investor" switches tickers to the earnings preview.

The Compare chart above the list (template v1.12) draws each name's `why.name` series, so it needs nothing new;
config "compare" only overrides which names it opens on ("defaults") or hides it ("show": false). Its Share of
set view (template v1.13) reads row.levels: each name's rolling 4-week totals for the last 52 weeks and its
calendar-month levels for the last 36 months (all from the pulls the page already makes), for every additive
metric (never a ratio such as ticket). A name with no spend in a pulled period counts as 0 there, and "from" names
its first period with spend, which the page prints under the chart.

Controls: a Carbon Arc category by default; a basket of 6+ brands where the category breaks; a place's total
less the list's categories (above);
or "peers", the other names on the list in the same group (names carry "group"), read from the names' own data
and leaving each name out of its own comparison. A peers control is a median of its members' own YoYs by default
(each brand counts equally, so the largest one does not set everyone's baseline); a basket is their summed
spend unless it sets "aggregate": "median".

Flag lines are set per list by `calibrate`, never by hand and never on a weekly build: every
flaggable weekly metric of every name is scored at each of the last 52 weekly cutoffs, the same way the row is,
and the flag line is the 95th percentile of |z| and the edging line the 90th (floors 2.0 and 1.5; too few
readings keeps the defaults). `build` reads the saved lines and reminds when they are 13+ weeks old or the list
has changed since.

Checks it runs (pilot lessons):
  - weekly dates and weekly cutoffs are Fridays (card weeks run Saturday-Friday)
  - fill report per dataset (YoY of every control's newest weeks and days) and a page warning, in plain YoY
    figures, when the controls dip together (the only control, or two-thirds of two or more); a revision log
    against the last run's snapshot, and a reminder to re-check a hand-written meta.warning
  - category break check on every category control
  - two-year view on every flagged or edging metric; a note when the two-year change is normal
  - drop-one-brand on every summed basket; a note when one brand moves the row across a line
  - on a median control, the name's rank among its members (one brand barely moves a median, so drop-one says
    nothing there)
  - a category smaller than a name it controls is no control (coffee pilot: a category a tenth of one member's
    spend); a name whose own level or online share steps by a large factor is a data break, not demand
"""
import calendar, csv, json, math, re, statistics as st, sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

WK = timedelta(weeks=1)
MIN_BASKET = 6   # a brand basket needs at least 6 brands; a peers control 6 besides the name
CAL_FLAG_P, CAL_EDGE_P = 0.95, 0.90        # calibrated lines: 5% and 10% of past readings beyond them
CAL_FLOOR_FLAG, CAL_FLOOR_EDGE = 2.0, 1.5  # never below these (the uncalibrated defaults)
CAL_MIN_READINGS = 400                     # fewer than this keeps the defaults
CAL_WEEKS = 52                             # cutoffs scored
CAL_STALE_WEEKS = 13                       # build reminds after a quarter
BREAK_FACTOR = 3.0                         # a name's level stepping 3x up or down within 8 weeks is a break


def d(s):
    return date.fromisoformat(str(s)[:10])


WEEK_END = {}     # insight -> weekday its weeks end on (Mon=0 ... Fri=4, Sat=5); config "week_end", default Friday


def friday_on_or_before(x, wd=4):
    """The last week-end day (Friday by default) on or before x."""
    return x - timedelta(days=(x.weekday() - wd) % 7)


def week_end(ins):
    return WEEK_END.get(ins, 4)


def month_end(y, m):
    return date(y, m, calendar.monthrange(y, m)[1])


# ---------------------------------------------------------------- loading
def grain_files(spec, base):
    """A config "files" entry: a list of CSV paths, or a folder whose CSVs are read in name order."""
    if isinstance(spec, str):
        folder = base / spec
        return sorted(folder.glob("*.csv")) if folder.is_dir() else []
    return [base / p for p in spec]


def load_series(paths, base):
    """{insight_id: {entity_id: {date: value}}}; sums across transaction_method / platform; a later file
    replaces an earlier one for the same (insight, entity, date), which is how re-pulls and repairs apply."""
    out = defaultdict(lambda: defaultdict(dict))
    for p in paths:
        rows, form = {}, {}
        with open(base / p) as fh:
            for r in csv.DictReader(fh):
                # the last row for a key wins inside a file too, so a same-day re-run replaces its first try
                m = r.get("transaction_method", "")
                k3 = (r["date"], r["entity_id"], r["insight_id"])
                if form.get(k3, bool(m)) != bool(m):            # a re-pull came back combined after split, or the
                    rows = {k: v for k, v in rows.items() if k[:3] != k3}    # reverse: the later form replaces
                form[k3] = bool(m)
                rows[k3 + (m,)] = float(r["value"])
        acc = defaultdict(float)
        for (dt, e, i, _), v in rows.items():
            acc[(int(i), int(e), d(dt))] += v
        for (i, e, dt), v in acc.items():
            out[i][e][dt] = v
    return out


# ---------------------------------------------------------------- arithmetic
def total(s, keys):
    """A series over several periods: a level is summed; a ratio (average ticket) is its numerator summed over
    the periods divided by its denominator summed, never a sum of per-period ratios (that made a 4-week ticket
    four weekly tickets added up)."""
    if isinstance(s, Ratio):
        den = sum(s.den[x] for x in keys)
        return sum(s.num[x] for x in keys) / den if den else None
    return sum(s[x] for x in keys)


def wsum(s, end, n=4):
    days = [end - k * WK for k in range(n)]
    return total(s, days) if all(x in s for x in days) else None


class MedianMembers(list):
    """A control's member ids, read as the median of the members' own YoYs instead of the YoY of their sum."""


class TotalLess(list):
    """A total control as a row reads it: [the total's id], less its parts (`less`, a list of ids), period by
    period. By default the parts are every category on the list, so every row reads against the same series,
    spending outside the list: one listed row's move (gas prices) cannot move another's benchmark. With "less":
    "row" the parts are the row alone (the rest of the whole wallet), and a large listed move shows, the other
    way, on every other row."""
    def __init__(self, total_id, less):
        super().__init__([total_id])
        self.less = list(less)


def minus(t, parts):
    """A total less its parts, on the periods the total and every part have."""
    ks = set(t).intersection(*(set(p) for p in parts)) if parts else set(t)
    return {k: t[k] - sum(p[k] for p in parts) for k in t if k in ks}


class Peers(list):
    """The member series of a median control, each read on its own: any growth rate of it is the median of the
    members' growth rates (a member with no value for that period is skipped)."""


def med(vals):
    vals = [v for v in vals if v is not None]
    return st.median(vals) if vals else None


def yoy4(s, end, back=52):
    if isinstance(s, Peers):
        return med([yoy4(m, end, back) for m in s])
    a, b = wsum(s, end), wsum(s, end - back * WK)
    return None if not a or not b else 100 * (a / b - 1)


def basket(series, members):
    have = [m for m in members if m in series]
    if not have:
        return {}
    common = set.intersection(*(set(series[m]) for m in have))
    return {x: sum(series[m][x] for m in have) for x in common}


class Ratio(dict):
    """Per-period ratio values that keep their numerator and denominator, so a sum over periods can divide the
    totals (see total)."""
    def __init__(self, num, den):
        super().__init__({k: num[k] / den[k] for k in num if den.get(k)})
        self.num, self.den = num, den


def ratio(num, den):
    return Ratio(num, den)


def stats(vals, minimum=12):
    vals = [v for v in vals if v is not None]
    if len(vals) < minimum:
        return None, None
    return st.mean(vals), st.pstdev(vals) or None


def r1(v):
    return None if v is None else round(v, 1)


def r3(v):
    return None if v is None else round(v, 3)


def sg(v, unit=""):
    """Signed figure with a true minus sign, as the page prints numbers."""
    return ("+" if v > 0 else "−" if v < 0 else "±") + f"{abs(v):.1f}{unit}"


def pick(S, src, ent_or_members, combine):
    """The series for one entity (int) or a control (list of ids), as a level or a ratio of two levels. A
    control can come from another insight than the names ("control_insight"; e.g. a marketplace's category
    revenue is its own insight)."""
    if combine and isinstance(ent_or_members, MedianMembers) and len(ent_or_members) > 1 \
            and not ("control_insight" in src or "control_ratio" in src):
        return Peers(pick(S, src, m, False) for m in ent_or_members)
    if combine and isinstance(ent_or_members, TotalLess):
        # a ratio (ticket) is the total's numerator less the row's over its denominator less the row's
        get = lambda ins: minus(S[ins].get(ent_or_members[0], {}), [S[ins].get(x, {}) for x in ent_or_members.less])
    else:
        get = (lambda ins: basket(S[ins], ent_or_members)) if combine else (lambda ins: S[ins].get(ent_or_members, {}))
    if combine and "control_insight" in src:
        return get(src["control_insight"])
    if combine and "control_ratio" in src:          # a ratio whose control is two other insights (a marketplace's
        return ratio(get(src["control_ratio"][0]), get(src["control_ratio"][1]))   # category revenue / items)
    return ratio(get(src["ratio"][0]), get(src["ratio"][1])) if "ratio" in src else get(src["insight"])


def ids(src):
    """Every insight a metric reads, the control's included (fill is the earliest of them)."""
    base = src["ratio"] if "ratio" in src else [src["insight"]]
    return base + ([src["control_insight"]] if "control_insight" in src else []) + list(src.get("control_ratio", []))


# ---------------------------------------------------------------- monthly view
def monthly_view(Sm, Sd, src, e, members, fill):
    """[(date, label, value, partial)] for complete calendar months whose end is on or before the fill date, plus the month
    to date when the fill date falls inside a month and daily rows cover it. Values are YoY %, or the gap to
    the control in points when members is given. Complete months compare with the same month a year earlier;
    the month to date compares with the same weekdays 364 days earlier."""
    def by_month(series):
        return {(k.year, k.month): v for k, v in series.items()}

    def yoy_months(series):
        m = by_month(series)
        return {ym: 100 * (v / m[(ym[0] - 1, ym[1])] - 1) for ym, v in m.items()
                if m.get((ym[0] - 1, ym[1])) and month_end(*ym) <= fill}

    me = yoy_months(pick(Sm, src, e, False))
    if members:
        pc = pick(Sm, src, members, True)
        if isinstance(pc, Peers):
            per = [yoy_months(x) for x in pc]
            bb = {ym: med([q.get(ym) for q in per]) for ym in set().union(*per)}
            bb = {k: v for k, v in bb.items() if v is not None}
        else:
            bb = yoy_months(pc)
        me = {ym: me[ym] - bb[ym] for ym in me if ym in bb}
    out = [(month_end(*ym), date(*ym, 1).strftime("%b '%y"), v, False) for ym, v in sorted(me.items())]

    start = fill.replace(day=1)
    if fill < month_end(fill.year, fill.month) and Sd:
        def window_yoy(series):
            if isinstance(series, Peers):
                return med([window_yoy(x) for x in series])
            days = [start + timedelta(days=i) for i in range((fill - start).days + 1)]
            prev = [x - timedelta(days=364) for x in days]
            if not all(x in series for x in days + prev):
                return None
            a, b = total(series, days), total(series, prev)
            return None if not b else 100 * (a / b - 1)
        v = window_yoy(pick(Sd, src, e, False))
        if v is not None and members:
            vb = window_yoy(pick(Sd, src, members, True))
            v = None if vb is None else v - vb
        if v is not None:
            # e.g. "Nov 1–13 '26 MTD": the label carries the fill date, so a reader sees how far the month runs
            out.append((fill, f"{start:%b} 1–{fill.day} '{fill:%y} MTD", v, True))
    return out


def by_ym(series):
    """A monthly series keyed by (year, month); a median control stays a median control, member by member."""
    if isinstance(series, Peers):
        return Peers(by_ym(x) for x in series)
    return {(k.year, k.month): v for k, v in series.items()}


def monthly_years(Sm, Sd, src, e, members, fill, events=(), n=11):
    """The Monthly view as a year overlay: the last n complete months as three lines of levels, plus
    growth per month and the month to date. Two-year values need monthly rows from three years back."""
    lv = {(k.year, k.month): v for k, v in pick(Sm, src, e, False).items()}
    cb = by_ym(pick(Sm, src, members, True)) if members else {}
    done = sorted(ym for ym in lv if month_end(*ym) <= fill)[-n:]
    if len(done) < n:
        return None
    back = lambda ym, k: (ym[0] - k, ym[1])
    g = lambda s, ym, k: (med([g(x, ym, k) for x in s]) if isinstance(s, Peers) else
                          100 * (s[ym] / s[back(ym, k)] - 1)
                          if s.get(ym) is not None and s.get(back(ym, k)) else None)
    gap = lambda ym, k: (None if g(lv, ym, k) is None or g(cb, ym, k) is None else g(lv, ym, k) - g(cb, ym, k))
    lines = [[lv.get(back(ym, k)) for ym in done] for k in range(3)]
    if any(v is None for v in lines[0] + lines[1]):
        return None
    out = {"kind": "years", "labels": [date(*ym, 1).strftime("%b") for ym in done],
           "lines": [{"label": lab, "values": [r3(v) for v in lines[k]]}
                     for k, lab in enumerate(("Current", "1Y ago", "2Y ago"))],
           "yoy": [r1(g(lv, ym, 1)) for ym in done], "y2y": [r1(g(lv, ym, 2)) for ym in done]}
    if members:
        out["gap"] = [r1(gap(ym, 1)) for ym in done]
        out["gap2"] = [r1(gap(ym, 2)) for ym in done]
    own = monthly_view(Sm, Sd, src, e, None, fill)
    if own and own[-1][3]:
        out["mtd"] = {"label": own[-1][1].replace(" MTD", ""), "yoy": r1(own[-1][2])}
        if members:
            mg = monthly_view(Sm, Sd, src, e, members, fill)
            if mg and mg[-1][3]:
                out["mtd"]["gap"] = r1(mg[-1][2])
    marks = []
    for ev in events:
        x = d(ev["date"])
        for k in range(3):
            if (x.year + k, x.month) in done:
                # the marker sits on the line that carries that month, e.g. last year's line for a 2025 event
                marks.append({"i": done.index((x.year + k, x.month)), "line": k,
                              "label": f"{x:%b %-d, %Y}: {ev['label']}"})
    if marks:
        out["markers"] = marks
    return out


def weekly_years(s, bs, cut, events=(), n=13):
    """The Weekly view as a year overlay: the last n weeks as three lines of rolling 4-week totals (this year,
    52 and 104 weeks earlier), so the last point of Current over the last point of 1Y ago is the row's value.
    bs is the control's series, or None for own history."""
    weeks = [cut - k * WK for k in range(n - 1, -1, -1)]
    lines = [[wsum(s, w - k * 52 * WK) for w in weeks] for k in range(3)]
    if any(v is None for v in lines[0]):
        return None
    out = {"kind": "years", "labels": [w.strftime("%b %-d") for w in weeks],
           "headLabel": f"4 wks to {cut:%b %-d}",
           "lines": [{"label": lab, "values": [r3(v) for v in lines[k]]}
                     for k, lab in enumerate(("Current", "1Y ago", "2Y ago"))],
           "yoy": [r1(yoy4(s, w)) for w in weeks], "y2y": [r1(yoy4(s, w, 104)) for w in weeks]}
    if bs is not None:
        g = lambda w, b: (None if yoy4(s, w, b) is None or yoy4(bs, w, b) is None else yoy4(s, w, b) - yoy4(bs, w, b))
        out["gap"] = [r1(g(w, 52)) for w in weeks]
        out["gap2"] = [r1(g(w, 104)) for w in weeks]
    marks = []
    for ev in events:
        x = d(ev["date"])
        for k in range(3):
            # the week whose 4-week window first takes the event in, on the line of the event's year
            hit = [i for i, w in enumerate(weeks) if w - k * 52 * WK - timedelta(days=6) <= x <= w - k * 52 * WK]
            if hit:
                marks.append({"i": hit[0], "line": k, "label": f"{x:%b %-d, %Y}: {ev['label']}"})
    if marks:
        out["markers"] = marks
    return out


# ---------------------------------------------------------------- checks
WHY_WEEKS = 30   # weeks the "Why it's flagged" view draws (template v1.8)
COMPARE_MAX = 5  # lines the Compare chart draws at once (template v1.12); the template holds the same limit


def why_view(s, bs, series_fn, cut, rng, mu, sd, control, n=WHY_WEEKS):
    """The "Why it's flagged" view (template v1.8): for the last n weeks, the name's 4-week YoY, its control's
    (None when read on its own history), the series the row's z is measured on (the gap, or the name's YoY),
    each week's z against the same normal range as the row (mean and sd over rng), and that range's dates.
    The last week's z is the row's z before rounding, so the view and the row cannot disagree."""
    if mu is None or not sd:
        return None
    weeks = [cut - k * WK for k in range(n - 1, -1, -1)]
    lab = lambda w: f"{w:%b} {w.day}"
    vals = [series_fn(w) for w in weeks]
    return {"labels": [lab(w) for w in weeks],
            "name": [r1(yoy4(s, w)) for w in weeks],
            "control": [r1(yoy4(bs, w)) for w in weeks] if bs is not None else None,
            "controlName": control,
            "values": [r1(v) for v in vals],
            "z": [None if v is None else round((v - mu) / sd, 2) for v in vals],
            "mean": round(mu, 4), "sd": round(sd, 4), "unit": "pts" if bs is not None else "%",
            "baseFrom": f"{min(rng):%b} {min(rng).day}, {min(rng).year}",
            "baseTo": f"{max(rng):%b} {max(rng).day}, {max(rng).year}"}


WHY_MONTHS, WHY_BASE_MONTHS = 18, 12   # the monthly "Why it's flagged" view: months drawn, months in its normal range


def why_monthly(Sm, src, e, members, fill, control, n=WHY_MONTHS, base=WHY_BASE_MONTHS):
    """The "Why it's flagged" view on calendar months (template v1.8, Monthly toggle): each complete month's YoY
    for the name and its control, the gap (or the name's own YoY), and each month's z against the gap's mean and
    sd over the `base` complete months before the latest one. This is a monthly z of its own: it can differ
    from the row's z, which is weekly, and the page labels it so."""
    lv = {(k.year, k.month): v for k, v in pick(Sm, src, e, False).items()}
    cb = by_ym(pick(Sm, src, members, True)) if members else None
    g = lambda S, ym: (med([g(x, ym) for x in S]) if isinstance(S, Peers) else
                       100 * (S[ym] / S[(ym[0] - 1, ym[1])] - 1)
                       if S.get(ym) is not None and S.get((ym[0] - 1, ym[1])) else None)
    done = [ym for ym in sorted(lv) if month_end(*ym) <= fill and g(lv, ym) is not None]
    val = lambda ym: (g(lv, ym) if cb is None else
                      None if g(lv, ym) is None or g(cb, ym) is None else g(lv, ym) - g(cb, ym))
    if len(done) < base + 1:
        return None
    mu, sd = stats([val(ym) for ym in done[-(base + 1):-1]])
    if mu is None or not sd:
        return None
    shown = done[-n:]
    vals = [val(ym) for ym in shown]
    lab = lambda ym: date(*ym, 1).strftime("%b '%y")
    return {"grain": "month", "labels": [lab(ym) for ym in shown],
            "name": [r1(g(lv, ym)) for ym in shown],
            "control": [r1(g(cb, ym)) for ym in shown] if cb is not None else None,
            "controlName": control,
            "values": [r1(v) for v in vals],
            "z": [None if v is None else round((v - mu) / sd, 2) for v in vals],
            "mean": round(mu, 4), "sd": round(sd, 4), "unit": "pts" if cb is not None else "%",
            "baseFrom": lab(done[-(base + 1)]), "baseTo": lab(done[-2])}


LEVEL_WEEKS, LEVEL_MONTHS = 52, 36   # the Compare chart's share of the list (template v1.13): a year of weeks, and
                                    # every complete month the monthly pulls reach (three years); no extra pulls


def covered(S, src):
    """The periods a metric's insight was pulled for: any name on the list has a row there (names are pulled
    together, so a name with no row in a covered period had no spend in the panel, not a missing pull)."""
    return set().union(*(set(x) for x in S.get(src["insight"], {}).values())) if "insight" in src else set()


def level_weeks(s, cut, cov, n=LEVEL_WEEKS):
    """A name's rolling 4-week totals for the last n weeks, for the Compare chart's share of the list. A covered
    week with no row counts as 0 (the name had no spend there yet); "from" is its first week with spend. None for a
    ratio such as ticket: a share of an average means nothing."""
    if isinstance(s, (Ratio, Peers)) or not s:
        return None
    filled = {w: s.get(w, 0.0) for w in cov}
    weeks = [cut - k * WK for k in range(n - 1, -1, -1)]
    vals = [wsum(filled, w) for w in weeks]
    if all(v is None for v in vals):
        return None
    out = {"labels": [f"{w:%b} {w.day}" for w in weeks], "values": [None if v is None else round(v, 2) for v in vals]}
    first = min((w for w, v in s.items() if v), default=None)
    if first and first > weeks[0] - 3 * WK:
        out["from"] = f"{first:%b} {first.day}, {first.year}"
    return out


def level_months(Sm, src, e, fill, n=LEVEL_MONTHS):
    """A name's level for the last n complete calendar months, back to back, on the monthly Why it's flagged
    view's labels. A covered month with no row counts as 0, with "from" its first month with spend; a month no
    name was pulled for stays None. None for a ratio."""
    if "ratio" in src:
        return None
    lv = {(k.year, k.month): v for k, v in pick(Sm, src, e, False).items()}
    cov = {(k.year, k.month) for k in covered(Sm, src) if month_end(k.year, k.month) <= fill}
    if not lv or not cov:
        return None
    (y, mo), yms = max(cov), []
    for _ in range(n):
        yms.insert(0, (y, mo))
        y, mo = (y - 1, 12) if mo == 1 else (y, mo - 1)
    vals = [round(lv.get(ym) or 0.0, 2) if ym in cov else None for ym in yms]
    out = {"labels": [date(yy, mm, 1).strftime("%b '%y") for yy, mm in yms], "values": vals}
    first = min((ym for ym, v in lv.items() if v), default=None)
    if first and first > min(ym for ym in yms if ym in cov):
        out["from"] = date(*first, 1).strftime("%b '%y")
    return out


def fill_report(Sw, Sd, controls, weekly_ins, daily_ins):
    """Lines for Gate 3, per dataset and control. Data still filling in shows up as a drop in YoY that every
    control shares, so the check reads YoY, never the level (a level read mistakes holidays and seasonal
    weeks for fill lag):
      weekly: each of the newest 6 weeks' YoY minus the median YoY of the 8 weeks before them
      daily:  each of the newest 10 days' YoY (vs the same weekday 364 days earlier) minus the median daily
              YoY of the days before them in the pulled window"""
    lines = []
    for ins in weekly_ins:
        for name, ctl in controls.items():
            s = basket(Sw.get(ins, {}), ctl["members"])
            yy = {w: 100 * (s[w] / s[w - 52 * WK] - 1) for w in s if s.get(w - 52 * WK)}
            ks = sorted(yy)
            if len(ks) < 14:
                continue
            base = st.median(yy[k] for k in ks[-14:-6])
            lines.append(f"fill, weekly {ins}, {name} (YoY vs its prior 8-wk median {base:+.1f}%): "
                         + ", ".join(f"{k:%b %-d} {yy[k] - base:+.1f}" for k in ks[-6:]))
    for ins in daily_ins:
        for name, ctl in controls.items():
            s = basket(Sd.get(ins, {}), ctl["members"])
            yy = {x: 100 * (s[x] / s[x - timedelta(days=364)] - 1) for x in s if s.get(x - timedelta(days=364))}
            ks = sorted(yy)
            if len(ks) < 17:
                continue
            base = st.median(yy[k] for k in ks[:-10])
            lines.append(f"fill, daily {ins}, {name} (YoY vs its earlier median {base:+.1f}%): "
                         + ", ".join(f"{k:%b %-d} {yy[k] - base:+.1f}" for k in ks[-10:]))
    return lines


def detect_break(monthly_level, upto, gap=5.0):
    """Flag a card-category break: a 12-month block of YoY that sits apart from both the 6 months before it
    and the 6 months after it, in the same direction. That is the shape of a merchant remap: YoY steps when
    the remap starts and steps back a year later, when the remap enters the year-ago base. (Single
    month-to-month steps miss it: the national Restaurants category's Aug 2024 step was 11 points, inside a
    step threshold, Nov 2026.) Input: calendar-month levels. Returns lines; Gate 3 decides."""
    lvl = {(k.year, k.month): v for k, v in monthly_level.items() if month_end(k.year, k.month) <= upto}
    yoy = {ym: 100 * (v / lvl[(ym[0] - 1, ym[1])] - 1) for ym, v in lvl.items() if lvl.get((ym[0] - 1, ym[1]))}
    ks = sorted(yoy)
    best = None
    for i in range(6, len(ks) - 17):
        before = st.mean(yoy[k] for k in ks[i - 6:i])
        inside = st.mean(yoy[k] for k in ks[i:i + 12])
        after = st.mean(yoy[k] for k in ks[i + 12:i + 18])
        d1, d2 = inside - before, inside - after
        # inside sits apart from both sides in the same direction (after a remap rolls off, YoY rebounds past
        # its old level as it laps the depressed year, so 'after' need not match 'before')
        if abs(d1) >= gap and abs(d2) >= gap and d1 * d2 > 0:
            score = min(abs(d1), abs(d2))
            if best is None or score > best[0]:
                best = (score, ks[i], ks[i + 11], before, inside, after)
    if not best:
        return []
    _, a, b, before, inside, after = best
    return [f"YoY ran {inside:+.1f}% from {a[0]}-{a[1]:02d} to {b[0]}-{b[1]:02d}, against {before:+.1f}% in the 6 months "
            f"before and {after:+.1f}% in the 6 after"]


def check_ids(cfg):
    """Carbon Arc ids are unique only within a representation: a ticker and a category can share one (an
    apparel pilot: one name's ticker and its control category were both 58). The builder keys every series by
    id, so the same id on a name and a control member would merge two entities. Refuse it; the fix is a
    list-local id for one of them, mapped to its real id in "carc_ids"."""
    names = {n["id"] for n in cfg["names"]} | {b["id"] for n in cfg["names"] for b in n.get("brands", [])}
    # a peers control's members are names by design, read from the names' own data, so only baskets and
    # categories (pulled as entities of their own) can collide with a name
    members = {m for c in cfg.get("controls", {}).values() if "peers" not in c
               for m in (c.get("basket") or [c.get("category") or c.get("total")])}
    both = sorted(names & members)
    assert not both, (f"entity id(s) {both} are both a name and a control member (ids are unique only within "
                      f"a representation); give one a list-local id and map it in carc_ids, e.g. "
                      f'"carc_ids": {{"9000{both[0]}": {both[0]}}}')


def carc_id(cfg, e):
    """The real Carbon Arc id for a list-local id (config "carc_ids"); most entities are their own."""
    return int(cfg.get("carc_ids", {}).get(str(e), e))


def alone(cfg, e):
    """True for a list id pulled in a call of its own (config "pull_alone": [ids]): some entities come back
    missing from a shared call with no error, every time (on metro-area pulls, Restaurants, Hotel & Lodging and
    Restaurant Delivery), so they never share one."""
    return str(e) in {str(x) for x in cfg.get("pull_alone", [])}


def place_of(cfg, e):
    """(place name, {"location_resolution", "filters"}) an entity is pulled at. A list reads at one place unless it
    names several (config "places": {name: {"location_resolution": "cbsa", "filters": {"cbsa_name": [...]}}},
    "place": the default name, "entity_places": {list-local id: name}). The same Carbon Arc entity at two places
    (a category in a metro area and in the US) is two list-local ids mapped to one real id in "carc_ids", each with
    its place. A list with no places reads everything at "location_resolution" (default "us")."""
    places = cfg.get("places")
    if not places:
        return None, {"location_resolution": cfg.get("location_resolution", "us")}
    name = cfg.get("entity_places", {}).get(str(e), cfg.get("place"))
    assert name in places, f"entity {e}: place {name!r} is not in config places {sorted(places)}"
    spec = places[name]
    assert "location_resolution" in spec, f"place {name!r} needs a location_resolution"
    return name, spec


def check_places(cfg):
    """Every place named is defined, and two list ids for one real id are never read at the same place (they
    would be the same series pulled twice)."""
    if not cfg.get("places"):
        assert not cfg.get("entity_places"), "entity_places needs config places"
        return
    assert cfg.get("place") in cfg["places"], f"config place {cfg.get('place')!r} is not in places"
    seen = {}
    ents = ([n["id"] for n in cfg["names"]] + [b["id"] for n in cfg["names"] for b in n.get("brands", [])]
            + [m for c in cfg.get("controls", {}).values() if "peers" not in c
               for m in (c.get("basket") or [c.get("category") or c.get("total")])])
    for e in ents:
        k = (carc_id(cfg, e), place_of(cfg, e)[0])
        assert seen.setdefault(k, e) == e, (f"list ids {seen[k]} and {e} are both Carbon Arc {k[0]} at place "
                                            f"{k[1]!r}; give one of them another place in entity_places")


def part_at(cfg, n, tplace):
    """(label, id) of a name's category at a total's place: the name itself where it is pulled there, else the
    same category at that place, its "national" control (a metro row read against the US total subtracts the US
    category, never itself)."""
    if place_of(cfg, n["id"])[0] == tplace:
        return n["name"], n["id"]
    cat = cfg.get("controls", {}).get(n.get("national"), {}).get("category")
    assert cat is not None, (f"{n['name']} is read against a total at another place ({tplace}); it needs "
                             f"\"national\": its category at that place")
    return n["national"], cat


def total_parts(cfg, cname):
    """{name id: the id subtracted for it} for a total: every name scored against it (on any metric), and, for the
    US total of a national_gap tail, every name's US category, so the US gap is built like the row's. Each name
    is subtracted at the total's place (part_at), so a US total less the list is the US less the US categories."""
    keys = [m["key"] for m in cfg["metrics"]]
    tplace = place_of(cfg, cfg["controls"][cname]["total"])[0]
    at = {n["id"]: part_at(cfg, n, tplace)[1] for n in cfg["names"]
          if any(control_name(n, k) == cname for k in keys)}
    tail = cfg.get("tail", {})
    if tail.get("what") == "national_gap" and tail.get("total") == cname:
        cats = cfg.get("controls", {})
        for n in cfg["names"]:
            if n.get("national") and "category" in cats.get(n["national"], {}):
                c = cats[n["national"]]["category"]
                at.setdefault(c, c)
    return at


def load_controls(cfg):
    """{control name: {"kind": "category"|"basket"|"peers", "members": [ids], "aggregate", "exclude_self",
    "label"}}. The default control is a Carbon Arc category (one entity); a brand basket replaces it where the
    category breaks; "peers" reads a name against the other names on the list in its group (config names carry
    "group"), each leaving itself out. Baskets and peers need MIN_BASKET brands (peers: besides the name)."""
    check_ids(cfg)
    out = {}
    for k, v in cfg.get("controls", {}).items():
        if "category" in v:
            out[k] = {"kind": "category", "members": [v["category"]], "aggregate": "sum"}
        elif "total" in v:
            less = v.get("less", "list")
            assert less in ("list", "row"), f"total control '{k}': less is \"list\" or \"row\""
            at = total_parts(cfg, k)
            out[k] = {"kind": "total", "members": [v["total"]], "aggregate": "sum", "label": v.get("label", k),
                      "less": less, "at": at, "parts": list(dict.fromkeys(at.values())),
                      "place": place_of(cfg, v["total"])[0]}
        elif "peers" in v:
            group = v["peers"]
            ids_ = [n["id"] for n in cfg["names"] if n.get("group") == group]
            ex = v.get("exclude_self", True)
            out[k] = {"kind": "peers", "members": ids_, "exclude_self": ex,
                      "aggregate": v.get("aggregate", "median"), "label": v.get("label", k)}
            least = len(ids_) - (1 if ex else 0)
            assert least >= MIN_BASKET, (f"peers control '{k}' has {least} names in group '{group}' besides the "
                                         f"name itself; the minimum is {MIN_BASKET}")
        else:
            out[k] = {"kind": "basket", "members": list(v["basket"]), "aggregate": v.get("aggregate", "sum"),
                      "label": v.get("label", k)}
            assert len(out[k]["members"]) >= MIN_BASKET, \
                f"basket '{k}' has {len(out[k]['members'])} brands; the minimum is {MIN_BASKET}"
        assert out[k]["aggregate"] in ("sum", "median"), f"control '{k}': aggregate is sum or median"
    return out


def name_members(ctl, e):
    """The members a name is read against: its control's, less the name itself on a peers control, marked for a
    median read where the control asks for one."""
    if ctl.get("kind") == "total":
        return TotalLess(ctl["members"][0], ctl["parts"] if ctl["less"] == "list" else [ctl["at"].get(e, e)])
    members = [x for x in ctl["members"] if not (ctl.get("exclude_self") and x == e)]
    return MedianMembers(members) if ctl.get("aggregate") == "median" else members


NO_CONTROL = {"members": [], "kind": None}


def control_name(n, key):
    """The control a name's metric is read against: config "control_for" ({metric key: control name}) where it
    names one (a Location row reads ticket against the US category and spend against the metro total), else the
    name's "control"."""
    return (n.get("control_for") or {}).get(key, n.get("control"))


def read_as(ctl, e):
    """(members, is_cat, is_median, vs) for one name against one control; vs is the page's word for it."""
    members = name_members(ctl, e) if ctl["kind"] else []
    where = f"{ctl['place']} " if ctl.get("place") and ctl.get("at", {}).get(e, e) != e else ""
    vs = {"category": "category", "peers": "peers", "total": f"{where}spending outside the list"
          if ctl.get("less") == "list" else f"{where}total spending"}.get(ctl["kind"], "basket")
    return members, ctl["kind"] == "category", isinstance(members, MedianMembers), vs


def control_label(cname, ctl, n):
    """A control as the page names it: a total control is the total less the listed categories, or less the row."""
    if ctl.get("kind") == "total":
        if ctl["less"] == "list":
            return f"{ctl['label']}, less the categories on this list"
        e = n["id"]
        return f"{ctl['label']}, less {n['name'].lower() if ctl['at'].get(e, e) == e else n['national']}"
    return cname


def check_controls(cfg, controls):
    """control_for, "national" and a national_gap tail name controls the list defines, of the right kind."""
    for n in cfg["names"]:
        for key, c in (n.get("control_for") or {}).items():
            assert c in controls, f"{n['name']}: control_for {key} names {c!r}, which is not in controls"
            assert key in {m["key"] for m in cfg["metrics"]}, f"{n['name']}: control_for names no metric {key!r}"
        if n.get("national"):
            assert controls.get(n["national"], {}).get("kind") == "category", \
                f"{n['name']}: national must name a category control (the same category in the US)"
    tail = cfg.get("tail", {})
    if tail.get("what") == "national_gap":
        assert controls.get(tail.get("total"), {}).get("kind") == "total", \
            "a national_gap tail needs \"total\": the name of a total control (the US total)"
        assert tail.get("format") == "text", 'a national_gap tail is points, written as text: "format": "text"'
        missing = [n["name"] for n in cfg["names"] if not n.get("national")]
        assert not missing, f"a national_gap tail needs \"national\" on every name; missing on {missing}"


def scoring_totals(cfg, controls):
    """The total controls some name's metric is scored against (a US total kept for the national column is not)."""
    used = {control_name(n, m["key"]) for n in cfg["names"] for m in cfg["metrics"]}
    return {k: v for k, v in controls.items() if v["kind"] == "total" and k in used}


def series_fn_for(s, bs):
    """The series a row's z is measured on: the gap to the control's YoY, or the name's own YoY."""
    if bs is None:
        return lambda w, back=52: yoy4(s, w, back)
    return lambda w, back=52: (None if yoy4(s, w, back) is None or yoy4(bs, w, back) is None
                               else yoy4(s, w, back) - yoy4(bs, w, back))


def z_range(cut):
    """The normal range behind a z at a weekly cutoff: the prior 52 weeks, leaving the read window out."""
    return [cut - k * WK for k in range(4, 56)]


def event_move(fn, x, cut, line):
    """Does the series show a dated event? One reading of the change across its date: the 4-week value whose
    window starts in the event's week (or the newest cutoff, for a recent event) less the 4-week value just
    before it, as a z against the same-length changes over the 52 weeks before the event. It is kept past the
    list's flag line. A change, not a level, because a marker answers "did something happen here?"; and one
    reading, because the best of several overlapping readings let a third of random dates pass on noise
    (8% at ±2.0σ, 3% at ±2.7σ with one). Returns (kept, z or None, the week the change runs to or None);
    no z means not enough history before the event to test it."""
    w0 = x + timedelta(days=(cut.weekday() - x.weekday()) % 7)           # the first week end on or after x
    pre, post = w0 - WK, min(w0 + 3 * WK, cut)
    n = (post - pre).days // 7
    a, b = fn(post), fn(pre)
    if a is None or b is None or n < 1:
        return False, None, None
    pairs = [(fn(y), fn(y - n * WK)) for y in (pre - k * WK for k in range(52))]
    mu, sd = stats([p - q for p, q in pairs if p is not None and q is not None])
    if mu is None:
        return False, None, None
    if not sd or sd < 1e-9:                     # no spread: no move if it sits on the mean, else the clearest one
        z = 0.0 if abs(a - b - mu) < 1e-6 else (99.0 if a - b > mu else -99.0)
    else:
        z = (a - b - mu) / sd
    return abs(z) >= line, z, post


REPORTS = {"company-insights-report": "Company insights report", "company-earnings-preview": "Earnings preview"}
LONG_WEEKS = 13    # the 1Y flag (lists with a long_line): the average gap over the last 13 weeks ...
LONG_BASE = (52, 104)  # ... against the gap's range over the 52 weeks ending a year before the cut
LONG_LINE = 2.0    # fixed: a 13-week average read weekly has about four independent readings a year, too few to calibrate
# Which plugin a list belongs to (config "package", default company) picks only these defaults; every behavior reads
# its setting through setting(), and a list's own value wins. A list hands off only inside its own plugin, so "run my
# watchlist" with two plugins installed reaches its owner. A new kind of watchlist adds a row here, never a branch.
PACKAGE_DEFAULTS = {
    "company": {"deep_dive_reports": ["company-insights-report", "company-earnings-preview"],
                "long_line": None,            # no 1Y reading unless the list sets one
                "split_grains": ["month"],    # the monthly split feeds the online-share NAME BREAK? check
                "row_noun": "names",          # what the page calls a row, in the builder's own sentences
                "pull_grains": ["week", "month", "day"]},   # day feeds the Monthly card's month to date
    "location": {"deep_dive_reports": [],     # rows hand off to no report (no deep dive on the page)
                 "long_line": LONG_LINE,      # the 1Y flag and the page's Weekly / 1Y switch
                 "split_grains": [],          # one combined row at every grain
                 "row_noun": "categories",
                 "pull_grains": ["week", "month"]},  # no month to date (Dec 15 2026): a third of a repeat run's
                                                     # calls for one figure the weekly rows nearly cover
}


def package_of(cfg):
    pkg = cfg.get("package", "company")
    assert pkg in PACKAGE_DEFAULTS, f"config package must be one of {sorted(PACKAGE_DEFAULTS)}"
    return pkg


def setting(cfg, key):
    """A list's own value for key, else its plugin's default (PACKAGE_DEFAULTS)."""
    return cfg[key] if key in cfg else PACKAGE_DEFAULTS[package_of(cfg)][key]
BEGAN_Z = 1.0      # a move "began" at the last week, before it crossed the flag line, that sat on the near side of 1σ
TICKER = re.compile(r"[A-Z][A-Z.]{0,5}")


def poss(name):
    """English possessive: a name already ending in 's (Joe's) stands as it is; Bean Bros -> Bean Bros';
    Brand -> Brand's."""
    return name if name.endswith("'s") else name + ("'" if name.endswith("s") else "'s")


def fdate(x):
    return f"{x:%b} {x.day}, {x.year}"


def inflection(why, cut, line):
    """When a flagged move crossed the flag line and when it began, read off the row's own weekly z series (the
    Why it's flagged view), so the page, the row and the deep dive's anchor cannot disagree. The row is flagged,
    so its last week counts as beyond the line. Crossed: the first week of the current run beyond the line, on
    the same side. Began: the last week before that whose z sat on the near side of BEGAN_Z (None when every
    drawn week is past it: the move began before the view starts). Each week is a 4-week window, so the events
    behind it can sit up to 27 days before the week it began."""
    z = why["z"]
    n = len(z)
    up = z[-1] is None or z[-1] > 0
    when = lambda j: cut - (n - 1 - j) * WK
    past = lambda v, lim: v is not None and (v >= lim if up else v <= -lim)
    k0 = n - 1
    while k0 > 0 and past(z[k0 - 1], line):
        k0 -= 1
    t = k0 - 1
    while t >= 0 and (z[t] is None or past(z[t], BEGAN_Z)):
        t -= 1
    began = when(t) if t >= 0 else None
    start = (began if began else when(0)) - timedelta(days=27)
    return {"crossed": when(k0), "began": began, "from": start, "to": cut, "up": up, "i0": max(t, 0)}


def composition(why, i0):
    """How much of a flagged move is the control (template v1.14): from the week the move began (i0) to the latest
    week, the name's own YoY change (dn) and its control's (dc), from the same series the row's z is read on. Three
    cases, because one percentage breaks when the two move the same way (an apparel ticker read -250%):
      against  they moved apart (or the control stood still): the gap moved dn - dc, and the control's part of it
               is -dc / (dn - dc), 0-100%
      with     they moved the same way and the control by less: the control shares |dc| of the name's |dn| points;
               the flagged gap is the rest
      outran   the same way, the control by more: the gap is the control outrunning the name
    testSet is true when a report should test the set as well as the name: the control is a quarter or more of the
    gap, shares half or more of the name's own move, or outran it. None on own history or a missing value."""
    nm, ct = why.get("name") or [], why.get("control")
    if not ct or nm[i0] is None or nm[-1] is None or ct[i0] is None or ct[-1] is None:
        return None
    dn, dc = nm[-1] - nm[i0], ct[-1] - ct[i0]
    out = {"nameFrom": r1(nm[i0]), "nameTo": r1(nm[-1]), "controlFrom": r1(ct[i0]), "controlTo": r1(ct[-1])}
    if dn * dc <= 0 or abs(dc) < 0.05:
        pct = 0 if abs(dn - dc) < 1e-9 else round(100 * -dc / (dn - dc))
        out.update(kind="against", pct=pct, testSet=pct >= 25,
                   text=f"about {pct}% of the gap's move is the control")
    elif abs(dc) <= abs(dn):
        pct = round(100 * abs(dc) / abs(dn))
        out.update(kind="with", pct=pct, testSet=pct >= 50,
                   text=f"the control moved the same way, {abs(dc):.1f} of the name's {abs(dn):.1f} points ({pct}%); "
                        f"the flagged gap is the {abs(dn - dc):.1f} points it does not share")
    else:
        out.update(kind="outran", pct=None, testSet=True,
                   text=f"the control moved the same way by more ({abs(dc):.1f} points against {abs(dn):.1f}); "
                        f"the gap is the control outrunning the name")
    return out


SHARED_SHARE, SHARED_MIN = 2 / 3, 4      # SHARED MOVE?: two-thirds of the rows, and at least 4, past the edging line


def shared_move(cfg, rows, edge, log):
    """Most rows past the edging line the same way on one metric is more likely one move than many: a change in
    the panel's coverage, or something every row shares. Per flaggable metric, on the weekly σ and, where the list
    has a 1Y reading, on 1Y σ against its own edging line (0.5σ inside long_line). Logs SHARED MOVE? and returns
    the Data note's sentences in plain figures (counts and the σ range the page shows). Never changes a status."""
    noun = setting(cfg, "row_noun")
    ll = setting(cfg, "long_line")
    reads = [("z", edge, "this week", "their normal range")]
    if ll is not None:
        reads.append(("z1y", round(ll - 0.5, 1), "on 1Y", "where they sat a year ago"))
    out = []
    for m in cfg["metrics"]:
        if not m.get("flag"):
            continue
        for field, line, when, against in reads:
            zs = [r["metrics"].get(m["key"], {}).get(field) for r in rows]
            zs = [round(z, 1) for z in zs if z is not None]
            if len(zs) < SHARED_MIN:
                continue
            for sign, side in ((1, "above"), (-1, "below")):
                past = sorted(z for z in zs if sign * z >= line)
                if len(past) >= SHARED_MIN and len(past) >= SHARED_SHARE * len(zs):
                    lo, hi = past[0], past[-1]
                    log.append(f"SHARED MOVE? {m['label']} {when}: {len(past)} of {len(zs)} {noun} past ±{line}σ "
                               f"{side} ({lo:+.1f}σ to {hi:+.1f}σ): read it as one move first (the panel's coverage, "
                               f"or something every row shares) before reading rows one by one")
                    out.append(f"{m['label']}: {len(past)} of {len(zs)} {noun} sit {side} {against} {when} "
                               f"({lo:+.1f}σ to {hi:+.1f}σ), so this may be one move across the list rather than "
                               f"{len(past)} separate ones.")
    return out


def deep_dive(cfg, n, row, moved, thr, warnings):
    """The deep dive a row hands off to (template v1.14): one report on the name, as a new run. A flagged row's
    report is anchored on the inflection: the move with the largest σ, when it crossed the flag line and began,
    and the weeks to search for the events behind it (and the same weeks a year earlier, as a YoY move can come
    from last year's comparison). The page shows it; the prompt carries what the watchlist already settled."""
    tag = n.get("tag", "")
    investor = cfg.get("reader") == "investor"
    allowed = setting(cfg, "deep_dive_reports")
    report = n.get("deep_dive") or ("company-earnings-preview" if investor and TICKER.fullmatch(tag or "")
                                    else "company-insights-report")
    assert report in allowed, f"{n['name']}: deep_dive must be one of {list(allowed)}"
    title = cfg["meta"].get("title", "watchlist")
    where = f"my {title}{'' if 'watchlist' in title.lower() else ' watchlist'}" + (
        f" ({cfg['_path']})" if cfg.get("_path") else "")
    own = cfg.get("own")
    ident = f"Carbon Arc {carc_id(cfg, n['id'])}" + (f", ticker {tag}" if TICKER.fullmatch(tag or "") else "")
    who = ("an investor" if report == "company-earnings-preview" else
           f"{poss(own)} own strategy team" if own else "a company's own strategy team")
    peers = [x["name"] for x in cfg["names"] if x["name"] != n["name"]
             and (not n.get("group") or x.get("group") == n.get("group"))]
    what = "an earnings preview" if report == "company-earnings-preview" else "a company insights report"
    lines_ = [f"Build {what} on {n['name']} ({ident}), for {who}.",
              f"It comes from {where}. Take from it the declared competitors ({', '.join(peers)}), "
              f"the control ({n.get('control') or 'none: read on its own history'}) and its dated events, "
              f"and confirm them at Gate 1."]
    dd = {"report": report, "reportLabel": REPORTS[report], "anchor": None, "events": [], "lapping": ""}
    flagged = sorted((x for x in moved if abs(x["z"]) >= thr), key=lambda x: -abs(x["z"]))
    if flagged:
        a = flagged[0]
        inf = inflection(a["why"], a["cut"], thr)
        yr = timedelta(days=364)
        keys = {x["key"] for x in flagged}
        evs = []
        for ev in cfg.get("events", []):
            if ev.get("entity") not in (n["id"], "all") or not keys & set(ev.get("metrics", keys)):
                continue
            x = d(ev["date"])
            for lo, hi, ago in ((inf["from"], inf["to"], ""), (inf["from"] - yr, inf["to"] - yr, " (a year earlier)")):
                if lo <= x <= hi:
                    evs.append(f"{fdate(x)}: {ev['label']}{ago}")
        note = row.get("note") or ""
        lap = note if (a["label"] in note and "two years it is normal" in note) else ""
        moves = "; ".join(f"{x['label'].lower()} {sg(x['z'], 'σ')}" for x in flagged)
        ctl = a["why"].get("controlName")
        dd["anchor"] = {"metric": a["label"], "key": a["key"], "z": a["z"], "up": inf["up"],
                        "crossed": fdate(inf["crossed"]), "began": fdate(inf["began"]) if inf["began"] else None,
                        "from": fdate(inf["from"]), "to": fdate(inf["to"]),
                        "yearFrom": fdate(inf["from"] - yr), "yearTo": fdate(inf["to"] - yr),
                        "line": thr, "control": ctl,
                        "also": [f"{x['label']} {sg(x['z'], 'σ')}" for x in flagged[1:]],
                        "composition": composition(a["why"], inf["i0"])}
        dd["events"], dd["lapping"] = evs, lap
        began = (f"the move began in the 4 weeks to {fdate(inf['began'])}" if inf["began"] else
                 "the move began before the 30 weeks the page draws")
        lines_ += ["Anchor the report on the move the watchlist flagged, and start with the events behind it:",
                   f"- {moves} {'against ' + ctl if ctl else 'against its own history'}, 4 weeks to {fdate(a['cut'])} "
                   f"(flag line ±{thr}σ).",
                   f"- It crossed the flag line in the 4 weeks to {fdate(inf['crossed'])}; {began}."]
        comp = dd["anchor"]["composition"]
        if comp:
            lines_.append(f"- Since then, {poss(n['name'])} own {a['label'].lower()} YoY went from {sg(comp['nameFrom'], '%')} to "
                          f"{sg(comp['nameTo'], '%')}, and the control's from {sg(comp['controlFrom'], '%')} to "
                          f"{sg(comp['controlTo'], '%')}: {comp['text']}. "
                          + ("Test the set as well as the name: whether the other names moved the same way or are "
                             "still filling in, and where the name's own change is concentrated (a state, a channel)."
                             if comp["testSet"] else "Most of the move is the name's own."))
        if lap:
            lines_.append(f"- Read with care, from the watchlist's two-year check: {lap}.")
        lines_.append(f"- Look for dated events from {fdate(inf['from'])} to {fdate(inf['to'])}, and in the same weeks a "
                      f"year earlier ({fdate(inf['from'] - yr)} to {fdate(inf['to'] - yr)}), because a year-over-year "
                      "move can come from last year's comparison. Measure what each did, then read the rest of the "
                      "report around them.")
        if evs:
            lines_.append("- Already on file in those weeks: " + "; ".join(evs) + ".")
    else:
        vals = ", ".join(f"{m['label'].lower()} {sg(row['metrics'][m['key']]['value'], '%')} "
                         f"({sg(row['metrics'][m['key']]['z'], 'σ')})" for m in cfg["metrics"]
                         if m.get("flag") and row["metrics"].get(m["key"], {}).get("z") is not None)
        lines_.append(f"Nothing on it is flagged this week ({vals}), so run the standard report.")
    if warnings:
        lines_.append(("- " if flagged else "") + "The latest weeks carry a data note. " + warnings[0])
    dd["prompt"] = "\n".join(lines_)
    return dd


def lines(cfg):
    """(flag line, edging line) for this list: its calibration where it has one, else the template defaults."""
    cal = cfg.get("calibration")
    if cal:
        return cal["flag"], cal["edge"]
    thr = cfg["meta"].get("defaultThreshold", 2.0)
    return thr, round(thr - 0.5, 1)


def list_key(cfg):
    """What a calibration depends on: the names, their controls and the flaggable metrics."""
    key = {"names": sorted(n["id"] for n in cfg["names"]),
           "controls": {n["id"]: n.get("control") for n in cfg["names"]},
           "metrics": sorted(m["key"] for m in cfg["metrics"] if m.get("flag"))}
    per = {n["id"]: n["control_for"] for n in cfg["names"] if n.get("control_for")}
    if per:                                  # only then, so lists without it keep the key they were calibrated on
        key["control_for"] = per
    return key


# ---------------------------------------------------------------- build
def build(cfg, base, prior=None, prior_date=None):
    """prior: the last run's snapshot ({insight: {entity: {week: value}}}) and its run date, so the Data note can
    say whether the newest weeks held when pulled again."""
    thr, edge = lines(cfg)
    files = cfg["files"]
    WEEK_END.clear()
    WEEK_END.update({int(k): v for k, v in cfg.get("week_end", {}).items()})
    Sw, Sm, Sd = (load_series(grain_files(files.get(g, []), base), base) for g in ("week", "month", "day"))
    for ins, ents in Sw.items():
        bad = sorted({x for e in ents.values() for x in e if x.weekday() != week_end(ins)})
        assert not bad, (f"weekly insight {ins}: week dates {bad[:3]} do not end on weekday {week_end(ins)}; "
                         f"set config week_end for this dataset (card weeks run Saturday to Friday)")
    if cfg.get("drop_before"):
        first = d(cfg["drop_before"])
        for ents in Sw.values():
            for e in ents.values():
                for k in [k for k in e if k < first]:
                    e.pop(k)

    fill, log = resolve_fill(cfg, (Sw, Sm, Sd)), []

    def fill_for(src):
        missing = [i for i in ids(src) if i not in fill]
        assert not missing, f"no fill entry for insight(s) {missing}; give each dataset its data_library lag"
        return min(fill[i] for i in ids(src))

    controls = load_controls(cfg)
    check_controls(cfg, controls)
    log += [f"fill {i}: {fill[i]}" for i in sorted(fill)]
    log += fill_report(Sw, Sd, controls, sorted(Sw), sorted(Sd))
    lead = cfg["metrics"][0]["source"]
    labels = {}
    for m in cfg["metrics"]:
        if "insight" in m["source"] and m["source"].get("grain") != "month":
            labels.setdefault(m["source"]["insight"], m["label"].lower())
    totals = scoring_totals(cfg, controls)
    # a list scored against a total reads every row through it: that total alone decides the warning (among 8 US
    # ticket categories, one total dipping would be 1 of 9 and never warn)
    warnings = shared_dip(Sw, totals or controls, fill, labels, prior, prior_date, total=bool(totals))
    log += [f"FILL WARNING: {w}" for w in warnings]
    if cfg["meta"].get("warning"):
        # a Data note written by hand at an earlier run publishes unchanged unless someone re-checks it
        log.append("DATA NOTE: " + ("the builder's warning replaces the hand-written one in watchlist.json this run; "
                                    "delete meta.warning there" if warnings else
                                    "watchlist.json carries a hand-written meta.warning; re-check it against this "
                                    "run's plain YoY figures and revision log, then update or delete it")
                   + f" (\"{cfg['meta']['warning'][:80]}...\")")
    for name, ctl in controls.items():
        if ctl["kind"] == "category":
            for line in detect_break(pick(Sm, lead, ctl["members"], True), fill_for(lead)):
                log.append(f"CATEGORY BREAK? {name}: {line}. Gate 3: confirm, then replace it with a basket of "
                           f"{MIN_BASKET}+ brands")
        elif ctl["kind"] == "total":
            for line in detect_break(pick(Sm, lead, ctl["members"], True), fill_for(lead)):
                log.append(f"TOTAL BREAK? {name}: {line}. Every row is read against this total, so a break in it moves "
                           f"every gap; Gate 3: confirm, then start the list after it (drop_before)")
    log += total_check(cfg, Sw, controls, lead, fill_for(lead))
    log += category_size_check(cfg, Sm, controls, lead, fill_for(lead))
    log += name_break_check(cfg, Sw, lead, base)
    log += row_break_check(cfg, Sm, controls, lead, fill_for(lead))
    cal = cfg.get("calibration")
    since = []                      # every flaggable weekly z since the calibration, for the quarterly reminder

    rows, by_id = [], {}
    todo = []
    for n in cfg["names"]:
        todo.append(n)
        # a ticker's brands: read exactly like the ticker (same control, metrics, grains), shown by the page's
        # brand picker under the ticker's row; a brand never changes the row's status or its note
        todo += [{"id": b["id"], "name": b["name"], "control": n.get("control"),
                  "control_for": n.get("control_for"), "_parent": n} for b in n.get("brands", [])]
    for n in todo:
        parent = n.get("_parent")
        e = n["id"]
        lname = f"{parent['name']} / {n['name']}" if parent else n["name"]      # who a log line is about
        row = {"name": n["name"], "tag": n.get("tag", ""), "category": n.get("category", ""), "metrics": {},
               "history": {"weekly": {}, "monthly": {}}}
        notes, moved = [], []          # moved: each flagged metric's weekly z series, for the deep dive's anchor
        longs = []                     # the 1Y flag's readings past its line (Location lists)
        for m in cfg["metrics"]:
            src, key = m["source"], m["key"]
            cname = control_name(n, key)                # one control per metric (control_for), else the name's
            ctl = controls.get(cname, NO_CONTROL)
            members, is_cat, is_median, vs = read_as(ctl, e)
            clabel = control_label(cname, ctl, n)
            fd = fill_for(src)
            if src.get("grain") == "month":
                s = pick(Sm, src, e, False)
                done = [k for k in s if month_end(k.year, k.month) <= fd]
                last = max(done, default=None)
                prev = next((k for k in s if last and k.year == last.year - 1 and k.month == last.month), None)
                v = None if not last or prev is None or not s[prev] else 100 * (s[last] / s[prev] - 1)
                row["metrics"][key] = {"value": r1(v), "z": None}
                continue

            wds = {week_end(i) for i in ids(src)}
            assert len(wds) == 1, f"metric {key}: its insights' weeks end on different days {wds}"
            cut = friday_on_or_before(fd, wds.pop())
            weeks13 = [cut - k * WK for k in range(12, -1, -1)]
            rng = z_range(cut)                                   # prior 52 weeks, excluding the read window
            s = pick(Sw, src, e, False)
            use_ctl = m.get("z") == "basket" and members
            bs = pick(Sw, src, members, True) if use_ctl else None
            series_fn = series_fn_for(s, bs)
            unit, zlabel = ("pts", f"vs normal gap to {vs}") if use_ctl else (None, "vs own range")
            mu, sd = stats([series_fn(w) for w in rng])
            now = series_fn(cut)
            if cal and m.get("flag") and not parent and (cut - d(cal["to"])).days >= 7 * CAL_STALE_WEEKS:
                w = cut
                while w > d(cal["to"]):
                    mw, sw = stats([series_fn(x) for x in z_range(w)])
                    v = series_fn(w)
                    if v is not None and mw is not None and sw:
                        since.append(abs(r1((v - mw) / sw)))
                    w -= WK
            z = None if (now is None or mu is None or sd is None or not m.get("flag")) else (now - mu) / sd
            # decide on the σ the page shows (one decimal), so a note never disagrees with the row's status
            z = r1(z)
            row["metrics"][key] = {"value": r1(yoy4(s, cut)), "z": z}
            if not parent:
                # every name's levels, flagged or not, so the Compare chart's share of the list counts the whole list
                lw = level_weeks(s, cut, covered(Sw, src)) if "insight" in src else None
                lm = level_months(Sm, src, e, fd)
                if lw:
                    row.setdefault("levels", {}).setdefault("weekly", {})[key] = lw
                if lm:
                    row.setdefault("levels", {}).setdefault("monthly", {})[key] = lm

            if m.get("flag") and mu is not None:
                # an event names its entity ("all" for a calendar event such as a marketplace sale) and, optionally,
                # the metrics it belongs on (a marketplace's sale day belongs on that marketplace only)
                evs = [ev for ev in cfg.get("events", []) if ev.get("entity") in (e, "all", parent and parent["id"])
                       and key in ev.get("metrics", [key])]
                # an event is drawn only where the series moves at it; the rest are logged for Gate 4, never drawn.
                # A named event is tested on the row's scored series (its gap to the control, else its own YoY); a
                # calendar event ("all") moves the control too and cancels out of the gap, so it is tested on the
                # name's own YoY, where it shows when its date shifts between years.
                own_fn = series_fn_for(s, None)
                kept = []
                for ev in evs:
                    x = d(ev["date"])
                    if x > cut or x < cut - 3 * 52 * WK:
                        continue                                   # outside every chart: nothing to draw or test
                    ok, ez, ew = event_move(own_fn if ev.get("entity") == "all" else series_fn, x, cut, thr)
                    if ok:
                        kept.append(ev)
                        log.append(f"EVENT KEPT {lname} {key}: {x} {ev['label']} ({ez:+.1f}σ change in the 4 weeks to {ew})")
                    elif ez is None:
                        log.append(f"EVENT DROPPED {lname} {key}: {x} {ev['label']}: not enough history before it "
                                   f"to test for a move")
                    else:
                        log.append(f"EVENT DROPPED {lname} {key}: {x} {ev['label']}: no move past ±{thr}σ "
                                   f"({ez:+.1f}σ change in the 4 weeks to {ew})")
                evs = kept
                hw = weekly_years(s, bs if use_ctl else None, cut, evs)
                if hw:
                    hw["format"] = m.get("levelFormat", "price" if "ratio" in src else "count")
                    hw["zLabel"] = zlabel
                    if use_ctl:
                        hw["vs"] = vs
                    hw["why"] = why_view(s, bs if use_ctl else None, series_fn, cut, rng, mu, sd,
                                         clabel if use_ctl else None)
                    row["history"]["weekly"][key] = hw
                    if hw["why"] and z is not None:
                        moved.append({"key": key, "label": m["label"], "z": z, "why": hw["why"], "cut": cut})
                hm = monthly_years(Sm, Sd, src, e, members if use_ctl else None, fd, evs)
                if hm:
                    hm["format"] = m.get("levelFormat", "price" if "ratio" in src else "count")
                    if use_ctl:
                        hm["vs"] = vs
                    hm["why"] = why_monthly(Sm, src, e, members if use_ctl else None, fd,
                                            clabel if use_ctl else None)
                    row["history"]["monthly"][key] = hm
                else:
                    log.append(f"{lname} {key}: no monthly overlay (needs 11 complete months and two years before them)")
            if key == cfg["trend"]["metric"]:
                row["trend"] = [r1(series_fn(w)) for w in weeks13]
                row["trendZ"] = r1(z)
            if key == cfg["tail"].get("metric") and cfg["tail"].get("what") == "control_value" and use_ctl:
                row["tail"] = r1(yoy4(bs, cut))
            if key == cfg["tail"].get("metric") and cfg["tail"].get("what") == "national_gap" and not parent:
                # is the move the metro's own? The same category against the same total in the US, built the same
                # way as the row's gap, so the two gaps compare point for point
                us_cat = controls[n["national"]]["members"]
                ns = pick(Sw, src, us_cat, True)
                nb = pick(Sw, src, name_members(controls[cfg["tail"]["total"]], us_cat[0]), True)
                gap = series_fn_for(ns, nb)(cut)
                row["tail"] = None if gap is None else sg(gap, " pts")        # the template prints text as given
                row["control"] = f"{n['national']} vs {controls[cfg['tail']['total']]['label']}"

            # ---- two-year check on every flagged or edging metric: is the move the year-ago comparison?
            if z is not None and abs(z) >= edge:
                mu2, sd2 = stats([series_fn(w, 104) for w in rng])
                now2 = series_fn(cut, 104)
                if mu2 is not None and now2 is not None and sd2:
                    z2 = (now2 - mu2) / sd2
                    yago = series_fn(cut - 52 * WK)
                    what, unit_s = ("gap", " pts") if use_ctl else ("YoY", "%")
                    log.append(f"{lname} {key}: z {z:+.2f}; two-year z {z2:+.2f}; {what} a year ago {yago:+.1f}")
                    if abs(z2) < edge and abs(z) >= edge:      # flagged or edging (v1.11: edging rows get it too)
                        notes.append((abs(z), 0, f"{m['label']}: lapping a {'weak' if z > 0 else 'strong'} year ({what} a year "
                                                 f"ago {sg(yago, unit_s)}); on two years it is normal"))
            # ---- 1Y flag (lists with a long_line; Location by default): has the gap moved away from where it sat a year ago, and stayed there?
            # The weekly z reads against the last 52 weeks, so a move that has lasted months is its own normal; this
            # reads the last 13 weeks' average against a fixed window that ends a year before the cut
            if setting(cfg, "long_line") is not None and m.get("flag") and not parent:
                rec = [x for x in (series_fn(cut - k * WK) for k in range(LONG_WEEKS)) if x is not None]
                mub, sdb = stats([series_fn(cut - k * WK) for k in range(*LONG_BASE)], minimum=40)
                if len(rec) >= LONG_WEEKS - 3 and mub is not None and sdb:
                    avg = st.mean(rec)
                    z1 = r1((avg - mub) / sdb)
                    u = " pts" if use_ctl else "%"
                    row["metrics"][key]["z1y"] = z1
                    row["metrics"][key]["long"] = {"avg": r1(avg), "base": r1(mub), "sd": r1(sdb),
                                                   "unit": u.strip()}
                    line1 = setting(cfg, "long_line")
                    log.append(f"{lname} {key}: 1Y z {z1:+.1f} (13-week average {sg(avg, u)} against "
                               f"{sg(mub, u)} ± {sdb:.1f} a year earlier)")
                    if abs(z1) >= line1:
                        log.append(f"1Y FLAG {lname} {key} {sg(z1, 'σ')}")
                        longs.append((abs(z1), m, avg, mub, sdb, z1, use_ctl))
                else:
                    log.append(f"{lname} {key}: no 1Y reading (needs 10 of the last 13 weeks and 40 of the 52 a "
                               f"year earlier)")
            # ---- a median control: the name's rank among its members (one brand barely moves a median)
            if use_ctl and is_median and z is not None and abs(z) >= edge:
                vals = [(x, yoy4(pick(Sw, src, x, False), cut)) for x in members] + [(None, yoy4(s, cut))]
                vals = [(x, v) for x, v in vals if v is not None]
                if len(vals) > 2 and vals[-1][0] is None:
                    order = [x for x, _ in sorted(vals, key=lambda t: -t[1])]
                    rank, peer_med = 1 + order.index(None), st.median([v for x, v in vals if x is not None])
                    log.append(f"{lname} {key}: rank {rank} of {len(vals)} on 4-week YoY; peer median {peer_med:+.1f}%")
                    notes.append((abs(z), 1, f"{m['label']}: {ordinal(rank)} of the {len(vals)} "
                                             f"{ctl.get('label') or cname} on 4-week YoY "
                                             f"({sg(yoy4(s, cut), '%')} vs their median of {sg(peer_med, '%')})"))
            # ---- drop-one-brand on summed baskets
            if use_ctl and ctl["kind"] in ("basket", "peers") and not is_median and z is not None and abs(z) >= edge:
                zs = []
                for x in members:
                    bx = pick(Sw, src, [y for y in members if y != x], True)
                    gx = lambda w: (None if yoy4(s, w) is None or yoy4(bx, w) is None else yoy4(s, w) - yoy4(bx, w))
                    mux, sdx = stats([gx(w) for w in rng])
                    if mux is not None and sdx and gx(cut) is not None:
                        zs.append((x, (gx(cut) - mux) / sdx))
                band = lambda v: 2 if abs(v) >= thr else 1 if abs(v) >= edge else 0
                if zs:
                    log.append(f"{lname} {key}: drop-one z range {min(v for _, v in zs):+.2f} to {max(v for _, v in zs):+.2f}")
                flips = [(x, zx) for x, zx in zs if band(zx) != band(z)]
                if flips:
                    x, zx = max(flips, key=lambda t: abs(t[1] - z))
                    label = cfg.get("entity_names", {}).get(str(x), str(x))
                    notes.append((abs(z), 1, f"{m['label']} depends on one brand: without {label} in the basket it reads "
                                             f"{sg(zx, 'σ')}"))
        # one note per row: the one about its biggest move; a lapped year outranks a one-brand dependency
        if notes:
            best = max(notes, key=lambda t: (t[0], -t[1]))
            for _, _, text in notes:
                if text != best[2]:
                    log.append(f"{lname} note not shown (one per row): {text}")
            row["note"] = best[2]
        if longs:                      # the 1Y flag leads the row's note: nothing else on the page shows it
            _, m1, avg, mub, sdb, z1, gap = max(longs, key=lambda t: t[0])
            u = " pts" if gap else "%"
            text = (f"1Y: {m1['label'].lower()} {'gap' if gap else 'YoY'} averaged {sg(avg, u)} over the last "
                    f"{LONG_WEEKS} weeks, against {sg(mub, u)} ± {sdb:.1f} a year earlier ({sg(z1, 'σ')})")
            # the note's text too, so the page's 1Y view (template v1.15) can leave it out: the cells carry it there
            row["long"] = {"metric": m1["label"], "key": m1["key"], "z": z1, "note": text}
            row["note"] = text + ("; " + row["note"] if row.get("note") else "")
        if n.get("note"):
            row["note"] = n["note"] + ("; " + row["note"] if row.get("note") else "")
        assert setting(cfg, "deep_dive_reports") or not n.get("deep_dive"), \
            f"{n['name']}: this list's rows hand off to no report (deep_dive_reports is empty); remove deep_dive"
        if not parent and setting(cfg, "deep_dive_reports"):         # e.g. a Location list hands off to no report
            row["deepDive"] = dd = deep_dive(cfg, n, row, moved, thr, warnings)
            if dd["anchor"]:
                x = dd["anchor"]
                log.append(f"DEEP DIVE {lname}: {dd['report']}, anchored on {x['metric'].lower()} {sg(x['z'], 'σ')} "
                           f"(crossed {x['crossed']}, began {x['began'] or 'before the view'}; events searched "
                           f"{x['from']} to {x['to']} and a year earlier)")
        if parent:
            add_contrib(cfg, row, e, parent["id"], by_id[parent["id"]], Sw, Sm, fill_for)
            for k in ("tag", "category", "note", "trend", "trendZ", "tail"):
                row.pop(k, None)
            by_id[parent["id"]].setdefault("brands", []).append(row)
            continue
        by_id[e] = row
        rows.append(row)

    lead_fill = fill_for(lead)
    lead_wd = week_end(ids(lead)[0])
    subs_cut = friday_on_or_before(lead_fill, lead_wd).isoformat()
    subs = {"cut": f"{friday_on_or_before(lead_fill, lead_wd):%b %-d, %Y}", "fill": f"{lead_fill:%b %-d, %Y}"}
    meta = {k: (v.format(**subs) if isinstance(v, str) else
                {kk: vv.format(**subs) for kk, vv in v.items()} if isinstance(v, dict) else v)
            for k, v in cfg["meta"].items()}
    meta.setdefault("illustrative", False)
    meta["cut"], meta["fill"] = subs["cut"], subs["fill"]      # template v1.10 dates the open row's title; v1.11 prints "Data to <fill>"
    ll = setting(cfg, "long_line")
    if ll is not None:   # template v1.15: the Weekly / 1Y switch (opens on 1Y), its own fixed line and chip choices
        meta["longLine"] = ll
        meta["longThresholds"] = [round(ll - 0.5, 1), ll, round(ll + 0.5, 1)]
    extra = []
    if cfg.get("excluded"):
        extra.append("Not on this page: " + "; ".join(f"{x['name']} ({x['reason']})" for x in cfg["excluded"]) + ".")
    if cal:
        gap = round(thr - edge, 1)
        meta["defaultThreshold"], meta["watchGap"] = thr, gap
        meta["thresholds"] = [round(thr - gap, 1), thr, round(thr + gap, 1)]
        if cal.get("note"):
            extra.append(f"Flag lines are the defaults, ±{thr}σ and ±{edge}σ: {cal['note']}.")
        else:
            extra.append(f"Flag lines are set from this list's own history ({d(cal['from']):%b %Y} to "
                         f"{d(cal['to']):%b %Y}): {cal['share_beyond_flag']}% of weekly readings landed beyond "
                         f"±{thr}σ and {cal['share_beyond_edge']}% beyond ±{edge}σ.")
        log.append(f"flag lines: ±{thr}σ, edging ±{edge}σ, calibrated {cal['calibrated_on']} on {cal['readings']} readings")
        if json.loads(json.dumps(list_key(cfg))) != cal.get("list"):
            log.append("CALIBRATION: the names, controls or metrics have changed since the list was calibrated; "
                       "run calibrate and approve the new lines")
        if since:
            weeks = (d(subs_cut) - d(cal["to"])).days // 7
            share = round(100 * sum(z >= thr for z in since) / len(since), 1)
            log.append(f"CALIBRATION: {weeks} weeks old; {share}% of weekly readings since {cal['to']} landed beyond "
                       f"±{thr}σ (about {round(100 * (1 - CAL_FLAG_P))}% expected); run calibrate to refresh")
    if extra:
        meta["note"] = (meta.get("note", "") + " " + " ".join(extra)).strip()
    # template v1.12 Compare: the chart opens on the five names at the top of the list (largest σ) unless the
    # config names its own ("compare": {"defaults": [names on the list], "show": false to hide the chart})
    if cfg.get("compare"):
        on_list = [r["name"] for r in rows]
        comp = {}
        if "show" in cfg["compare"]:
            comp["show"] = bool(cfg["compare"]["show"])
        picks = cfg["compare"].get("defaults") or []
        unknown = [x for x in picks if x not in on_list]
        if unknown:
            log.append("COMPARE: not names on this list, left out of the chart's defaults: " + ", ".join(unknown))
        picks = [x for x in picks if x in on_list]
        if len(picks) > COMPARE_MAX:
            log.append(f"COMPARE: the chart draws {COMPARE_MAX} lines at a time; defaults after the {COMPARE_MAX}th left out: "
                       + ", ".join(picks[COMPARE_MAX:]))
        if picks:
            comp["defaults"] = picks[:COMPARE_MAX]
        if comp:
            meta["compare"] = comp
    shared = shared_move(cfg, rows, edge, log)
    if warnings:
        own = [m["label"] for m in cfg["metrics"] if m.get("flag") and m.get("z") != "basket"]
        if own:
            # own-history metrics have no control to cancel a shared dip, so say which ones it can flag
            names = own[0] if len(own) == 1 else ", ".join(own[:-1]) + " and " + own[-1].lower()
            warnings.append(f"{names} {'is' if len(own) == 1 else 'are'} read against each name's own history, "
                            f"so a dip every name shares can flag {'it' if len(own) == 1 else 'them'}.")
        # template v1.10: a warning every row is read through goes above the table, not in the method notes
        text = " ".join(warnings)
        meta["warning"] = "Read the latest weeks with care. " + text
    if shared:
        meta["warning"] = ((meta["warning"] + " ") if meta.get("warning") else "") + " ".join(shared)
    data = {"meta": meta,
            "columns": {"groups": cfg["groups"],
                        "metrics": [{k: m[k] for k in ("key", "header", "label", "flag")} for m in cfg["metrics"]],
                        "trend": {"header": cfg["trend"]["header"], "name": cfg["trend"]["name"]},
                        "tail": {"header": cfg["tail"]["header"], "format": cfg["tail"]["format"]}},
            "rows": rows}
    snapshot = {str(i): {str(e): {k.isoformat(): v for k, v in ser.items() if k > lead_fill - 10 * WK}
                         for e, ser in ents.items()} for i, ents in Sw.items()}
    return data, log, snapshot


SHARE_STEP = 1.5   # a row's share of its total moving 1.5x against the same 4 weeks a year earlier is a build gap
MIN_OUTSIDE = 0.30  # spending outside the list must be 30%+ of the total to be every row's benchmark


def total_check(cfg, Sw, controls, lead, fd):
    """A total is a control only if every row read against it is a part of it, built the same way (same insight,
    combined row, panel and location key). A total built otherwise still passes every other check and skews
    every gap, so at setup, on the lead metric's weekly level over the last 52 weeks: no row at or above the total
    in any week, the rows together below it, and each row's share of it steady against the same 4 weeks a year
    earlier (a step is a definition gap, not demand). Shares are logged for Gate 3 to judge as believable. The US
    total of a national_gap tail is checked against the names' US categories the same way."""
    if "insight" not in lead:
        return []
    ser = Sw.get(lead["insight"], {})
    lead_key = cfg["metrics"][0]["key"]
    tail = cfg.get("tail", {})
    groups = defaultdict(list)                       # total control -> [(row label, entity id)]
    for n in cfg["names"]:
        c = control_name(n, lead_key)
        if controls.get(c, {}).get("kind") == "total":
            groups[c].append(part_at(cfg, n, controls[c].get("place")))
        if tail.get("what") == "national_gap" and n.get("national"):
            groups[tail["total"]].append((n["national"], controls[n["national"]]["members"][0]))
    out = []
    for cname, parts in groups.items():
        parts = list(dict.fromkeys(parts))
        t = ser.get(controls[cname]["members"][0], {})
        weeks = sorted(w for w in t if w <= fd)[-52:]
        if not weeks:
            out.append(f"TOTAL CHECK {cname}: no weekly rows pulled; it cannot be a control until it has them")
            continue
        over = [(lbl, sum(1 for w in weeks if ser.get(e, {}).get(w, 0) >= t[w])) for lbl, e in parts]
        for lbl, k in over:
            if k:
                out.append(f"TOTAL CHECK {cname}: {lbl} came out at or above the total in {k} of {len(weeks)} weeks, "
                           f"so the total is not built like its rows. Gate 3: stop; re-probe the total before any build")
        both = sum(1 for w in weeks if sum(ser.get(e, {}).get(w, 0) for _, e in parts) >= t[w])
        if both:
            out.append(f"TOTAL CHECK {cname}: the rows together came out at or above the total in {both} of "
                       f"{len(weeks)} weeks; the rows overlap or the total is narrower than they are. Gate 3: stop")
        shares = []
        for lbl, e in parts:
            r = ser.get(e, {})
            sh = {w: wsum(r, w) / wsum(t, w) for w in weeks if wsum(r, w) and wsum(t, w)}
            if not sh:
                continue
            shares.append(f"{lbl} {100 * st.median(sh.values()):.1f}%")
            steps = [(w, sh[w], wsum(r, w - 52 * WK) / wsum(t, w - 52 * WK)) for w in sh
                     if wsum(r, w - 52 * WK) and wsum(t, w - 52 * WK)]
            big = [x for x in steps if max(x[1], x[2]) / min(x[1], x[2]) >= SHARE_STEP]
            if big:
                w, now, ago = max(big, key=lambda x: max(x[1], x[2]) / min(x[1], x[2]))
                out.append(f"TOTAL CHECK {cname}: {lbl}'s share of the total was {100 * now:.1f}% in the 4 weeks to "
                           f"{w:%b %-d, %Y} against {100 * ago:.1f}% a year earlier, a step in how one of them is "
                           f"built. Gate 3: confirm, then fix the row or the total")
        if controls[cname].get("less") == "list":
            # every row reads against what is left of the total; too little left is a thin, noisy benchmark
            left = minus(t, [ser.get(e, {}) for _, e in parts])
            sh = [wsum(left, w) / wsum(t, w) for w in weeks if wsum(left, w) is not None and wsum(t, w)]
            if sh:
                mid = st.median(sh)
                shares.append(f"outside the list {100 * mid:.1f}%")
                if mid < MIN_OUTSIDE:
                    out.append(f"TOTAL CHECK {cname}: spending outside the list is {100 * mid:.1f}% of the total, under "
                               f"the {MIN_OUTSIDE:.0%} every row's benchmark needs. Gate 3: drop a large category from the "
                               f"list, or read each row against the total less itself (\"less\": \"row\") and say "
                               f"that one row's move then shows on the others")
        if shares:
            out.append(f"TOTAL SHARES {cname} (median share of the total, 4 weeks at a time, last 52 weeks; Gate 3: "
                       f"are they believable?): " + ", ".join(shares))
    return out


def category_size_check(cfg, Sm, controls, lead, fd):
    """A category smaller than a name it controls cannot be that name's control (coffee pilot: a category about a
    tenth of one member's spend, and changing in makeup). Compares the last 12 complete months of the lead
    metric's level."""
    if "insight" not in lead:
        return []
    ser = Sm.get(lead["insight"], {})

    def last12(x):
        months = sorted(k for k in x if month_end(k.year, k.month) <= fd)[-12:]
        return sum(x[k] for k in months) if len(months) == 12 else None

    out = []
    for cname, ctl in controls.items():
        if ctl["kind"] != "category":
            continue
        c = last12(ser.get(ctl["members"][0], {}))
        big = [(n["name"], last12(ser.get(n["id"], {}))) for n in cfg["names"] if n.get("control") == cname]
        big = [(nm, v) for nm, v in big if v and c is not None and v > c]
        if big:
            nm, v = max(big, key=lambda t: t[1])
            out.append(f"CATEGORY TOO SMALL? {cname}: its last 12 months are {c / v:.0%} of {nm}'s alone, so it cannot "
                       f"be the control for {'it' if len(big) == 1 else 'the names it controls'}. Gate 3: use a peers "
                       f"control or a basket of {MIN_BASKET}+ brands")
    return out


def row_break_check(cfg, Sm, controls, lead, fd):
    """For a row that is itself a category (a Location list's rows: a category at a place, read against the same
    category elsewhere), two break checks on calendar months. The row's own series, as for a category control. And
    the row against its category control (the place's level over the control's): a remap that hits the place and
    the control equally cancels in the gap, but one that hits them unequally reads as a move in every week the gap
    spans (the restaurants step of Aug 2024 hit one metro area checked and not another). Gate 3 decides."""
    if "insight" not in lead:
        return []
    reps = {int(k): v for k, v in cfg.get("representations", {}).items()}
    cat_real = {carc_id(cfg, c["category"]) for c in cfg["controls"].values() if "category" in c}
    lead_key = cfg["metrics"][0]["key"]
    out = []
    for n in cfg["names"]:
        e = n["id"]
        cname = control_name(n, lead_key)
        ctl = controls.get(cname, {})
        is_row = carc_id(cfg, e) in cat_real or ctl.get("kind") == "total"   # a row read against a total is a category
        if reps.get(e, "category" if is_row else None) != "category":
            continue
        own = pick(Sm, lead, e, False)
        for line in detect_break(own, fd):
            out.append(f"CATEGORY BREAK? {n['name']} (a row): {line}. Gate 3: confirm, then rebuild it from brands "
                       f"or move it to excluded")
        if ctl.get("kind") in ("category", "total"):
            # against a total the control is the total less the row: a remap between categories moves the row and
            # leaves the total, so it no longer cancels and reads as a move for a year
            c = pick(Sm, lead, name_members(ctl, e), True)
            rel = {k: own[k] / c[k] for k in own if c.get(k)}
            for line in detect_break(rel, fd):
                out.append(f"UNEQUAL BREAK? {n['name']} against {control_label(cname, ctl, n)}: its level relative to the control's "
                           f"{line.replace('YoY ran', 'moved', 1)}. A break that hit one side only reads as a move; "
                           f"Gate 3: confirm, then exclude the row across those months")
    return out


def name_break_check(cfg, Sw, lead, base):
    """A name whose own level steps by BREAK_FACTOR or more between two 8-week blocks, or whose online share
    collapses or appears from almost nothing, has a break in how the panel sees it, not a demand move (coffee
    pilot: one brand's spend stepped up ~40x in one month; another's online spend dropped out). Its YoY and z are
    wrong for the year after: exclude it, or wait out the year."""
    if "insight" not in lead:
        return []
    ins, out = lead["insight"], []
    # the online share comes from the monthly pulls, the grain that keeps the split (split_call); 3-month blocks
    shares = method_shares(grain_files(cfg["files"].get("month", []), base), base, ins)
    for n in cfg["names"]:
        ser = Sw.get(ins, {}).get(n["id"], {})
        ks = sorted(ser)
        worst = None
        for i in range(16, len(ks) + 1):
            a, b = st.mean(ser[k] for k in ks[i - 8:i]), st.mean(ser[k] for k in ks[i - 16:i - 8])
            if a > 0 and b > 0:
                f = max(a / b, b / a)
                if worst is None or f > worst[0]:
                    worst = (f, ks[i - 8], a > b)
        if worst and worst[0] >= BREAK_FACTOR:
            out.append(f"NAME BREAK? {n['name']}: its level stepped {'up' if worst[2] else 'down'} {worst[0]:.0f}x around "
                       f"{worst[1]:%b %-d, %Y}. Gate 3: confirm; if it is a data break, exclude the name until a year has "
                       f"passed since")
        sh = shares.get(n["id"], {})
        ks = sorted(sh)
        for i in range(6, len(ks) + 1):
            a, b = st.mean(sh[k] for k in ks[i - 3:i]), st.mean(sh[k] for k in ks[i - 6:i - 3])
            if max(a, b) >= 0.10 and min(a, b) <= max(a, b) / BREAK_FACTOR:
                out.append(f"NAME BREAK? {n['name']}: its online share of spend went from {b:.0%} to {a:.0%} around "
                           f"{ks[i - 3]:%b %Y}. Gate 3: confirm; the year after it reads a different basis")
                break
    return out


def method_shares(paths, base, ins):
    """{entity: {date: online share}} for one insight from the CSVs given (the monthly ones; a later file wins,
    as in load_series). Periods saved as a combined total carry no method and are left out."""
    rows = {}
    for p in paths:
        with open(base / p) as fh:
            for r in csv.DictReader(fh):
                if int(r["insight_id"]) == ins and r.get("transaction_method"):
                    rows[(int(r["entity_id"]), d(r["date"]), r["transaction_method"])] = float(r["value"])
    on, tot = defaultdict(float), defaultdict(float)
    for (e, x, mth), v in rows.items():
        tot[(e, x)] += v
        if mth.lower() == "online":
            on[(e, x)] += v
    out = defaultdict(dict)
    for (e, x), t in tot.items():
        if t > 0:
            out[e][x] = on[(e, x)] / t
    return out


def cal_lines(zs):
    """(flag line, edging line, note) from a list's past |z| readings: the 95th and 90th percentiles (nearest
    rank), rounded to 0.1, never below the default lines; too few readings keeps the defaults, with the reason."""
    zs = sorted(zs)
    if len(zs) < CAL_MIN_READINGS:
        return (CAL_FLOOR_FLAG, CAL_FLOOR_EDGE,
                f"the list has {len(zs)} weekly readings, fewer than the {CAL_MIN_READINGS} a calibration needs")
    q = lambda p: zs[max(0, math.ceil(p * len(zs)) - 1)]
    flag = max(round(q(CAL_FLAG_P), 1), CAL_FLOOR_FLAG)
    return flag, min(max(round(q(CAL_EDGE_P), 1), CAL_FLOOR_EDGE), round(flag - 0.1, 1)), None


def calibrate(cfg, base):
    """The list's flag and edging lines from its own history: every flaggable weekly metric of every name scored at
    each of the last CAL_WEEKS cutoffs, the same way as the row (gap to the control, or own YoY, against the 52
    weeks before, the read window left out). Returns the "calibration" block and a log."""
    WEEK_END.clear()
    WEEK_END.update({int(k): v for k, v in cfg.get("week_end", {}).items()})
    files = cfg["files"]
    Sw, Sm, Sd = (load_series(grain_files(files.get(g, []), base), base) for g in ("week", "month", "day"))
    if cfg.get("drop_before"):
        first = d(cfg["drop_before"])
        for ents in Sw.values():
            for e in ents.values():
                for k in [k for k in e if k < first]:
                    e.pop(k)
    fill = resolve_fill(cfg, (Sw, Sm, Sd))
    controls = load_controls(cfg)
    zs, cuts = [], []
    for n in cfg["names"]:
        e = n["id"]
        for m in cfg["metrics"]:
            src = m["source"]
            if not m.get("flag") or src.get("grain") == "month":
                continue
            members = read_as(controls.get(control_name(n, m["key"]), NO_CONTROL), e)[0]
            cut = friday_on_or_before(min(fill[i] for i in ids(src)), week_end(ids(src)[0]))
            s = pick(Sw, src, e, False)
            use_ctl = m.get("z") == "basket" and members
            f = series_fn_for(s, pick(Sw, src, members, True) if use_ctl else None)
            weeks = [cut - k * WK for k in range(CAL_WEEKS)]
            vals = {w: f(w) for w in {x for w in weeks for x in (w, *z_range(w))}}
            for w in weeks:
                mu, sd = stats([vals[x] for x in z_range(w)])
                if vals[w] is not None and mu is not None and sd:
                    zs.append(abs(r1((vals[w] - mu) / sd)))
            cuts += [weeks[-1], weeks[0]]
    zs.sort()
    q = lambda p: zs[max(0, math.ceil(p * len(zs)) - 1)]
    flag, edge, note = cal_lines(zs)
    share = lambda line: round(100 * sum(z >= line for z in zs) / len(zs), 1) if zs else None
    block = {"flag": flag, "edge": edge, "readings": len(zs),
             "from": min(cuts).isoformat() if cuts else None, "to": max(cuts).isoformat() if cuts else None,
             "share_beyond_flag": share(flag), "share_beyond_edge": share(edge),
             "calibrated_on": str(cfg.get("as_of") or date.today()), "note": note,
             "list": json.loads(json.dumps(list_key(cfg)))}
    log = [f"{len(zs)} weekly readings ({block['from']} to {block['to']}): 90th percentile |z| "
           f"{q(CAL_EDGE_P) if zs else None}, 95th {q(CAL_FLAG_P) if zs else None}",
           f"flag line ±{flag}σ ({block['share_beyond_flag']}% of readings beyond), edging ±{edge}σ "
           f"({block['share_beyond_edge']}% beyond)" + (f"; defaults kept: {note}" if note else "")]
    return block, log


def ordinal(k):
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


def add_contrib(cfg, row, b, t, trow, Sw, Sm, fill_for):
    """For a brand under a ticker: on each level metric's weekly and monthly card, the brand's change as points of
    the ticker's YoY (4 weeks to the cut, and the latest complete month), so the brand picker shows what it added
    to the ticker. A ratio (ticket) has no contribution."""
    for m in cfg["metrics"]:
        src, key = m["source"], m["key"]
        if "insight" not in src or src.get("grain") == "month":
            continue
        fd = fill_for(src)
        hw = row["history"]["weekly"].get(key)
        if hw:
            cut = friday_on_or_before(fd, week_end(src["insight"]))
            bs, ts = pick(Sw, src, b, False), pick(Sw, src, t, False)
            bn, ba, ta, tn = wsum(bs, cut), wsum(bs, cut - 52 * WK), wsum(ts, cut - 52 * WK), wsum(ts, cut)
            if None not in (bn, ba, tn) and ta:
                hw["contrib"], hw["total"] = r1(100 * (bn - ba) / ta), r1(100 * (tn / ta - 1))
        hm = row["history"]["monthly"].get(key)
        if hm:
            bs, ts = pick(Sm, src, b, False), pick(Sm, src, t, False)
            done = [k for k in ts if month_end(k.year, k.month) <= fd]
            last = max(done, default=None)
            key_of = lambda ser, y, mo: next((k for k in ser if k.year == y and k.month == mo), None)
            if last:
                bl, bp = key_of(bs, last.year, last.month), key_of(bs, last.year - 1, last.month)
                tp = key_of(ts, last.year - 1, last.month)
                if None not in (bl, bp, tp) and ts[tp]:
                    hm["contrib"] = r1(100 * (bs[bl] - bs[bp]) / ts[tp])
                    hm["total"] = r1(100 * (ts[last] / ts[tp] - 1))


def resolve_fill(cfg, grains):
    """{insight: fill date}. A config entry is a date (set by hand at Gate 3) or {"lag_days": N} from the
    dataset's data_library tearsheet lag (the default): the newest date the pulls returned for that insight,
    but no later than cfg["as_of"] (the run date) less the lag."""
    as_of = d(cfg["as_of"]) if cfg.get("as_of") else None
    out = {}
    for k, v in cfg["fill"].items():
        i = int(k)
        if isinstance(v, str):
            out[i] = d(v)
            continue
        assert as_of, "a lag_days fill needs the run date in config 'as_of'"
        newest = max((x for S in grains for ser in S.get(i, {}).values() for x in ser), default=None)
        assert newest, f"insight {i}: no rows pulled, so no fill date"
        out[i] = min(newest, as_of - timedelta(days=v["lag_days"]))
    return out


def shared_dip(Sw, controls, fill, labels=None, prior=None, prior_date=None, drop=5.0, share=2 / 3, total=False):
    """Warnings, never overrides, in plain figures a reader can tie out: when a list's controls dip in the newest
    weeks (each of the last two weeks' YoY `drop`+ points below the median YoY of the 8 weeks before), say each
    dipping control's YoY for those two weeks against its range over the four weeks before, and whether each week
    held since the last run's snapshot (`prior`). The gap-to-median that detects the dip is never printed: on an
    auto service list (Dec 2026) "8 to 17 points below its recent pace" could not be tied to anything on the page.
    A dip can be data still arriving or a real move; only a re-pull tells them apart.
    Who must dip: with one control, that control (every row is read through it: an auto service list had no
    warning at all under the old two-control floor); with more, two-thirds of them and at least two (an apparel
    pilot had three categories fall 10-20 points together while one noisy category did not, and one of three
    dipping is that category's own move)."""
    labels, prior = labels or {}, prior or {}
    found = []                                      # (insight, n controls, [(name, members, yy, weeks)])
    for ins in sorted(Sw):
        if ins not in fill or not controls:
            continue
        cut = friday_on_or_before(fill[ins], week_end(ins))
        hits, n = [], 0
        for name, ctl in controls.items():
            s = basket(Sw[ins], ctl["members"])
            yy = {w: 100 * (s[w] / s[w - 52 * WK] - 1) for w in s if s.get(w - 52 * WK) and w <= cut}
            ks = sorted(yy)
            if len(ks) < 12:
                continue
            n += 1
            base = st.median(yy[k] for k in ks[-10:-2])
            if max(yy[k] - base for k in ks[-2:]) > -drop:
                continue
            hits.append((name, ctl["members"], yy, ks))
        k = len(hits)
        if k and k >= share * n and (k >= 2 or n == 1):
            found.append((ins, n, hits))
    if not found:
        return []

    def held(ins, members, w):
        """'held', 'revised <pct>' or None (not in the last run's snapshot) for one control's week."""
        old = prior.get(str(ins), {})
        pairs = [(old.get(str(m), {}).get(w.isoformat()), Sw[ins].get(m, {}).get(w)) for m in members]
        pairs = [(o, v) for o, v in pairs if o and v is not None]
        if not pairs:
            return None
        o, v = sum(p[0] for p in pairs), sum(p[1] for p in pairs)
        return "held" if abs(v / o - 1) < 0.005 else f"revised {100 * (v / o - 1):+.1f}%"

    def pct(x):
        return f"{x:+.1f}%".replace("-", "\u2212")

    out, status = [], {}
    for ins, n, hits in found:
        label = labels.get(ins, f"insight {ins}")
        if n > 1:
            who = ("Both" if n == 2 else f"All {n}") if len(hits) == n else f"{len(hits)} of {n}"
            out.append(f"{who} controls dipped together on {label} in the newest two weeks.")
        for name, members, yy, ks in hits[:3]:
            w1, w2 = ks[-2:]
            before = [yy[k] for k in ks[-6:-2]]
            out.append(f"{name} {label}: {pct(yy[w1])} year over year in the week to {w1:%b %-d} and "
                       f"{pct(yy[w2])} in the week to {w2:%b %-d}, against {pct(min(before))} to {pct(max(before))} "
                       f"in the four weeks before.")
            for w in (w1, w2):
                status.setdefault(w, []).append(held(ins, members, w))
        if len(hits) > 3:
            out.append(f"{len(hits) - 3} more controls moved the same way.")
    since = f" since the {d(prior_date):%b %-d} run" if prior_date else ""
    notes, pending = [], []
    for w, st_ in sorted(status.items()):
        revised = [x for x in st_ if x and x.startswith("revised")]
        if revised:
            notes.append(f"The week to {w:%b %-d} was {revised[0]}{since}, so it was still filling in.")
        elif st_ and all(x == "held" for x in st_):
            notes.append(f"The week to {w:%b %-d} is unchanged{since}.")
        else:
            pending.append(f"{w:%b %-d}")
    if pending:
        notes.append(f"The week{'s' if len(pending) > 1 else ''} to {' and '.join(pending)} "
                     f"{'have' if len(pending) > 1 else 'has'} not been pulled again yet; next week's run shows "
                     f"whether {'they hold' if len(pending) > 1 else 'it holds'}.")
    out += notes + (["Each row is part of this total, so a dip they share mostly cancels in the gaps; the "
                     "year-over-year figures carry it in full."] if total else
                    ["It lifts every name's gap to its control."])
    return [" ".join(out)]


def revisions(old, new, min_pct=0.5):
    """Lines for every value present in both snapshots that moved by min_pct% or more."""
    out = []
    for i, ents in new.items():
        for e, ser in ents.items():
            for k, v in sorted(ser.items()):
                was = old.get(i, {}).get(e, {}).get(k)
                if was and abs(v / was - 1) * 100 >= min_pct:
                    out.append(f"REVISION insight {i} entity {e} week {k}: {was:,.0f} -> {v:,.0f} ({100 * (v / was - 1):+.1f}%)")
    return out


# ---------------------------------------------------------------- refresh: plan and save
REPULL_WEEKS, REPULL_MONTHS = 8, 2       # re-pulled every run, so late-arriving data is replaced
SETUP_WEEKS, SETUP_MONTHS = 165, 36      # two-year check (104 wks) + a year of range + 13 shown; overlay 11 + 24 mo
MAX_ROWS = 96                            # ~100 rows a call (references/pull-sizing.md); config "rows_per_call" per dataset


# Rows a call may return, by (insight, location_resolution), for datasets tested at that size: each returned a complete
# table in a billed test, its values matching a smaller pull (references/pull-sizing.md). Anything else gets MAX_ROWS.
# Past about 250 rows the MCP answers in its large-response layout (a written summary above the table, thousands
# separators, a VALUE header); save reads it, and its completeness check refuses a table that came back short.
TESTED_ROWS = {
    (626, "us"): 330, (627, "us"): 330,   # card spend, transactions: 2 brands x 165 weeks; 288 split monthly (Dec 16 2026)
    (385, "us"): 170, (386, "us"): 170,   # convenience-store POS spend, transactions: 165 weeks (Dec 16 2026)
    (225014, "us"): 170,                  # Amazon revenue: 151 weeks (Dec 16 2026)
    (776, "us"): 165,                     # app users: two rows a period (Android, iOS), 157 weeks = 314 rows (Dec 16 2026)
}


def rows_cap(cfg, ins, resolution=None):
    """Rows one call may return: the list's own "rows_per_call" ({insight: rows}) where it sets one, else the
    dataset's tested size at this location resolution (TESTED_ROWS), else MAX_ROWS. The MCP's limit is on the
    response's size, which row width sets, so a size holds only for the dataset and resolution it was tested on: a
    metro-area row carries a metro-name column a US row does not (the Location example sets 626 and 627 to 170)."""
    own = cfg.get("rows_per_call", {})
    if str(ins) in own:
        return int(own[str(ins)])
    return TESTED_ROWS.get((int(ins), resolution), MAX_ROWS)
PULL_BURST, PULLS_PER_HOUR = 12, 120     # framework_to_insight's limit, per organization (carbonarc-mcp)


def pull_time(n):
    """How long n pulls take at the rate limit: the first PULL_BURST at once, then PULLS_PER_HOUR an hour."""
    m = math.ceil(max(0, n - PULL_BURST) * 60 / PULLS_PER_HOUR)
    if m == 0:
        return "all at once, within the limit's burst of 12"
    return f"about {m} minutes at the limit" if m < 90 else f"about {m / 60:.1f} hours at the limit"


def pull_sets(cfg):
    """(grain, insight, entity ids) the list needs: every sales insight for every name and control member at
    week, month and day; every monthly context insight for the names only."""
    names = [n["id"] for n in cfg["names"]]
    brands = {b["id"] for n in cfg["names"] for b in n.get("brands", [])}     # the brand picker: same grains as names
    ctl = sorted({m for c in cfg["controls"].values() if "peers" not in c   # peers are names, pulled as names
                  for m in (c.get("basket") or [c.get("category") or c.get("total")])})
    grains = {int(k): v for k, v in cfg.get("grains", {}).items()}     # where an insight lacks a grain
    default = tuple(setting(cfg, "pull_grains"))                       # the list's grains unless an insight says
    want = defaultdict(set)                                            # (grain, insight) -> entities
    for m in cfg["metrics"]:
        src = m["source"]
        own = src["ratio"] if "ratio" in src else [src["insight"]]
        if src.get("grain") == "month":
            for i in own:
                want[("month", i)] |= set(names)
            continue
        for g in ("week", "month", "day"):
            for i in own:
                want[(g, i)] |= set(names) | brands | (set() if ("control_insight" in src or "control_ratio" in src) else set(ctl))
            for ci in ([src["control_insight"]] if "control_insight" in src else []) + list(src.get("control_ratio", [])):
                want[(g, ci)] |= set(ctl)
    return [(g, i, sorted(e)) for (g, i), e in sorted(want.items()) if g in grains.get(i, default)]


HISTORY_SLACK_WEEKS, HISTORY_SLACK_MONTHS = 13, 3   # an earlier pull that asked back to within this of the window's
                                                     # start counts as the history request


def history_asked(root):
    """{(grain, insight, entity): earliest start date any earlier run's pull list asked for}, from pulls/*.json.
    A series whose saved rows start late was either never asked for its history (a probe saved it first) or asked
    and starts late (a brand that launched recently); the pull lists tell the two apart."""
    asked = {}
    for p in sorted((Path(root) / "pulls").glob("*.json")):
        try:
            calls = json.loads(p.read_text())
        except (ValueError, OSError):
            continue
        for c in calls if isinstance(calls, list) else []:
            try:
                a = d(c["start"])
            except (KeyError, TypeError, ValueError):
                continue
            for e in c.get("entities") or ([c["entity"]] if "entity" in c else []):   # one entity a call before Dec 7 2026
                k = (c.get("grain"), int(c.get("insight")), int(e))
                if k not in asked or a < asked[k]:
                    asked[k] = a
    return asked


def plan(cfg, base, as_of, root=None):
    """This run's calls, windows aligned to the grain and sized to ~100 rows. Entities that need the same window
    of the same insight, at the same grain, representation and place, share a call up to the row cap: a weekly
    re-pull is 8 weeks a name, so one call carries six names instead of one. A span too long for one call (a new
    name's history) is cut into windows, one entity each. Packing never mixes representations, places or windows.
    A series with rows saved but none as far back as the history window, and no earlier pull list (pulls/ under
    root, default base) that asked that far back, also gets its missing history: a probe saved it first."""
    files = cfg["files"]
    loaded = {g: load_series(grain_files(files.get(g, []), base), base) for g in ("week", "month", "day")}
    reps = {int(k): v for k, v in cfg.get("representations", {}).items()}
    cat_ids = {c["category"] for c in cfg["controls"].values() if "category" in c}
    cat_real = {carc_id(cfg, c) for c in cat_ids}       # a name that is a control category's entity is a category too
    agg = {int(k): v for k, v in cfg.get("aggregate", {}).items()}
    split = {int(k): v for k, v in cfg.get("rows_per_period", {}).items()}   # e.g. 2 for Online + Physical
    absent = {tuple(int(x) for x in s.split(":")) for s in cfg.get("absent", [])}   # "insight:entity", Gate 3
    asked = history_asked(root if root is not None else base)
    check_ids(cfg)
    check_places(cfg)
    calls = []
    WEEK_END.clear()
    WEEK_END.update({int(k): v for k, v in cfg.get("week_end", {}).items()})
    ym = lambda x, k: (x.year + (x.month - 1 + k) // 12, (x.month - 1 + k) % 12 + 1)
    for grain, ins, ents in pull_sets(cfg):
        f = cfg["fill"].get(str(ins))
        assert f is not None, f"no fill entry for insight {ins}; give each dataset its data_library lag"
        fill = d(f) if isinstance(f, str) else as_of - timedelta(days=f["lag_days"])
        per = split.get(ins, 2 if split_call(cfg, ins, grain) else 1)
        spans = defaultdict(list)                                       # (rep, periods) -> entities
        for e in ents:
            if (ins, e) in absent:
                continue
            rep = reps.get(e, "category" if e in cat_ids or carc_id(cfg, e) in cat_real else "service")
            where = place_of(cfg, e)[0]
            have = sorted(loaded[grain].get(ins, {}).get(e, {}))
            if grain == "week":
                end = friday_on_or_before(fill, week_end(ins))
                have = [x for x in have if x <= end]
                start = end - (SETUP_WEEKS - 1) * WK
                first = (have[-1] - (REPULL_WEEKS - 1) * WK) if have else start
                periods = [first + k * WK for k in range((end - first).days // 7 + 1)] if first <= end else []
                todo = [tuple(periods)] if periods else []
                req = asked.get(("week", ins, e))
                if have and have[0] > start and not (req and req <= start + HISTORY_SLACK_WEEKS * WK):
                    stop = min(have[0], first) - WK                     # history a probe never pulled: backfill
                    back = [start + k * WK for k in range((stop - start).days // 7 + 1)] if stop >= start else []
                    if back:
                        todo.insert(0, tuple(back))
            elif grain == "month":
                end = fill if fill == month_end(fill.year, fill.month) else fill.replace(day=1) - timedelta(days=1)
                have = [x for x in have if x <= end]          # a partial month pulled earlier never counts
                start = ym(end, -(SETUP_MONTHS - 1))
                s = ym(have[-1], -(REPULL_MONTHS - 1)) if have else start
                months = []
                while month_end(*s) <= end:
                    months.append(s)
                    s = ym(date(*s, 1), 1)
                todo = [tuple(months)] if months else []
                req = asked.get(("month", ins, e))
                first_have = (have[0].year, have[0].month) if have else None
                if have and first_have > start and not (req and (req.year, req.month) <= ym(date(*start, 1), HISTORY_SLACK_MONTHS)):
                    stop = min(first_have, months[0] if months else first_have)   # history a probe never pulled
                    back, s = [], start
                    while s < stop:
                        back.append(s)
                        s = ym(date(*s, 1), 1)
                    if back:
                        todo.insert(0, tuple(back))
            else:
                if fill == month_end(fill.year, fill.month):
                    continue                                            # no month to date on a month end
                a = fill.replace(day=1)
                todo = [tuple(a + timedelta(days=k) for k in range((fill - a).days + 1))]
                ya, yb = a - timedelta(days=364), fill - timedelta(days=364)
                # a year-ago window already pulled in full is settled data: no need to pull it again
                if not all(ya + timedelta(days=k) in set(have) for k in range((yb - ya).days + 1)):
                    todo.append(tuple(ya + timedelta(days=k) for k in range((yb - ya).days + 1)))
            for ps in todo:
                spans[(rep, where, ps)].append(e)
        for (rep, where, ps), group in spans.items():
            spec = place_of(cfg, group[0])[1]
            cap = max(1, rows_cap(cfg, ins, spec["location_resolution"]) // per)   # periods one entity fills a call with
            if len(ps) > cap:                                           # too long for one call: one entity, cut up
                batches = [([e], ps[k:k + cap]) for e in group for k in range(0, len(ps), cap)]
            else:                                                       # fits: as many entities as the cap holds
                n, seen = cap // len(ps), []
                batches = [([e], ps) for e in group if alone(cfg, e)]   # entities a shared call drops: their own
                for e in (x for x in group if not alone(cfg, x)):       # never two list ids for one real id in a call
                    if len(seen) == n or carc_id(cfg, e) in {carc_id(cfg, x) for x in seen}:
                        batches.append((seen, ps))
                        seen = []
                    seen.append(e)
                if seen:
                    batches.append((seen, ps))
            for es, w in batches:
                if grain == "week":
                    a, b = w[0] - timedelta(days=6), w[-1]              # a whole week each side
                elif grain == "month":
                    a, b = date(*w[0], 1), month_end(*w[-1])
                else:
                    a, b = w[0], w[-1]
                calls.append({"file": f"{files[grain]}/{as_of}_{ins}_{grain}.csv", "grain": grain, "insight": ins,
                              "week_end": week_end(ins), "place": where,
                              "entities": es, "carc_ids": [carc_id(cfg, e) for e in es],
                              "start": a.isoformat(), "end": b.isoformat(), "rows": len(es) * len(w) * per,
                              "args": {"entities": [{"carc_id": carc_id(cfg, e), "representation": rep} for e in es],
                                       "insight": {"insight_id": ins},
                                       "filters": {"location_resolution": spec["location_resolution"],
                                                   "date_resolution": grain,
                                                   "filters": {**spec.get("filters", {}), "start_date": a.isoformat(),
                                                               "end_date": b.isoformat()}},
                                       "aggregate": agg.get(ins, "sum"),
                                       "question": pull_question(split_call(cfg, ins, grain))}})
    return calls


# A config's own "pull_question" is ignored (Dec 16 2026): three pilot lists carried one from before Dec 14 that
# named the transaction method and not the entity ID, so every row came back split, at twice the planned size,
# in the large layout without entity IDs, and save refused it. The question is part of the plan's contract.


def split_call(cfg, ins, grain):
    """Whether a call asks for the online / in-person split. The card panel returns it only when the question asks
    for the transaction method; a combined total is one row per period and equals the split's sum (tested Dec
    2026), so only the grain the online-share check reads keeps it: month by default (config "split_grains"),
    for the insights in "split_insights" (default 626 and 627). Weekly and daily history then fills half the
    calls."""
    return ins in cfg.get("split_insights", [626, 627]) and grain in setting(cfg, "split_grains")


def pull_question(split):
    if split:
        return ("Watchlist pull: return every row with its date, entity ID, entity name, transaction method and "
                "value. Do not summarize.")
    return ("Watchlist pull: one row per period and entity, online and in-person combined into a single total; do "
            "not split by transaction method. Return every row with its date, entity ID, entity name and value. "
            "Do not summarize.")


def num(cell):
    """A table cell as a number. The MCP's large-response layout prints thousands separators ("34,561",
    "2,568,116.94"); its raw layout prints plain or exponent form ("1.21519e+07")."""
    return float(str(cell).replace(",", "").strip())


def parse_table(text):
    """Rows of the markdown table in a framework_to_insight response, as dicts keyed by lower-case header.
    Raises if there is no table with a DATE column (a prose summary): split the call and re-pull."""
    if text.lstrip().startswith("{"):
        try:
            text = json.loads(text).get("data", text)
        except json.JSONDecodeError:
            pass
    lines = [l.strip() for l in text.splitlines() if l.strip().startswith("|")]
    if len(lines) < 2:
        raise ValueError("no table in the response: split the call (its entities first, then its window) and re-pull")
    head = [h.strip().lower() for h in lines[0].strip("|").split("|")]
    if "date" not in head:
        raise ValueError("table has no DATE column: split the call (its entities first, then its window) and re-pull")
    rows = []
    for l in lines[2:]:
        cells = [c.strip() for c in l.strip("|").split("|")]
        if len(cells) == len(head):
            rows.append(dict(zip(head, cells)))
    return head, rows


def save(plan_path, index, response_path):
    """Append one call's rows to its CSV. Checks every date is inside the call's window, and Fridays for weeks.
    A call for several entities files each row under its entity by the row's ENTITY ID, so the table must carry
    that column (a summary drops it: refused). Every entity that came back must have every period of the window
    from its first row to the window's end: a response cut short by the MCP's size limit keeps its dates and
    drops rows, so a gap is refused and nothing is written (an entity's history may start late, so periods before
    its first row are not required). Returns (rows saved, file, entities that came back with no rows): an entity
    missing from a shared call is reported, never read as zero."""
    calls = json.loads(Path(plan_path).read_text())
    c = calls[index]
    ents = c.get("entities") or [c["entity"]]                    # older plans: one "entity" a call
    cids = c.get("carc_ids") or [c.get("carc_id", ents[0])]
    local = dict(zip(cids, ents))
    head, rows = parse_table(Path(response_path).read_text())
    if len(ents) > 1 and "entity id" not in head:
        raise ValueError("no ENTITY ID column in a call for several entities (a summary?): split the entities "
                         "into two calls and re-pull")
    value_col = head[-1]
    a, b = d(c["start"]), d(c["end"])
    out = Path(plan_path).parent.parent / c["file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    new = not out.exists()
    n, got = 0, set()
    checked, keys = [], set()
    flt = {k: v for k, v in c["args"]["filters"].get("filters", {}).items() if k not in ("start_date", "end_date")} \
        if "args" in c else {}
    for r in rows:
        for k, allowed in flt.items():                             # a place filter the response did not apply
            col = r.get(k.replace("_", " "), r.get(k))
            if col is not None and col not in (allowed if isinstance(allowed, list) else [allowed]):
                raise ValueError(f"row for {k} {col!r}, call was filtered to {allowed}: re-pull")
        x = d(r["date"])
        assert a <= x <= b, f"row dated {x} outside the window {a}..{b}"
        if c["grain"] == "week":
            wd = c.get("week_end", 4)
            assert x.weekday() == wd, f"week dated {x} ({x:%A}) does not end on weekday {wd}"
        cid = int(num(r["entity id"])) if r.get("entity id") else cids[0]
        if cid not in local:
            raise ValueError(f"row for entity {cid}, call was for {cids}")
        key = (x, cid, r.get("transaction method", ""))
        if key in keys:                                            # a second row would silently replace the first
            raise ValueError(f"two rows for entity {cid} on {x} ({key[2] or 'no method'}): the response carries a "
                             f"dimension the call did not ask for (several places?); re-pull")
        keys.add(key)
        got.add(local[cid])
        checked.append((x, local[cid], r))
    # ---- completeness: every period from each entity's first row to the window's end came back
    if c["grain"] == "week":
        first = a + timedelta(days=(c.get("week_end", 4) - a.weekday()) % 7)
        expected = [first + k * WK for k in range((b - first).days // 7 + 1)] if first <= b else []
    elif c["grain"] == "month":
        expected, m = [], (a.year, a.month)
        while month_end(*m) <= b:
            expected.append(month_end(*m))
            m = (m[0] + m[1] // 12, m[1] % 12 + 1)
    else:
        expected = [a + timedelta(days=k) for k in range((b - a).days + 1)]
    for e in got:
        have = {x for x, ee, _ in checked if ee == e}
        gaps = [x for x in expected if x >= min(have) and x not in have]
        if gaps:
            raise ValueError(f"entity {e}: {len(gaps)} of the {len(expected)} periods in {a}..{b} are missing "
                             f"(first {gaps[0]}): the response was cut short; nothing saved. Re-pull it smaller "
                             f"(lower rows_per_call for insight {c['insight']})")
    with open(out, "a", newline="") as fh:                          # nothing is written unless every row checks
        w = csv.writer(fh)
        if new:
            w.writerow(["date", "entity_id", "entity_name", "insight_id", "transaction_method", "value"])
        for x, e, r in checked:
            v = r[value_col]
            if v in ("", "nan", "None", "NaN"):
                continue
            w.writerow([x.isoformat(), e, r.get("entity name", ""), c["insight"],
                        r.get("transaction method", ""), repr(num(v))])
            n += 1
    return n, out, [e for e in ents if e not in got]


def fill_template(template, data):
    blob = json.dumps(data, indent=1, ensure_ascii=False).replace("</", "<\\/")
    start = template.index(DATA_OPEN)
    body = template.index(">", start) + 1
    end = template.index("</script>", body)
    page = template[:body] + "\n" + blob + "\n" + template[end:]
    title = (data.get("meta") or {}).get("title")
    if title and "<title>" in page:
        # the tab and the artifact take the list's name, e.g. "Restaurants watchlist"
        s, e = page.index("<title>") + 7, page.index("</title>")
        page = page[:s] + (title if "watchlist" in title.lower() else f"{title} watchlist").replace("<", "&lt;") + page[e:]
    return page


DATA_OPEN = '<script type="application/json" id="watchlist-data">'


def page_shell(page):
    """The page with its data block and <title> emptied: what fill_template copies from the template unchanged.
    A built page's shell equals its template's, byte for byte (verify_build.py's template_intact)."""
    start = page.index(DATA_OPEN)
    body = page.index(">", start) + 1
    page = page[:body] + page[page.index("</script>", body):]
    if "<title>" in page and "</title>" in page:
        page = page[:page.index("<title>") + 7] + page[page.index("</title>"):]
    return page


FONTS_LINK = '<link rel="stylesheet" href="../assets/fonts.css">'
WATCHLIST_FACES = ("Hanken Grotesk", "DM Mono")     # the reports' open-license faces; Doto (dot-matrix) never here


def embed_fonts(page):
    """Swap the template's link to the reports' fonts.css for those faces as base64, so the page renders the same
    offline and in any viewer. Read from the files shipped beside the template; no model writes the base64."""
    import base64, re
    if FONTS_LINK not in page:
        return page                      # an older or a list's own template: left as it is
    assets = default_template().parents[1] / "assets"
    faces = []
    for rule in re.findall(r"@font-face\s*\{[^}]*\}", (assets / "fonts.css").read_text(encoding="utf-8")):
        if not any(f'"{f}"' in rule for f in WATCHLIST_FACES):
            continue
        src = re.search(r'url\("([^"]+)"\)', rule).group(1)
        b64 = base64.b64encode((assets / src).read_bytes()).decode("ascii")
        faces.append(rule.replace(f'url("{src}")', f'url(data:font/woff2;base64,{b64})'))
    return page.replace(FONTS_LINK, "<style>/* Hanken Grotesk, DM Mono: SIL OFL 1.1 */\n" + "\n".join(faces) + "\n</style>")


def default_template():
    """The template shipped beside this skill in a plugin, or in shared/ when run from the library source."""
    here = Path(__file__).resolve()
    rel = Path("carbon-arc-report-v2") / "watchlist" / "watchlist-template.html"
    for p in (here.parents[2] / rel, *(q / "shared" / rel for q in here.parents)):
        if p.exists():
            return p
    raise FileNotFoundError("watchlist template not found; set 'template' in the config")


def earlier_snapshot(cfg, root):
    """(run date, snapshot) of the newest snapshot from an earlier run date than this one, or (None, None)."""
    if cfg.get("snapshots"):
        stamp = str(cfg.get("as_of", "undated"))
        earlier = sorted(p for p in (root / cfg["snapshots"]).glob("*.json") if p.stem < stamp)
        if earlier:
            return earlier[-1].stem, json.loads(earlier[-1].read_text())
    elif cfg.get("snapshot") and (root / cfg["snapshot"]).exists():
        return None, json.loads((root / cfg["snapshot"]).read_text())
    return None, None


def snapshot_log(cfg, root, snap):
    """Write snapshots/<as_of>.json and compare with the newest snapshot from an earlier run date, so a
    rebuild in the same week never compares the data with itself."""
    if cfg.get("snapshots"):
        folder = root / cfg["snapshots"]
        folder.mkdir(parents=True, exist_ok=True)
        stamp = str(cfg.get("as_of", "undated"))
        earlier = sorted(p for p in folder.glob("*.json") if p.stem < stamp)
        (folder / f"{stamp}.json").write_text(json.dumps(snap))
        if not earlier:
            return ["no earlier snapshot: first run of this list"]
        return revisions(json.loads(earlier[-1].read_text()), snap) or [f"no revisions since {earlier[-1].stem}"]
    if cfg.get("snapshot"):                                       # older single-file form
        sp = root / cfg["snapshot"]
        old = json.loads(sp.read_text()) if sp.exists() else None
        sp.write_text(json.dumps(snap))
        return (revisions(old, snap) or ["no revisions since the last run's snapshot"]) if old else []
    return []


def main():
    args = sys.argv[1:]
    cmd = args.pop(0) if args and args[0] in ("plan", "save", "build", "calibrate") else "build"
    if cmd == "save":
        n, out, missing = save(args[0], int(args[1]), args[2])
        print(f"saved {n} rows to {out}")
        for e in missing:
            print(f"NO ROWS for entity {e} in call {args[1]}: re-pull it alone; if that is empty too, it has no "
                  f"data on this insight (Gate 3: add it to absent)")
        return
    cfg_path = Path(args[0])
    cfg = json.loads(cfg_path.read_text())
    cfg["_path"] = str(cfg_path.resolve())       # the deep dive's prompt names the watchlist it came from
    root = cfg_path.parent
    base = root / cfg.get("data_dir", ".")
    if "--as-of" in args:
        cfg["as_of"] = args[args.index("--as-of") + 1]
    if cmd == "calibrate":
        # deliberate, never part of a weekly run: setup, a changed list, or the quarterly reminder (approve at Gate 4)
        block, log = calibrate(cfg, base)
        raw = json.loads(cfg_path.read_text())
        raw["calibration"] = block
        cfg_path.write_text(json.dumps(raw, indent=1, ensure_ascii=False) + "\n")
        print("\n".join(log))
        print(f"wrote calibration to {cfg_path}")
        return
    if cmd == "plan":
        as_of = d(cfg.get("as_of") or date.today())
        calls = plan(cfg, base, as_of, root)
        (root / "pulls").mkdir(exist_ok=True)
        dest = root / "pulls" / f"{as_of}.json"
        dest.write_text(json.dumps(calls, indent=1))
        by = defaultdict(list)
        for c in calls:
            by[(c["grain"], c["insight"])].append(c)
        for (g, i), cs in sorted(by.items()):
            print(f"{g:5} insight {i}: {len(cs)} calls, {len({e for c in cs for e in c['entities']})} entities, "
                  f"up to {max(c['rows'] for c in cs)} rows a call, "
                  f"{min(c['start'] for c in cs)} to {max(c['end'] for c in cs)}")
        for s in cfg.get("absent", []):
            print(f"not pulled (no rows at setup, Gate 3): insight:entity {s}")
        if cfg.get("pull_question"):
            print("PULL QUESTION IGNORED: watchlist.json sets pull_question; every call uses the engine's own question "
                  "(entity ID kept, one combined row where the plan expects it). Delete the field.")
        print(f"{len(calls)} calls, {pull_time(len(calls))} -> {dest}")
        return
    out = Path(args[1]) if len(args) > 1 and not args[1].startswith("--") else root / cfg.get("page", "watchlist.html")
    prior_date, prior = earlier_snapshot(cfg, root)
    data, log, snap = build(cfg, base, prior, prior_date)
    log += snapshot_log(cfg, root, snap)
    tpl = (root / cfg["template"]).read_text() if cfg.get("template") else default_template().read_text()
    out.write_text(embed_fonts(fill_template(tpl, data)))
    if "--json" in args:
        Path(args[args.index("--json") + 1]).write_text(json.dumps(data, indent=1))
    print("\n".join(log))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
