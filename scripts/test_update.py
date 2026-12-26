import datetime as dt
import unittest

from update import agreed, build, parse, tidy

TODAY = dt.date(2027, 1, 10)


def year(**extra):
    days = {"2027-01-01": ["신정"]} | {f"2027-03-{day:02}": ["공휴일"] for day in range(1, 20)}
    return parse(days | {key.replace("d", "2027-").replace("_", "-"): [name] for key, name in extra.items()}, 2027)


class UpdateTest(unittest.TestCase):
    def test_needs_two_sources(self):
        base = year()
        one = agreed([year(d02_05="임시공휴일"), year(), year()])
        two = agreed([year(d02_05="임시공휴일(국무회의)"), year(d02_05="임시공휴일"), year()])
        self.assertEqual(build({2027: one}, base, {}, {}, TODAY)["added"], {})
        self.assertEqual(build({2027: two}, base, {}, {}, TODAY)["added"], {"2027-02-05": "임시공휴일"})

    def test_keeps_previous_when_sources_fail(self):
        previous = {"2027-02-05": "임시공휴일"}
        self.assertEqual(build({}, {}, previous, {}, TODAY)["added"], previous)

    def test_drops_cancelled_and_past_days(self):
        previous = {"2027-01-02": "임시공휴일", "2027-02-05": "임시공휴일"}
        self.assertEqual(build({2027: agreed([year(), year()])}, year(), previous, {}, TODAY)["added"], {})
        self.assertEqual(build({}, {}, previous, {}, TODAY)["added"], {"2027-02-05": "임시공휴일"})

    def test_manual_wins(self):
        manual = {"added": {"2027-02-05": "임시공휴일"}, "removed": ["2027-03-01"]}
        self.assertEqual(build({2027: year()}, year(), {}, manual, TODAY), manual)

    def test_rejects_broken_data(self):
        for data in ({}, {"holidays": []}, {"2027-01-01": ["신정"]}, {"엉뚱": ["값"]}):
            with self.assertRaises(ValueError):
                parse(data, 2027)

    def test_names(self):
        self.assertEqual(tidy("제22대 국회의원선거"), "선거일")
        self.assertEqual(tidy("대체공휴일(삼일절)"), "삼일절 대체공휴일")


if __name__ == "__main__":
    unittest.main()
