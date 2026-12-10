"""Tests for build_watchlist.py. Run: python3 -m unittest test_build_watchlist (standard library only).

Synthetic data starts as one daily series per entity and is rolled up the way Carbon Arc serves it:
Saturday-Friday weeks dated by the Friday, calendar months dated by the month end, and days."""
import calendar, csv, json, random, tempfile, unittest
from datetime import date, timedelta
from pathlib import Path

import build_watchlist as B

FILL = date(2026, 11, 13)          # a Friday, mid-month: weekly cut = Nov 13, month to date = Nov 1-13
START = date(2022, 1, 1)           # a Saturday


def days(a, b):
    return [a + timedelta(days=i) for i in range((b - a).days + 1)]


def roll(daily, entity, insight, path_w, path_m, path_d, split=False):
    """Append weekly, monthly and daily rows for one entity's daily series."""
    w, m = {}, {}
    for x, v in daily.items():
        fri = x + timedelta(days=(4 - x.weekday()) % 7)
        w[fri] = w.get(fri, 0) + v
        me = date(x.year, x.month, calendar.monthrange(x.year, x.month)[1])
        m[me] = m.get(me, 0) + v
    last = max(daily)
    w = {k: v for k, v in w.items() if k <= last}
    for path, ser in ((path_w, w), (path_m, m), (path_d, daily)):
        with open(path, "a", newline="") as f:
            cw = csv.writer(f)
            for k, v in sorted(ser.items()):
                if split:
                    cw.writerow([k.isoformat(), entity, "x", insight, "Online", v * .1])
                    cw.writerow([k.isoformat(), entity, "x", insight, "Physical", v * .9])
                else:
                    cw.writerow([k.isoformat(), entity, "x", insight, "", v])


def header(path):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerow(["date", "entity_id", "entity_name", "insight_id", "transaction_method", "value"])


def cfg(**over):
    c = {
        "template": "tpl.html", "fill": {"626": FILL.isoformat(), "627": FILL.isoformat()},
        "files": {"week": ["w.csv"], "month": ["m.csv"], "day": ["d.csv"]},
        "meta": {"title": "Test", "defaultThreshold": 2.0, "rangeLabel": "vs normal"},
        "groups": [{"label": "Card", "span": 2}],
        "metrics": [
            {"key": "spend", "header": "YoY", "label": "Card spend", "flag": True, "z": "basket", "source": {"insight": 626}},
            {"key": "txns", "header": "Txns", "label": "Transactions", "flag": True, "z": "own", "source": {"insight": 627}}],
        "trend": {"metric": "spend", "header": "13-wk gap", "name": "gap"},
        "tail": {"header": "Control YoY", "format": "pct", "metric": "spend", "what": "control_value"},
        "controls": {"Cat": {"category": 9}},
        "names": [{"id": 1, "name": "Subject", "control": "Cat"}],
    }
    c.update(over)
    return c


class BuildTests(unittest.TestCase):
    def test_pull_time(self):
        # 12 at once, then 2 a minute: 122 calls is 55 minutes; a weekly refresh fits in the burst or close to it
        self.assertIn("all at once", B.pull_time(12))
        self.assertEqual(B.pull_time(122), "about 55 minutes at the limit")
        self.assertEqual(B.pull_time(132), "about 60 minutes at the limit")
        self.assertEqual(B.pull_time(342), "about 2.8 hours at the limit")

    def make(self, subject_fn, cat_fn=None, extra=()):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "tpl.html").write_text('<html><script type="application/json" id="watchlist-data">{}</script><script>x</script></html>')
        P = [self.dir / p for p in ("w.csv", "m.csv", "d.csv")]
        for p in P:
            header(p)
        rnd = random.Random(5)
        noise = {x: 1 + rnd.gauss(0, .02) for x in days(START, FILL)}
        base = lambda x: 1000 * 1.03 ** ((x - START).days / 365) * noise[x] * (1.3 if x.weekday() >= 4 else 1)
        span = days(START, FILL)
        roll({x: 50 * base(x) * (cat_fn(x) if cat_fn else 1) for x in span}, 9, 626, *P, split=True)
        roll({x: base(x) * subject_fn(x) for x in span}, 1, 626, *P, split=True)
        roll({x: base(x) / 20 for x in span}, 1, 627, *P)
        for e, fn in extra:
            roll({x: base(x) * fn(x) for x in span}, e, 626, *P)

    def test_jump_flags_against_category(self):
        self.make(lambda x: 1.2 if x > FILL - timedelta(days=28) else 1)
        data, _, _ = B.build(cfg(), self.dir)
        r = data["rows"][0]
        self.assertGreater(r["metrics"]["spend"]["z"], 3)
        self.assertLess(abs(r["metrics"]["txns"]["z"]), 2.5)
        self.assertAlmostEqual(r["metrics"]["spend"]["value"], 23.6, delta=3)
        h = r["history"]["weekly"]["spend"]
        self.assertEqual(h["zLabel"], "vs normal gap to category")
        self.assertEqual(h["kind"], "years")
        self.assertEqual(len(h["labels"]), 13)
        # the weekly overlay's last points are the row's value: Current over 1Y ago
        cur, ago = h["lines"][0]["values"][-1], h["lines"][1]["values"][-1]
        self.assertAlmostEqual(100 * (cur / ago - 1), r["metrics"]["spend"]["value"], delta=0.06)

    def test_why_view_matches_the_row(self):
        # template v1.8: the "Why it's flagged" view is drawn from the same series and normal range as the row's z
        self.make(lambda x: 1.2 if x > FILL - timedelta(days=28) else 1)
        data, _, _ = B.build(cfg(), self.dir)
        r = data["rows"][0]
        for key in ("spend", "txns"):
            w = r["history"]["weekly"][key]["why"]
            self.assertEqual(len(w["labels"]), B.WHY_WEEKS)
            self.assertEqual(w["labels"][-1], "Nov 13")
            self.assertAlmostEqual(w["z"][-1], r["metrics"][key]["z"], delta=0.051)
            if w["sd"] > 0.01:      # the synthetic subject tracks its category exactly, so its gap has ~no spread
                # values are printed to one decimal, so recomputing z from them is only close
                self.assertAlmostEqual((w["values"][-1] - w["mean"]) / w["sd"], w["z"][-1], delta=0.1)
        sp, tx = r["history"]["weekly"]["spend"]["why"], r["history"]["weekly"]["txns"]["why"]
        self.assertEqual((sp["unit"], sp["controlName"]), ("pts", "Cat"))   # gap to the category
        self.assertAlmostEqual(sp["values"][-1], sp["name"][-1] - sp["control"][-1], delta=0.11)
        self.assertEqual((tx["unit"], tx["control"]), ("%", None))         # own history: no control line
        self.assertEqual(tx["values"], tx["name"])

    def test_why_view_monthly(self):
        # the Monthly toggle's view: calendar months, its own z against the 12 months before the latest
        self.make(lambda x: 1.2 if x >= date(2026, 10, 1) else 1)
        data, _, _ = B.build(cfg(), self.dir)
        w = data["rows"][0]["history"]["monthly"]["spend"]["why"]
        self.assertEqual(w["grain"], "month")
        self.assertEqual(len(w["labels"]), B.WHY_MONTHS)
        self.assertEqual((w["labels"][-1], w["baseFrom"], w["baseTo"]), ("Oct '26", "Oct '25", "Sep '26"))
        self.assertGreater(w["values"][-1], 15)                      # October stepped up 20% against the category
        self.assertAlmostEqual(w["values"][-1], w["name"][-1] - w["control"][-1], delta=0.11)
        tx = data["rows"][0]["history"]["monthly"]["txns"]["why"]
        self.assertEqual((tx["unit"], tx["control"]), ("%", None))

    def test_monthly_view_is_a_year_overlay(self):
        self.make(lambda x: 1)
        data, _, _ = B.build(cfg(), self.dir)
        h = data["rows"][0]["history"]["monthly"]["txns"]
        self.assertEqual(h["kind"], "years")
        self.assertEqual(h["labels"][0], "Dec")
        self.assertEqual(h["labels"][-1], "Oct")
        self.assertEqual([l["label"] for l in h["lines"]], ["Current", "1Y ago", "2Y ago"])
        self.assertTrue(all(len(l["values"]) == 11 for l in h["lines"]))
        self.assertEqual(h["mtd"]["label"], "Nov 1–13 '26")
        self.assertNotIn("gap", h)                               # txns read on own history here
        self.assertIn("gap2", data["rows"][0]["history"]["monthly"]["spend"])

    def test_overlay_shows_a_weak_year(self):
        # 15% dip in Sep-Oct 2025 only: Oct 2026 YoY looks strong, Y/2Y is the normal ~6% two-year growth,
        # and an event dated in Aug 2025 sits on last year's line
        self.make(lambda x: 0.85 if date(2025, 9, 1) <= x <= date(2025, 10, 31) else 1)
        c = cfg(events=[{"entity": 1, "date": "2025-08-19", "label": "event"}])
        h = B.build(c, self.dir)[0]["rows"][0]["history"]["monthly"]["spend"]
        self.assertGreater(h["yoy"][-1], 15)
        self.assertLess(abs(h["y2y"][-1] - 6), 3)
        self.assertGreater(h["gap"][-1], 12)
        self.assertLess(abs(h["gap2"][-1]), 3)
        self.assertEqual(h["markers"], [{"i": 8, "line": 1, "label": "Aug 19, 2025: event"}])

    def test_five_friday_month_is_not_inflated(self):
        # flat 3% growth: a calendar-month YoY must sit near 3%, whatever the Friday count
        self.make(lambda x: 1)
        mv = B.monthly_view(B.load_series(["m.csv"], self.dir), {}, {"insight": 627}, 1, None, FILL)
        aug = [v for (k, lab, v, part) in mv if lab == "Aug '24"][0]     # 5 Fridays vs 4 in Aug 2023
        self.assertLess(abs(aug - 3), 3)

    def test_mtd_respects_fill_date(self):
        # the newest days are under-filled; a fill date before them keeps them out of the month to date
        self.make(lambda x: 0.5 if x > date(2026, 11, 6) else 1)
        data, _, _ = B.build(cfg(fill={"626": "2026-11-06", "627": "2026-11-06"}), self.dir)
        h = data["rows"][0]["history"]["monthly"]["spend"]["mtd"]
        self.assertEqual(h["label"], "Nov 1–6 '26")
        self.assertGreater(h["yoy"], -10)

    def test_weekly_cut_is_friday_on_or_before_fill(self):
        self.make(lambda x: 1)
        data, _, _ = B.build(cfg(fill={"626": "2026-11-11", "627": "2026-11-11"}), self.dir)
        self.assertEqual(data["rows"][0]["history"]["weekly"]["spend"]["labels"][-1], "Nov 6")

    def test_every_dataset_needs_a_fill_date(self):
        self.make(lambda x: 1)
        with self.assertRaises(AssertionError):
            B.build(cfg(fill={"626": FILL.isoformat()}), self.dir)

    def test_basket_needs_six_brands(self):
        self.make(lambda x: 1)
        with self.assertRaises(AssertionError):
            B.build(cfg(controls={"b": {"basket": [2, 3, 4, 5, 6]}}), self.dir)

    def test_basket_control_and_drop_one(self):
        self.make(lambda x: 1.2 if x > FILL - timedelta(days=28) else 1,
                  extra=[(e, lambda x: 1) for e in range(2, 8)])
        c = cfg(controls={"b": {"basket": [2, 3, 4, 5, 6, 7]}})
        c["names"] = [{"id": 1, "name": "Subject", "control": "b"}]
        data, log, _ = B.build(c, self.dir)
        self.assertGreater(data["rows"][0]["metrics"]["spend"]["z"], 3)
        self.assertTrue(any("drop-one" in l for l in log))

    def test_non_friday_weeks_rejected(self):
        self.make(lambda x: 1)
        with open(self.dir / "w.csv", "a", newline="") as f:
            csv.writer(f).writerow(["2026-11-14", 1, "x", 627, "", 1.0])
        with self.assertRaises(AssertionError):
            B.build(cfg(), self.dir)

    def test_two_year_check_writes_note_for_base_effect(self):
        yago = (FILL - timedelta(days=364 + 27), FILL - timedelta(days=364))
        self.make(lambda x: 0.85 if yago[0] <= x <= yago[1] else 1)
        data, _, _ = B.build(cfg(), self.dir)
        r = data["rows"][0]
        self.assertGreaterEqual(r["metrics"]["spend"]["z"], 2)
        self.assertIn("lapping a weak year", r.get("note", ""))

    def test_two_year_note_on_an_edging_row(self):
        # template v1.11: an edging row (past the edging line, inside the flag line) gets the lapped-year note too
        yago = (FILL - timedelta(days=364 + 27), FILL - timedelta(days=364))
        self.make(lambda x: 0.85 if yago[0] <= x <= yago[1] else 1)
        z = B.build(cfg(), self.dir)[0]["rows"][0]["metrics"]["spend"]["z"]
        c = cfg()
        c["meta"]["defaultThreshold"] = round(z + 0.3, 1)      # flag line above z, edging line (flag - 0.5) below it
        r = B.build(c, self.dir)[0]["rows"][0]
        self.assertLess(abs(r["metrics"]["spend"]["z"]), c["meta"]["defaultThreshold"])
        self.assertIn("lapping a weak year", r.get("note", ""))

    def test_break_detected_on_category(self):
        self.make(lambda x: 1, cat_fn=lambda x: 0.8 if date(2024, 8, 1) <= x < date(2025, 8, 1) else 1)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertTrue(any(l.startswith("CATEGORY BREAK? Cat") and "2024-08" in l for l in log), log)

    def test_break_detected_at_eleven_points(self):
        # the real national Restaurants shape: an 11-point step for 12 months, then back
        self.make(lambda x: 1, cat_fn=lambda x: 0.89 if date(2024, 8, 1) <= x < date(2025, 8, 1) else 1)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertTrue(any(l.startswith("CATEGORY BREAK? Cat") and "2024-08" in l for l in log), log)

    def test_no_break_on_smooth_category(self):
        self.make(lambda x: 1)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertFalse(any("CATEGORY BREAK" in l for l in log))

    def test_fill_report_lists_each_dataset(self):
        self.make(lambda x: 1)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertTrue(any(l.startswith("fill, weekly 626, Cat") for l in log))
        self.assertTrue(any(l.startswith("fill, daily 626, Cat") for l in log))

    def test_fill_from_data_library_lag(self):
        # T+3 from a run on Nov 16: data through Nov 13 counts; the same run on Nov 15 stops at Nov 12
        self.make(lambda x: 1)
        c = cfg(fill={"626": {"lag_days": 3}, "627": {"lag_days": 3}}, as_of="2026-11-16")
        data, log, _ = B.build(c, self.dir)
        self.assertIn("fill 626: 2026-11-13", log)
        self.assertEqual(data["rows"][0]["history"]["monthly"]["spend"]["mtd"]["label"], "Nov 1–13 '26")
        _, log, _ = B.build(cfg(fill={"626": {"lag_days": 3}, "627": {"lag_days": 3}}, as_of="2026-11-15"), self.dir)
        self.assertIn("fill 626: 2026-11-12", log)

    def test_shared_dip_warns_never_overrides(self):
        # every control (and the subject) drops 10% from Oct 31: the page warns, the fill date stays Nov 13
        drop = lambda x: 0.9 if x >= date(2026, 10, 31) else 1
        self.make(drop, cat_fn=drop, extra=[(e, drop) for e in range(2, 8)])
        c = cfg(controls={"Cat": {"category": 9}, "b": {"basket": [2, 3, 4, 5, 6, 7]}})
        data, log, _ = B.build(c, self.dir)
        self.assertTrue(any(l.startswith("FILL WARNING") for l in log), log)
        self.assertIn("Next week's run", data["meta"]["warning"])
        self.assertIn("Transactions is read against each name's own history", data["meta"]["warning"])
        self.assertNotIn("Next week's run", data["meta"].get("note", ""))       # v1.10: warning, not method note
        self.assertEqual(data["rows"][0]["history"]["weekly"]["spend"]["labels"][-1], "Nov 13")
        self.assertEqual(data["meta"]["cut"], "Nov 13, 2026")                    # v1.10 title date

    def test_shared_dip_warns_when_most_controls_dip(self):
        # three controls drop 10% from Oct 31 and one does not: still a warning, naming 3 of 4
        drop = lambda x: 0.9 if x >= date(2026, 10, 31) else 1
        self.make(lambda x: 1, extra=[(e, drop) for e in [*range(2, 8), *range(10, 22)]])
        c = cfg(controls={"Cat": {"category": 9}, "a": {"basket": list(range(2, 8))},
                          "b": {"basket": list(range(10, 16))}, "c": {"basket": list(range(16, 22))}})
        data, log, _ = B.build(c, self.dir)
        self.assertTrue(any(l.startswith("FILL WARNING") and "3 of 4" in l for l in log), log)
        # one of three dipping is a single category's move, not the data: no warning
        c = cfg(controls={"Cat": {"category": 9}, "a": {"basket": list(range(2, 8))},
                          "b": {"basket": list(range(10, 16))}})
        self.make(lambda x: 1, cat_fn=drop, extra=[(e, lambda x: 1) for e in [*range(2, 8), *range(10, 16)]])
        data, log, _ = B.build(c, self.dir)
        self.assertFalse(any(l.startswith("FILL WARNING") for l in log), log)

    def test_four_week_ticket_is_spend_over_transactions(self):
        # a ticket over 4 weeks divides the 4-week totals; summing the weekly tickets made it ~4x too large
        end = date(2026, 11, 13)
        wk = [end - k * B.WK for k in range(4)]
        num = dict(zip(wk, [100.0, 300.0, 200.0, 400.0]))
        den = dict(zip(wk, [1.0, 10.0, 2.0, 4.0]))
        self.assertAlmostEqual(B.wsum(B.ratio(num, den), end), 1000 / 17)
        self.assertEqual(B.wsum(num, end), 1000)                     # levels still sum
        # end to end: the Weekly view's ticket line is spend / transactions, not four tickets added up
        self.make(lambda x: 1)
        c = cfg(metrics=cfg()["metrics"] + [{"key": "ticket", "header": "Ticket", "label": "Avg ticket", "flag": True,
                                             "z": "own", "source": {"ratio": [626, 627]}}])   # the test category has no transactions
        data, log, _ = B.build(c, self.dir)
        S = B.load_series([self.dir / "w.csv"], self.dir)
        cut = date(2026, 11, 13)
        days = [cut - k * B.WK for k in range(4)]
        want = sum(S[626][1][x] for x in days) / sum(S[627][1][x] for x in days)
        got = data["rows"][0]["history"]["weekly"]["ticket"]["lines"][0]["values"][-1]
        self.assertAlmostEqual(got, want, delta=want * 1e-3)

    def test_brands_are_read_like_their_ticker(self):
        # a ticker whose brands are 60% and 30% of it: each brand gets the ticker's metrics and charts, nested under
        # its row, and a spend card that says how many points of the ticker's YoY the brand added
        jump = lambda x: 1.2 if x >= date(2026, 10, 17) else 1
        self.make(lambda x: 0.6 * jump(x) + 0.4, extra=[(2, lambda x: 0.6 * jump(x)), (3, lambda x: 0.3)])
        brands = [{"id": 2, "name": "Big brand"}, {"id": 3, "name": "Small brand"}]
        c = cfg(names=[{"id": 1, "name": "Subject", "control": "Cat", "brands": brands}])
        data, log, _ = B.build(c, self.dir)
        self.assertEqual(len(data["rows"]), 1)                                   # brands are not rows of their own
        sub = data["rows"][0]["brands"]
        self.assertEqual([x["name"] for x in sub], ["Big brand", "Small brand"])
        big = sub[0]
        self.assertGreater(big["metrics"]["spend"]["z"], 2)                      # the brand that moved
        hw = big["history"]["weekly"]["spend"]
        self.assertEqual(hw["kind"], "years")
        self.assertIn("monthly", big["history"])
        self.assertAlmostEqual(hw["total"], data["rows"][0]["metrics"]["spend"]["value"], delta=0.1)
        small = sub[1]["history"]["weekly"]["spend"]["contrib"]
        self.assertAlmostEqual(hw["contrib"] + small, hw["total"], delta=0.6)  # the rest is the 10% untagged
        self.assertTrue(any(l.startswith("Subject / Big brand spend") for l in log), log)
        # brands are pulled at every grain, like the names
        root = Path(tempfile.mkdtemp())
        fc = self.folder_cfg()
        fc["names"] = [dict(fc["names"][0], brands=brands)]
        calls = B.plan(fc, root, date(2026, 11, 23))
        self.assertEqual({x["grain"] for x in calls if set(x["entities"]) & {2, 3}}, {"week", "month", "day"})

    def test_revisions_logged(self):
        old = {"626": {"9": {"2026-11-06": 100.0, "2026-11-13": 100.0}}}
        new = {"626": {"9": {"2026-11-06": 100.2, "2026-11-13": 108.0}}}
        lines = B.revisions(old, new)
        self.assertEqual(len(lines), 1)
        self.assertIn("2026-11-13", lines[0])
        self.assertIn("+8.0%", lines[0])

    def test_meta_date_placeholders(self):
        self.make(lambda x: 1)
        c = cfg(fill={"626": "2026-11-11", "627": "2026-11-11"})
        c["meta"]["subtitle"] = "4 weeks to {cut} · data to {fill}"
        data, _, _ = B.build(c, self.dir)
        self.assertEqual(data["meta"]["subtitle"], "4 weeks to Nov 6, 2026 · data to Nov 11, 2026")

    # ---- refresh: folders, plan, save, snapshots
    def folder_cfg(self, **over):
        c = cfg(files={"week": "data/week", "month": "data/month", "day": "data/day"},
                fill={"626": {"lag_days": 3}, "627": {"lag_days": 3}}, as_of="2026-11-16", snapshots="snapshots")
        c.update(over)
        return c

    def test_folder_newest_file_wins(self):
        root = Path(tempfile.mkdtemp())
        (root / "w").mkdir()
        for name, v in (("2026-11-16_626_week.csv", 100), ("2026-11-23_626_week.csv", 130)):
            header(root / "w" / name)
            with open(root / "w" / name, "a", newline="") as f:
                csv.writer(f).writerow(["2026-11-13", 1, "x", 626, "", v])
        S = B.load_series(B.grain_files("w", root), root)
        self.assertEqual(S[626][1][date(2026, 11, 13)], 130)

    def test_plan_setup_windows(self):
        root = Path(tempfile.mkdtemp())
        calls = B.plan(self.folder_cfg(), root, date(2026, 11, 23))
        wk = [c for c in calls if c["grain"] == "week" and 1 in c["entities"] and c["insight"] == 626]
        self.assertTrue(all(d_.weekday() == 5 for d_ in (date.fromisoformat(c["start"]) for c in wk)))
        self.assertTrue(all(d_.weekday() == 4 for d_ in (date.fromisoformat(c["end"]) for c in wk)))
        self.assertEqual(wk[-1]["end"], "2026-11-20")
        self.assertTrue(all((date.fromisoformat(c["end"]) - date.fromisoformat(c["start"])).days < 48 * 7 for c in wk))
        self.assertEqual(sum((date.fromisoformat(c["end"]) - date.fromisoformat(c["start"])).days + 1 for c in wk), 165 * 7)
        mo = [c for c in calls if c["grain"] == "month" and 1 in c["entities"] and c["insight"] == 626]
        self.assertEqual((mo[0]["start"], mo[-1]["end"]), ("2023-11-01", "2026-10-31"))
        dy = [c for c in calls if c["grain"] == "day" and 1 in c["entities"] and c["insight"] == 626]
        self.assertEqual([(c["start"], c["end"]) for c in dy], [("2026-11-01", "2026-11-20"), ("2025-11-02", "2025-11-21")])
        self.assertEqual(next(c for c in calls if 9 in c["entities"])["args"]["entities"][0]["representation"], "category")

    def test_plan_repeat_repulls_eight_weeks(self):
        root = Path(tempfile.mkdtemp())
        for g in ("week", "month", "day"):
            (root / "data" / g).mkdir(parents=True)
        self.make(lambda x: 1)
        for g, src in (("week", "w.csv"), ("month", "m.csv"), ("day", "d.csv")):
            (root / "data" / g / f"2026-11-16_all_{g}.csv").write_text((self.dir / src).read_text())
        calls = B.plan(self.folder_cfg(absent=["627:9"]), root, date(2026, 11, 23))
        wk = [c for c in calls if c["grain"] == "week" and 1 in c["entities"] and c["insight"] == 626]
        self.assertEqual([(c["start"], c["end"]) for c in wk], [("2026-09-19", "2026-11-20")])
        mo = [c for c in calls if c["grain"] == "month" and 1 in c["entities"] and c["insight"] == 626]
        self.assertEqual([(c["start"], c["end"]) for c in mo], [("2026-09-01", "2026-10-31")])
        dy = [c for c in calls if c["grain"] == "day" and 1 in c["entities"] and c["insight"] == 626]
        self.assertEqual(len(dy), 1)                      # last year's days are already pulled in full
        self.assertFalse([c for c in calls if c["insight"] == 627 and 9 in c["entities"]])

    def test_shared_id_across_representations_needs_an_alias(self):
        # a ticker and a category can share a Carbon Arc id; one id per series would merge them
        c = self.folder_cfg()
        c["names"] = [{"id": 9, "name": "Ticker nine", "control": "Cat"}]
        root = Path(tempfile.mkdtemp())
        with self.assertRaises(AssertionError):
            B.plan(c, root, date(2026, 11, 23))
        c["controls"] = {"Cat": {"category": 90009}}
        c["carc_ids"] = {"90009": 9}
        c["representations"] = {"9": "ticker"}
        calls = B.plan(c, root, date(2026, 11, 23))
        cat = [x for x in calls if 90009 in x["entities"]]
        tick = [x for x in calls if 9 in x["entities"]]
        self.assertTrue(cat and tick)
        self.assertEqual(cat[0]["args"]["entities"], [{"carc_id": 9, "representation": "category"}])
        self.assertEqual(tick[0]["args"]["entities"], [{"carc_id": 9, "representation": "ticker"}])
        (root / "pulls").mkdir()
        (root / "pulls" / "p.json").write_text(json.dumps([dict(cat[0], start="2026-10-31", end="2026-11-13")]))
        table = ("| DATE | ENTITY REPRESENTATION | ENTITY ID | ENTITY NAME | CREDIT CARD SPEND |\n|:--|:--|--:|:--|--:|\n"
                 "| 2026-11-06 | category | 9 | Casual | 100 |\n")
        (root / "r.txt").write_text(table)
        n, out, _ = B.save(root / "pulls" / "p.json", 0, root / "r.txt")
        self.assertEqual(B.load_series([out], root)[626][90009][date(2026, 11, 6)], 100)

    def test_plan_packs_entities_that_share_a_window(self):
        # a repeat run: names with history share calls up to the row cap; a name with no history on an
        # insight gets its full history in calls of its own; a call never mixes representations
        root = Path(tempfile.mkdtemp())
        for g in ("week", "month", "day"):
            (root / "data" / g).mkdir(parents=True)
        self.make(lambda x: 1, extra=[(e, lambda x: 1) for e in range(2, 9)])
        for g, src in (("week", "w.csv"), ("month", "m.csv"), ("day", "d.csv")):
            (root / "data" / g / f"2026-11-16_all_{g}.csv").write_text((self.dir / src).read_text())
        c = self.folder_cfg(names=[{"id": e, "name": f"N{e}", "control": "Cat"} for e in range(1, 9)])
        calls = B.plan(c, root, date(2026, 11, 23))
        for x in calls:
            self.assertLessEqual(x["rows"], B.MAX_ROWS)
            self.assertEqual(len({a["representation"] for a in x["args"]["entities"]}), 1)
            self.assertEqual([a["carc_id"] for a in x["args"]["entities"]], x["carc_ids"])
        wk = [x for x in calls if (x["grain"], x["insight"]) == ("week", 626)]
        self.assertEqual(sorted(e for x in wk for e in x["entities"]), list(range(1, 10)))   # each once
        self.assertEqual([len(x["entities"]) for x in wk], [5, 3, 1])     # 9 weeks x 2 rows: five names a call
        self.assertEqual({(x["start"], x["end"]) for x in wk}, {("2026-09-19", "2026-11-20")})
        # insight 627: only name 1 has history; names 2-8 are new to it, so each pulls 165 weeks on its own
        new = [x for x in calls if (x["grain"], x["insight"]) == ("week", 627) and x["entities"] != [1]]
        self.assertTrue(all(len(x["entities"]) == 1 for x in new))
        self.assertEqual({x["entities"][0] for x in new}, set(range(2, 10)))
        self.assertEqual(sum((date.fromisoformat(x["end"]) - date.fromisoformat(x["start"])).days + 1
                             for x in new if x["entities"] == [2]), 165 * 7)
        # month: 2 months x 2 rows, so every name fits one call
        mo = [x for x in calls if (x["grain"], x["insight"]) == ("month", 626) and 9 not in x["entities"]]
        self.assertEqual([x["entities"] for x in mo], [list(range(1, 9))])

    def test_save_files_each_entity_in_a_shared_call(self):
        root = Path(tempfile.mkdtemp())
        (root / "pulls").mkdir()
        call = {"file": "data/week/2026-11-23_626_week.csv", "grain": "week", "insight": 626, "entities": [1, 90009],
                "carc_ids": [1, 9], "start": "2026-10-31", "end": "2026-11-13"}
        (root / "pulls" / "p.json").write_text(json.dumps([call]))
        head = "| DATE | ENTITY REPRESENTATION | ENTITY ID | ENTITY NAME | TRANSACTION METHOD | CREDIT CARD SPEND |\n|:--|:--|--:|:--|:--|--:|\n"
        both = head + ("| 2026-11-06 | service | 1 | One | Online | 10 |\n| 2026-11-06 | service | 1 | One | Physical | 90 |\n"
                       "| 2026-11-06 | service | 9 | Nine | Online | 5 |\n| 2026-11-06 | service | 9 | Nine | Physical | 45 |\n")
        (root / "r.txt").write_text(both)
        n, out, missing = B.save(root / "pulls" / "p.json", 0, root / "r.txt")
        self.assertEqual((n, missing), (4, []))
        S = B.load_series([out], root)
        self.assertEqual((S[626][1][date(2026, 11, 6)], S[626][90009][date(2026, 11, 6)]), (100, 50))
        # an entity that came back with no rows is reported, never read as zero
        out.unlink()
        (root / "r2.txt").write_text(head + "| 2026-11-06 | service | 1 | One | Online | 10 |\n")
        self.assertEqual(B.save(root / "pulls" / "p.json", 0, root / "r2.txt")[2], [90009])
        # no ENTITY ID column (a summary drops it): rows cannot be told apart, so refused
        out.unlink()
        (root / "r3.txt").write_text("| DATE | CREDIT CARD SPEND |\n|:--|--:|\n| 2026-11-06 | 100 |\n")
        with self.assertRaises(ValueError):
            B.save(root / "pulls" / "p.json", 0, root / "r3.txt")
        # a row for an entity the call did not ask for: refused, and nothing is written
        (root / "r4.txt").write_text(both.replace("| 9 | Nine | Physical", "| 7 | Seven | Physical"))
        with self.assertRaises(ValueError):
            B.save(root / "pulls" / "p.json", 0, root / "r4.txt")
        self.assertFalse(out.exists())

    def test_save_parses_table_and_checks_windows(self):
        root = Path(tempfile.mkdtemp())
        (root / "pulls").mkdir()
        call = {"file": "data/week/2026-11-23_626_week.csv", "grain": "week", "insight": 626, "entity": 110,
                "start": "2026-10-31", "end": "2026-11-13"}
        (root / "pulls" / "p.json").write_text(json.dumps([call]))
        table = ("### Detailed Results\n| DATE | ENTITY REPRESENTATION | ENTITY ID | ENTITY NAME | TRANSACTION METHOD | CREDIT CARD SPEND |\n"
                 "|:--|:--|--:|:--|:--|--:|\n| 2026-11-06 | category | 110 | Fast Casual | Online | 350388 |\n"
                 "| 2026-11-06 | category | 110 | Fast Casual | Physical | 1.01614e+06 |\n")
        (root / "r.txt").write_text(json.dumps({"data": table}))
        n, out, _ = B.save(root / "pulls" / "p.json", 0, root / "r.txt")
        self.assertEqual(n, 2)
        S = B.load_series([out], root)
        self.assertEqual(S[626][110][date(2026, 11, 6)], 350388 + 1016140)
        (root / "r2.txt").write_text("Fast Casual spend rose about 3% over the period.")
        with self.assertRaises(ValueError):
            B.save(root / "pulls" / "p.json", 0, root / "r2.txt")
        (root / "r3.txt").write_text(table.replace("2026-11-06", "2026-11-07"))
        with self.assertRaises(AssertionError):
            B.save(root / "pulls" / "p.json", 0, root / "r3.txt")

    def test_snapshot_compares_with_an_earlier_run_not_itself(self):
        root = Path(tempfile.mkdtemp())
        c = self.folder_cfg()
        old = {"626": {"1": {"2026-11-13": 100.0}}}
        (root / "snapshots").mkdir()
        (root / "snapshots" / "2026-11-09.json").write_text(json.dumps(old))
        new = {"626": {"1": {"2026-11-13": 120.0}}}
        self.assertTrue(B.snapshot_log(c, root, new)[0].startswith("REVISION"))
        self.assertTrue(B.snapshot_log(c, root, new)[0].startswith("REVISION"))     # a rebuild still sees it

    # ---- datasets that differ from card: week end day, a control from another insight, calendar events
    def test_saturday_weeks_and_control_insight(self):
        # a marketplace dataset: names on insight 700, its category on insight 701, weeks ending Saturday
        root = Path(tempfile.mkdtemp())
        p = root / "w.csv"; header(p)
        rnd = random.Random(3)
        sat = date(2023, 1, 7)
        rows = []
        while sat <= date(2026, 11, 7):
            g = 1.03 ** ((sat - date(2023, 1, 7)).days / 365) * (1 + rnd.gauss(0, .02))
            jump = 1.25 if sat > date(2026, 10, 10) else 1
            rows += [[sat.isoformat(), 1, "x", 700, "", 100 * g * jump], [sat.isoformat(), 9, "x", 701, "", 5000 * g]]
            sat += timedelta(weeks=1)
        with open(p, "a", newline="") as f:
            csv.writer(f).writerows(rows)
        c = cfg(files={"week": ["w.csv"], "month": [], "day": []}, fill={"700": "2026-11-10", "701": "2026-11-10"},
                week_end={"700": 5, "701": 5},
                metrics=[{"key": "mkt", "header": "M", "label": "Marketplace", "flag": True, "z": "basket",
                          "source": {"insight": 700, "control_insight": 701}}],
                trend={"metric": "mkt", "header": "t", "name": "t"}, tail={"header": "x", "format": "pct"})
        r = B.build(c, root)[0]["rows"][0]
        self.assertGreater(r["metrics"]["mkt"]["z"], 3)                      # the jump flags against the category
        self.assertEqual(r["history"]["weekly"]["mkt"]["labels"][-1], "Nov 7")   # cut on the Saturday
        with self.assertRaises(AssertionError):                               # Friday weeks are refused for it
            B.build(dict(c, week_end={}), root)
        calls = B.plan(dict(c, files={"week": "data/week", "month": "data/month", "day": "data/day"},
                            grains={"700": ["week"], "701": ["week"]}), Path(tempfile.mkdtemp()), date(2026, 11, 17))
        self.assertEqual({(x["insight"], e) for x in calls for e in x["entities"]}, {(700, 1), (701, 9)})
        self.assertTrue(all(date.fromisoformat(x["end"]).weekday() == 5 for x in calls))

    def test_price_per_item_against_category_ratio(self):
        # names' revenue and items on 700/702, the category's on 701/703: price per item reads against the
        # category's revenue / items, and the plan pulls the category on 701 and 703 only
        root = Path(tempfile.mkdtemp())
        p = root / "w.csv"; header(p)
        rnd = random.Random(4)
        sat, rows = date(2023, 1, 7), []
        while sat <= date(2026, 11, 7):
            g = 1.03 ** ((sat - date(2023, 1, 7)).days / 365) * (1 + rnd.gauss(0, .02))
            price = 1.3 if sat > date(2026, 10, 10) else 1          # the name's price per item jumps 30%
            rows += [[sat.isoformat(), 1, "x", 700, "", 100 * g * price], [sat.isoformat(), 1, "x", 702, "", 10 * g],
                     [sat.isoformat(), 9, "x", 701, "", 5000 * g], [sat.isoformat(), 9, "x", 703, "", 500 * g]]
            sat += timedelta(weeks=1)
        with open(p, "a", newline="") as f:
            csv.writer(f).writerows(rows)
        fill = {k: "2026-11-10" for k in ("700", "701", "702", "703")}
        c = cfg(files={"week": ["w.csv"], "month": [], "day": []}, fill=fill, week_end={k: 5 for k in fill},
                metrics=[{"key": "ppi", "header": "P", "label": "Price per item", "flag": True, "z": "basket",
                          "source": {"ratio": [700, 702], "control_ratio": [701, 703]}}],
                trend={"metric": "ppi", "header": "t", "name": "t"}, tail={"header": "x", "format": "pct"})
        r = B.build(c, root)[0]["rows"][0]
        self.assertAlmostEqual(r["metrics"]["ppi"]["value"], 30, delta=3)
        self.assertGreater(r["metrics"]["ppi"]["z"], 3)
        calls = B.plan(dict(c, files={"week": "data/week", "month": "data/month", "day": "data/day"},
                            grains={k: ["week"] for k in fill}), Path(tempfile.mkdtemp()), date(2026, 11, 17))
        self.assertEqual({(x["insight"], e) for x in calls for e in x["entities"]}, {(700, 1), (702, 1), (701, 9), (703, 9)})

    def test_calendar_event_on_one_metric_only(self):
        # a sale that lifts the name and its category alike: it cancels out of the gap, but shows in the
        # name's own YoY (no sale in that week a year before), so it is kept, on the metric it names only
        sale = lambda x: 1.6 if date(2025, 7, 8) <= x <= date(2025, 7, 11) else 1
        self.make(sale, cat_fn=sale)
        c = cfg(events=[{"entity": "all", "metrics": ["spend"], "date": "2025-07-08", "label": "sale"}])
        data, log, _ = B.build(c, self.dir)
        h = data["rows"][0]["history"]["monthly"]
        self.assertEqual([m["line"] for m in h["spend"]["markers"]], [1])
        self.assertNotIn("markers", h["txns"])
        self.assertTrue(any(l.startswith("EVENT KEPT Subject spend: 2025-07-08 sale") for l in log))

    # ---- events are drawn only where the series moves at them
    def test_event_with_no_move_is_dropped(self):
        self.make(lambda x: 1)
        c = cfg(events=[{"entity": 1, "date": "2025-07-08", "label": "launch"}])
        data, log, _ = B.build(c, self.dir)
        hist = data["rows"][0]["history"]
        for view in ("weekly", "monthly"):
            for key in ("spend", "txns"):
                self.assertNotIn("markers", hist[view][key])
        dropped = [l for l in log if l.startswith("EVENT DROPPED Subject")]
        self.assertEqual(len(dropped), 2)                                  # once per metric, never silently
        self.assertTrue(all("no move past ±2.0σ" in l for l in dropped))

    def test_event_at_a_step_is_kept(self):
        # the name steps up 25% against its category from the event's date: a ring on last year's line
        self.make(lambda x: 1.25 if date(2025, 8, 1) <= x <= date(2025, 9, 30) else 1)
        c = cfg(events=[{"entity": 1, "date": "2025-08-01", "label": "launch"}])
        data, log, _ = B.build(c, self.dir)
        h = data["rows"][0]["history"]["monthly"]["spend"]
        self.assertEqual(h["markers"], [{"i": 8, "line": 1, "label": "Aug 1, 2025: launch"}])
        self.assertTrue(any(l.startswith("EVENT KEPT Subject spend: 2025-08-01 launch") for l in log))

    def test_event_check_rarely_passes_noise(self):
        # one reading of the change across the date: on a series with no move, few random dates pass the
        # default ±2.0σ line (the best of six overlapping readings had let a third through)
        self.make(lambda x: 1)
        s = B.pick(B.load_series(["w.csv"], self.dir), {"insight": 627}, 1, False)
        fn, cut = B.series_fn_for(s, None), FILL
        dates = [date(2024, 12, 1) + timedelta(days=k) for k in range(0, 660, 3)]
        passed = [B.event_move(fn, x, cut, 2.0)[0] for x in dates]
        self.assertLess(sum(passed) / len(passed), 0.12)

    def test_event_without_enough_history_is_dropped(self):
        # the overlay's two-years-ago line reaches Jan 2024, but a z there needs a year of YoY before it,
        # which the pulls do not hold: no marker, and the log says why
        self.make(lambda x: 1.3 if date(2024, 1, 10) <= x <= date(2024, 2, 20) else 1)
        first = FILL - (B.SETUP_WEEKS - 1) * B.WK - timedelta(days=6)      # what a setup run actually pulls
        c = cfg(events=[{"entity": 1, "date": "2024-01-10", "label": "promo"}], drop_before=first.isoformat())
        data, log, _ = B.build(c, self.dir)
        self.assertNotIn("markers", data["rows"][0]["history"]["monthly"]["spend"])
        self.assertTrue(any(l.startswith("EVENT DROPPED Subject spend: 2024-01-10 promo: not enough history")
                            for l in log))

    def test_template_fill_escapes_closing_tags(self):
        self.make(lambda x: 1)
        out = B.fill_template((self.dir / "tpl.html").read_text(), {"meta": {"note": "a </script> b"}})
        self.assertIn("<\\/script>", out)
        self.assertEqual(out.count("</script>"), 2)

    # ---- peers controls, median reads, calibration and data-break checks (coffee pilot)
    @staticmethod
    def own(e, fn=lambda x: 1):
        """An entity's own noise on top of fn, so names are not copies of one another (a gap of exactly 0 has no σ)."""
        rnd = random.Random(100 + e)
        wob = {x: 1 + rnd.gauss(0, .03) for x in days(START, FILL)}
        return lambda x: fn(x) * wob[x]

    def peers_cfg(self, n_names=8, **ctl):
        c = cfg(controls={"P": {"peers": "g", **ctl}})
        c["names"] = [{"id": i, "name": f"N{i}", "group": "g", "control": "P"} for i in range(1, n_names + 1)]
        return c

    def test_peers_median_ignores_the_largest_member(self):
        # one member 100x the others' size jumps 30% in the last 4 weeks; the subject is flat
        jump = lambda x: 1.3 if x > FILL - timedelta(days=28) else 1
        self.make(lambda x: 1, extra=[(2, self.own(2, lambda x: 100 * jump(x))), *[(e, self.own(e)) for e in range(3, 9)]])
        data, _, _ = B.build(self.peers_cfg(), self.dir)
        self.assertLess(abs(data["rows"][0]["metrics"]["spend"]["z"]), 2)          # median: the big one is one of 7
        self.assertEqual(data["rows"][0]["history"]["weekly"]["spend"]["vs"], "peers")
        data, _, _ = B.build(self.peers_cfg(aggregate="sum"), self.dir)
        self.assertLess(data["rows"][0]["metrics"]["spend"]["z"], -3)              # summed: the big one is the control

    def test_peers_leave_the_name_out_and_need_six_others(self):
        jump = lambda x: 1.2 if x > FILL - timedelta(days=28) else 1
        self.make(jump, extra=[(e, self.own(e)) for e in range(2, 8)])
        data, _, _ = B.build(self.peers_cfg(n_names=7), self.dir)                 # 6 besides the name
        self.assertGreater(data["rows"][0]["metrics"]["spend"]["z"], 3)            # its own jump is not in its control
        with self.assertRaises(AssertionError):
            B.build(self.peers_cfg(n_names=6), self.dir)                            # 5 besides the name

    def test_peers_are_names_so_no_alias_and_no_extra_pulls(self):
        self.make(lambda x: 1, extra=[(e, self.own(e)) for e in range(2, 9)])
        c = self.peers_cfg()
        B.check_ids(c)                                                              # names in a peers control are fine
        ents = {e for call in B.plan(c, self.dir, FILL) for e in call["entities"]}
        self.assertEqual(ents, set(range(1, 9)))
        c["controls"]["b"] = {"basket": [2, 3, 4, 5, 6, 7]}                         # a basket reusing names is not
        with self.assertRaises(AssertionError):
            B.check_ids(c)

    def test_median_control_writes_a_rank_not_drop_one(self):
        jump = lambda x: 1.2 if x > FILL - timedelta(days=28) else 1
        self.make(jump, extra=[(e, self.own(e)) for e in range(2, 9)])
        c = self.peers_cfg(label="names in the group")
        data, log, _ = B.build(c, self.dir)
        self.assertIn("1st of the 8 names in the group", data["rows"][0]["note"])
        self.assertFalse(any("drop-one" in l for l in log))

    def test_cal_lines(self):
        zs = [i / 100 for i in range(1000)]                                         # |z| from 0 to 9.99
        self.assertEqual(B.cal_lines(zs)[:2], (9.5, 9.0))
        calm = [0.5] * 1000                                                         # a calm list: floors apply
        self.assertEqual(B.cal_lines(calm)[:2], (2.0, 1.5))
        flag, edge, note = B.cal_lines([3.0] * 100)                                 # too few readings: defaults
        self.assertEqual((flag, edge), (2.0, 1.5))
        self.assertIn("fewer than", note)

    def test_calibrate_writes_lines_build_reads_them(self):
        self.make(lambda x: 1, extra=[(e, self.own(e)) for e in range(2, 9)])
        c = self.peers_cfg()
        block, log = B.calibrate(c, self.dir)
        self.assertGreaterEqual(block["readings"], B.CAL_MIN_READINGS)
        self.assertGreaterEqual(block["flag"], 2.0)
        self.assertLess(block["edge"], block["flag"])
        self.assertEqual(block["to"], FILL.isoformat())
        c["calibration"] = block
        before = json.dumps(c, sort_keys=True)
        data, log, _ = B.build(c, self.dir)
        self.assertEqual(json.dumps(c, sort_keys=True), before)                    # a build never moves the lines
        m = data["meta"]
        self.assertEqual(m["defaultThreshold"], block["flag"])
        self.assertAlmostEqual(m["watchGap"], round(block["flag"] - block["edge"], 1))
        self.assertIn("own history", m["note"])
        self.assertFalse(any(l.startswith("CALIBRATION") for l in log))

    def test_build_reminds_when_lines_are_old_or_the_list_changed(self):
        self.make(lambda x: 1, extra=[(e, self.own(e)) for e in range(2, 9)])
        c = self.peers_cfg()
        block, _ = B.calibrate(c, self.dir)
        block["to"] = (FILL - timedelta(weeks=20)).isoformat()
        c["calibration"] = block
        _, log, _ = B.build(c, self.dir)
        self.assertTrue(any(l.startswith("CALIBRATION: 20 weeks old") for l in log), log)
        c["names"] = c["names"][:-1]
        _, log, _ = B.build(c, self.dir)
        self.assertTrue(any("changed since the list was calibrated" in l for l in log), log)

    def test_category_smaller_than_its_name_is_flagged(self):
        self.make(lambda x: 1, cat_fn=lambda x: 0.001)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertTrue(any(l.startswith("CATEGORY TOO SMALL? Cat") for l in log), log)
        self.make(lambda x: 1)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertFalse(any("TOO SMALL" in l for l in log))

    def test_name_break_on_level_and_online_share(self):
        step = lambda x: 10 if x > date(2025, 9, 1) else 1
        self.make(step)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertTrue(any(l.startswith("NAME BREAK? Subject: its level stepped up 10x") for l in log), log)
        self.make(lambda x: 1)
        rows = list(csv.reader(open(self.dir / "w.csv")))
        for r in rows[1:]:                                                          # online drops out from Mar 2025
            if r[1] == "1" and r[3] == "626" and r[4] == "Online" and r[0] >= "2025-03-01":
                r[5] = "0.0"
        csv.writer(open(self.dir / "w.csv", "w", newline="")).writerows(rows)
        _, log, _ = B.build(cfg(), self.dir)
        self.assertTrue(any(l.startswith("NAME BREAK? Subject: its online share of spend went from 10%") for l in log), log)
        self.assertFalse(any("level stepped" in l for l in log))                  # 10% is not a 3x level step

    def test_excluded_names_are_listed(self):
        self.make(lambda x: 1)
        data, _, _ = B.build(cfg(excluded=[{"name": "Brand Z", "reason": "a data break in July"}]), self.dir)
        self.assertIn("Not on this page: Brand Z (a data break in July).", data["meta"]["note"])

    def test_compare_defaults_only_names_on_the_list(self):
        self.make(lambda x: 1)
        data, _, _ = B.build(cfg(), self.dir)
        self.assertNotIn("compare", data["meta"])                              # no config: the page picks the top five
        data, log, _ = B.build(cfg(compare={"defaults": ["Subject", "Brand Z"]}), self.dir)
        self.assertEqual(data["meta"]["compare"], {"defaults": ["Subject"]})
        self.assertTrue(any(l.startswith("COMPARE: not names on this list") and "Brand Z" in l for l in log), log)
        data, _, _ = B.build(cfg(compare={"show": False}), self.dir)
        self.assertEqual(data["meta"]["compare"], {"show": False})

    def test_levels_cover_a_year_and_three_years_and_shares_add_up(self):
        late = lambda x: 0 if x < date(2025, 6, 1) else 1                     # a name with no spend before Jun 2025
        self.make(lambda x: 1, extra=((2, lambda x: 0.5), (3, lambda x: 2), (4, late)))
        c = cfg(names=[{"id": i, "name": n, "control": "Cat"} for i, n in ((1, "Subject"), (2, "Two"), (3, "Three"), (4, "Late"))])
        data, _, _ = B.build(c, self.dir)
        rows = {r["name"]: r for r in data["rows"]}
        why = rows["Subject"]["history"]["weekly"]["spend"]["why"]
        for r in rows.values():
            lw, lm = r["levels"]["weekly"]["spend"], r["levels"]["monthly"]["spend"]
            self.assertEqual(len(lw["labels"]), B.LEVEL_WEEKS)
            self.assertEqual(lw["labels"][-B.WHY_WEEKS:], why["labels"])      # ends on the YoY weeks
            self.assertEqual(len(lm["labels"]), B.LEVEL_MONTHS)
            self.assertEqual(lm["labels"][-1], "Oct '26")                     # the last complete month before the fill
        late_m = rows["Late"]["levels"]["monthly"]["spend"]
        self.assertEqual(late_m["values"][0], 0.0)                            # pulled, no spend yet: 0, not missing
        self.assertEqual(late_m["from"], "Jun '25")
        self.assertNotIn("from", rows["Subject"]["levels"]["monthly"]["spend"])
        last = sum(r["levels"]["weekly"]["spend"]["values"][-1] for r in rows.values())
        shares = {n: 100 * r["levels"]["weekly"]["spend"]["values"][-1] / last for n, r in rows.items()}
        self.assertAlmostEqual(sum(shares.values()), 100.0, places=6)
        self.assertTrue(shares["Three"] > shares["Subject"] > shares["Two"])
        self.assertIsNone(B.level_weeks(B.ratio({}, {}), B.d("2026-11-13"), set()))   # a ratio (ticket) has no share

    # ---- template v1.14: every row hands off to one deep-dive report; a flagged row's is anchored on the inflection
    def test_inflection_crossed_and_began(self):
        cut = date(2026, 11, 13)
        why = {"z": [0.2, 0.5, 0.9, 1.4, 2.2, 3.1, 3.4]}      # weeks Sep 25 .. Nov 13; line 3.0
        inf = B.inflection(why, cut, 3.0)
        self.assertEqual(inf["crossed"], date(2026, 11, 6))   # first week of the run beyond the line
        self.assertEqual(inf["began"], date(2026, 10, 16))    # the last week before it under 1σ
        self.assertEqual(inf["from"], date(2026, 9, 19))      # 27 days before: the start of that 4-week window
        self.assertTrue(inf["up"])
        down = B.inflection({"z": [-0.4, -1.2, -2.8, -2.1, -3.0]}, cut, 2.0)
        self.assertEqual(down["crossed"], date(2026, 10, 30))  # the run beyond −2.0σ, not the earlier dip
        self.assertEqual(down["began"], date(2026, 10, 16))
        self.assertFalse(down["up"])
        always = B.inflection({"z": [1.5, 1.8, 2.5]}, cut, 2.0)
        self.assertIsNone(always["began"])                    # past 1σ for every drawn week: began before the view
        self.assertEqual(always["from"], date(2026, 10, 30) - timedelta(days=27))

    def test_deep_dive_anchors_a_flagged_row(self):
        self.make(lambda x: 1.2 if x > FILL - timedelta(days=28) else 1)
        events = [{"entity": 1, "date": "2026-10-20", "label": "Price cut"},
                  {"entity": 1, "date": "2025-10-21", "label": "Last year's promotion"},
                  {"entity": 1, "date": "2026-03-01", "label": "Too early"},
                  {"entity": 2, "date": "2026-10-20", "label": "Another name's event"}]
        data, _, _ = B.build(cfg(events=events, own="Brand"), self.dir)
        r = data["rows"][0]
        dd = r["deepDive"]
        self.assertEqual(dd["report"], "company-insights-report")
        a = dd["anchor"]
        self.assertEqual(a["key"], "spend")
        self.assertEqual(a["z"], r["metrics"]["spend"]["z"])
        w = r["history"]["weekly"]["spend"]["why"]
        self.assertIn(a["crossed"][:6].strip(","), w["labels"])                    # dated off the row's own z series
        self.assertEqual(a["to"], "Nov 13, 2026")
        self.assertEqual(dd["events"], ["Oct 20, 2026: Price cut",
                                        "Oct 21, 2025: Last year's promotion (a year earlier)"])
        for text in ("company insights report on Subject (Carbon Arc 1)", "Brand's own strategy team",
                     "crossed the flag line", "same weeks a year earlier", "Price cut"):
            self.assertIn(text, dd["prompt"])

    def test_composition_splits_the_gap_between_name_and_control(self):
        why = {"name": [-9.0, -8.0, -5.0], "control": [3.0, 2.0, -3.0]}
        c = B.composition(why, 0)      # the name rose 4 pts, the control fell 6: the gap closed 10, 60% of it the control
        self.assertEqual((c["nameFrom"], c["nameTo"], c["controlFrom"], c["controlTo"]), (-9.0, -5.0, 3.0, -3.0))
        self.assertEqual((c["kind"], c["pct"], c["testSet"]), ("against", 60, True))
        w = B.composition({"name": [-0.5, -11.7], "control": [2.5, -5.5]}, 0)   # both fell: control 8.0 of 11.2
        self.assertEqual((w["kind"], w["pct"], w["testSet"]), ("with", 71, True))
        self.assertIn("8.0 of the name's 11.2 points", w["text"])
        o = B.composition({"name": [1.0, 2.0], "control": [1.0, 5.0]}, 0)      # both rose, the control by more
        self.assertEqual((o["kind"], o["testSet"]), ("outran", True))
        own = B.composition({"name": [0.0, 6.0], "control": [1.0, 1.0]}, 0)    # control flat: the name's own
        self.assertEqual((own["kind"], own["pct"], own["testSet"]), ("against", 0, False))
        self.assertIsNone(B.composition({"name": [1.0, 2.0], "control": None}, 0))   # own history: nothing to split
        self.assertEqual([B.poss(x) for x in ("Joe's", "Bean Bros", "Brand")], ["Joe's", "Bean Bros'", "Brand's"])

    def test_deep_dive_prompt_names_the_control_share(self):
        # a flat subject against a category that drops: the gap opens on the control alone
        self.make(lambda x: 1, cat_fn=lambda x: 0.8 if x > FILL - timedelta(days=28) else 1)
        data, _, _ = B.build(cfg(), self.dir)
        a = data["rows"][0]["deepDive"]["anchor"]
        self.assertIsNotNone(a)
        self.assertTrue(a["composition"]["testSet"])
        self.assertIn("Test the set as well as the name", data["rows"][0]["deepDive"]["prompt"])

    def test_deep_dive_on_a_normal_row_has_no_anchor(self):
        self.make(lambda x: 1)
        data, _, _ = B.build(cfg(), self.dir)
        dd = data["rows"][0]["deepDive"]
        self.assertIsNone(dd["anchor"])
        self.assertIn("run the standard report", dd["prompt"])

    def test_deep_dive_report_follows_the_reader(self):
        self.make(lambda x: 1)
        names = [{"id": 1, "name": "Subject", "control": "Cat", "tag": "SUBJ"}]
        data, _, _ = B.build(cfg(reader="investor", names=names), self.dir)
        self.assertEqual(data["rows"][0]["deepDive"]["report"], "company-earnings-preview")
        self.assertIn("ticker SUBJ", data["rows"][0]["deepDive"]["prompt"])
        names[0]["tag"] = "Private"                         # a private name on an investor list: no quarter to preview
        data, _, _ = B.build(cfg(reader="investor", names=names), self.dir)
        self.assertEqual(data["rows"][0]["deepDive"]["report"], "company-insights-report")
        names[0]["deep_dive"] = "ca-benchmark"              # only the two reports are allowed
        with self.assertRaises(AssertionError):
            B.build(cfg(names=names), self.dir)


if __name__ == "__main__":
    unittest.main()
