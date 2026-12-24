#!/usr/bin/env python3
"""Verifier for "Nine Earthquakes Listed Twice, One Year Apart, in the NCEI/WDS
Global Significant Earthquake Database".

Recomputes the following numbers of the paper from the files in data/:

  Section 1  dates and deaths of the 18 entries in Table 1
  Section 3  pairs of entries one year apart in the list itself
  Section 4  the pairs of 1930 to 1952 against two instrumental catalogues,
             the completeness of these catalogues, and other separations in time
  Section 5  newspaper articles after each date
  Section 6  dates and weekdays in contemporary reports
  Section 7  duplicate flags, deaths and magnitudes

Usage:
    python3 -I -B verify.py

Python 3.9 or later, standard library only. Takes a few seconds.
"""
import csv
import math
from collections import Counter, defaultdict, namedtuple
from datetime import date, datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
KM_PER_DEGREE = 111.195

# The nine duplicates of Table 1: wrong entry and right entry
MODERN = {3405: 3446, 3461: 3460, 3520: 3489, 9900: 9232, 3938: 3972, 3949: 3914}
OLDER = {1098: 1109, 1804: 6048, 1989: 8153}
NINE = {**OLDER, **MODERN}
UNDECIDED = {3968: 3996}                                # Philippines, 1951 and 1952
DOUBTED = {(907, 910), (6072, 6073), (6120, 10017)}     # doubted in the comments of the list

passed, failed = [], []


def check(label, value, expected):
    """Compares a recomputed value with the value printed in the paper."""
    if value == expected:
        passed.append(label)
        print(f"  [PASS] {label}: {value}")
    else:
        failed.append(label)
        print(f"  [FAIL] {label}: {value}, the paper has {expected}")


# ---------------------------------------------------------------------------
# Reading the data
# ---------------------------------------------------------------------------

def table(name):
    with open(DATA / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def whole(text):
    return int(text) if text else None


def decimal(text):
    return float(text) if text else None


def distance(a, b):
    """Great-circle distance in degrees between two positions (latitude, longitude)."""
    p, q = math.radians(a[0]), math.radians(b[0])
    turn = math.radians(a[1] - b[1])
    cosine = math.sin(p) * math.sin(q) + math.cos(p) * math.cos(q) * math.cos(turn)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


class Entry:
    """One entry of the NCEI/WDS list."""

    def __init__(self, row):
        self.id = int(row["id"])
        self.year, self.month, self.day = int(row["year"]), whole(row["month"]), whole(row["day"])
        self.hour, self.minute = whole(row["hour"]), whole(row["minute"])
        self.magnitude, self.deaths = decimal(row["magnitude"]), whole(row["deaths"])
        self.position = None
        if row["latitude"] and row["longitude"]:
            self.position = float(row["latitude"]), float(row["longitude"])

    def on(self, shift=0):
        """The calendar date, moved by a number of years. 29 February counts as 28 February."""
        day = min(self.day, 28) if self.month == 2 else self.day
        return date(self.year + shift, self.month, day)

    def clock(self):
        """Minutes since midnight, or None if the entry gives no hour and minute."""
        if self.hour is None or self.minute is None:
            return None
        return 60 * self.hour + self.minute

    def kind(self):
        """The rows of Table 3."""
        if self.hour is None:
            return "no hour"
        if self.magnitude is None:
            return "hour, no magnitude"
        return "hour, magnitude 6.5 or more" if self.magnitude >= 6.5 else "hour, magnitude below 6.5"


Event = namedtuple("Event", "time position magnitude")


class Catalogue:
    """Events of the instrumental catalogues, searched by date."""

    def __init__(self, name):
        self.by_date = defaultdict(list)
        for row in table(name):
            position = float(row["latitude"]), float(row["longitude"])
            event = Event(datetime.fromisoformat(row["time_utc"]), position, decimal(row["magnitude"]))
            self.by_date[event.time.date()].append(event)

    def around(self, day):
        """Events on a day, the day before and the day after."""
        return [e for k in (-1, 0, 1) for e in self.by_date.get(day + timedelta(k), ())]

    def near_in_time(self, entry, day, hours):
        """Events within some hours of the entry, or on the three days if it gives no hour."""
        if entry.hour is None:
            return self.around(day)
        time = datetime(day.year, day.month, day.day, entry.hour, entry.minute or 0)
        return [e for e in self.around(day) if abs((e.time - time).total_seconds()) <= 3600 * hours]

    def match(self, entry, shift=0, smallest=None):
        """Events within 6 degrees and 2 hours of the entry, or one day if it gives no hour."""
        found = [e for e in self.near_in_time(entry, entry.on(shift), 2)
                 if distance(entry.position, e.position) <= 6]
        if smallest is not None:
            found = [e for e in found if (e.magnitude or 0) >= smallest]
        return found

    def nearest(self, entry):
        """Distance in km to the nearest event anywhere within one hour of the entry."""
        found = self.near_in_time(entry, entry.on(), 1)
        return min((round(distance(entry.position, e.position) * KM_PER_DEGREE) for e in found), default=None)


# ---------------------------------------------------------------------------
# The sections of the paper
# ---------------------------------------------------------------------------

def section_1(by_id):
    print("Section 1: the entries of Table 1")
    expected = {
        1098: ("1687-02-19", None), 1109: ("1688-02-19", None),
        1804: ("1837-11-28", None), 6048: ("1836-11-28", None),
        1989: ("1855-08-22", None), 8153: ("1856-08-22", 8),
        3405: ("1930-01-28", None), 3446: ("1931-01-28", 90),
        3461: ("1930-03-31", 1000), 3460: ("1931-03-31", 2450),
        3520: ("1933-05-21", None), 3489: ("1932-05-21", 5),
        9900: ("1934-12-12", None), 9232: ("1933-12-12", None),
        3938: ("1950-05-16", None), 3972: ("1951-05-16", None),
        3949: ("1950-08-05", None), 3914: ("1949-08-05", 6000),
    }
    for wrong, right in NINE.items():
        value = [(by_id[i].on().isoformat(), by_id[i].deaths) for i in (wrong, right)]
        check(f"entries {wrong} and {right}, dates and deaths", value, [expected[wrong], expected[right]])


def pairs_one_year_apart(entries):
    """All pairs within 250 km of each other in consecutive years, with the offset in days
    between their calendar dates, from -100 to 100."""
    by_year = defaultdict(list)
    for e in entries:
        by_year[e.year].append(e)
    pairs = []
    for a in entries:
        for b in by_year.get(a.year + 1, ()):
            offset = (b.on() - a.on(1)).days
            if abs(offset) <= 100 and distance(a.position, b.position) * KM_PER_DEGREE <= 250:
                pairs.append((offset, a, b))
    return pairs


def group(a, b):
    """The four groups of same-day pairs in Section 3."""
    if a.id in NINE or b.id in NINE:
        return "duplicates"
    if a.id in UNDECIDED:
        return "undecided"
    return "already doubted" if (a.id, b.id) in DOUBTED else "two earthquakes"


def section_3(by_id, entries, pairs):
    print("Section 3: pairs of entries one year apart")
    check("entries in the list", len(by_id), 6651)
    check("entries since the year 1000 with a full date and a position", len(entries), 5966)
    count = Counter(offset for offset, a, b in pairs)
    others = [count[offset] for offset in range(-100, 101) if offset]
    check("pairs that share the month and the day", count[0], 21)
    check("pairs at the other 200 offsets, all together", sum(others), 693)
    check("largest number at any other offset", max(others), 9)
    same_day = [(a, b) for offset, a, b in pairs if offset == 0]
    early = sum(a.year < 1930 for a, b in same_day)
    check("same-day pairs before 1930, and from 1930 on", (early, len(same_day) - early), (7, 14))
    stored = {int(r["offset_days"]): int(r["pairs"]) for r in table("pairs_by_offset.csv")}
    check("Figure 1 shows these counts", stored == {k: count[k] for k in range(-100, 101)}, True)
    groups = Counter(group(a, b) for a, b in same_day)
    check("groups of same-day pairs", dict(sorted(groups.items())),
          {"already doubted": 3, "duplicates": 9, "two earthquakes": 8, "undecided": 1})


def section_4(by_id, entries, pairs):
    print("Section 4: instrumental catalogues")
    catalogue = Catalogue("instrument_events_1929_1956.csv")
    check("catalogue events, 1929 to 1956", sum(map(len, catalogue.by_date.values())), 27002)

    seven = {**MODERN, **UNDECIDED}
    expected = {3405: (0, 2), 3461: (0, 2), 3520: (0, 2), 9900: (0, 2), 3938: (0, 1), 3949: (0, 3), 3968: (1, 2)}
    for first, second in seven.items():
        value = len(catalogue.match(by_id[first])), len(catalogue.match(by_id[second]))
        check(f"events matching the entries {first} and {second} (Table 2)", value, expected[first])
    apart = {wrong: abs(by_id[wrong].clock() - by_id[right].clock())
             for wrong, right in MODERN.items() if by_id[wrong].clock() is not None}
    check("minutes between the two clock times (Table 2)", apart, {3405: 30, 3520: 0, 9900: 4, 3938: 0, 3949: 0})
    check("km to the nearest event anywhere within an hour of the wrong entry",
          {wrong: catalogue.nearest(by_id[wrong]) for wrong in apart},
          {3405: 15145, 3520: None, 9900: None, 3938: None, 3949: None})

    # How complete the catalogues are
    used = {*seven, *seven.values()}
    others = [e for e in entries if 1930 <= e.year <= 1955 and e.id not in used]
    found = {e.id: bool(catalogue.match(e)) for e in others}
    check("other entries of 1930 to 1955, and those found", (len(others), sum(found.values())), (553, 475))
    moved = [sum(bool(catalogue.match(e, shift)) for e in others) for shift in (-1, 1)]
    check("found if the year is moved back, or on, by one", moved, [3, 4])
    large = [found[e.id] for e in others if (e.magnitude or 0) >= 7]
    check("other entries of magnitude 7 or more, and those missing", (len(large), large.count(False)), (218, 4))
    for kind, value in (("hour, magnitude 6.5 or more", (288, 4)), ("hour, magnitude below 6.5", (143, 14)),
                        ("hour, no magnitude", (63, 23)), ("no hour", (59, 37))):
        there = [found[e.id] for e in others if e.kind() == kind]
        check(f"entries with {kind}, and those missing (Table 3)", (len(there), there.count(False)), value)

    # Pairs one year apart that are not on the same day
    clocks = [abs(a.clock() - b.clock()) for offset, a, b in pairs
              if offset and a.year >= 1930 and a.clock() is not None and b.clock() is not None]
    close = sum(min(gap, 1440 - gap) <= 30 for gap in clocks)
    check("other pairs since 1930 with two clock times, and those within 30 minutes", (len(clocks), close), (475, 18))
    near = [(a, b) for offset, a, b in pairs
            if offset and a.year >= 1930 and b.year <= 1955 and not {a.id, b.id} & used]
    one_only = [(a, b) for a, b in near if found[a.id] != found[b.id]]
    check("pairs of 1930 to 1955 with other offsets, and those with one match only", (len(near), len(one_only)), (41, 11))
    absent = [b if found[a.id] else a for a, b in one_only]
    check("missing entries among them with an hour and magnitude 6.5 or more",
          sum(e.kind() == "hour, magnitude 6.5 or more" for e in absent), 0)

    # Pairs that are 31 to 1530 days apart, away from whole years
    period = sorted((e for e in entries if 1930 <= e.year <= 1955), key=Entry.on)
    found = {e.id: bool(catalogue.match(e)) for e in period}
    whole_years = {day + k for day in (365, 366, 730, 731, 1095, 1096, 1461) for k in range(-5, 6)}
    separations = [days for days in range(31, 1531) if days not in whole_years]
    total, single = Counter(), Counter()
    for i, a in enumerate(period):
        for b in period[i + 1:]:
            days = (b.on() - a.on()).days
            if days > 1530:
                break
            if distance(a.position, b.position) * KM_PER_DEGREE <= 250:
                total[days] += 1
                single[days] += found[a.id] != found[b.id]
    total, single = [total[days] for days in separations], [single[days] for days in separations]
    check("other separations in time, and those without any pair", (len(separations), total.count(0)), (1453, 1131))
    check("pairs at these separations, and those with one match only", (sum(total), sum(single)), (373, 101))
    check("largest numbers at a single separation", (max(total), max(single)), (3, 2))

    # The same-day pairs after 1955
    later = Catalogue("instrument_events_later_pairs.csv")
    recent = [(a, b) for offset, a, b in pairs if offset == 0 and a.year >= 1956]
    both = [sum(bool(later.match(a, 0, m)) and bool(later.match(b, 0, m)) for a, b in recent) for m in (4.3, 5.0)]
    check("same-day pairs after 1955, and both earthquakes found from magnitude 4.3, and from 5",
          (len(recent), *both), (7, 7, 6))


def section_5():
    print("Section 5: newspapers")
    windows = defaultdict(dict)         # (place, archive) -> (first day, last day) -> articles
    for r in table("newspaper_counts.csv"):
        days = date.fromisoformat(r["first_day"]), date.fromisoformat(r["last_day"])
        windows[r["place"], r["archive"]][days] = int(r["articles"])
    check("windows searched", sum(map(len, windows.values())), 3049)
    expected = {
        "Managua, Nicaragua": (3, 844, 178, 1, 66), "Korce, Albania": (4, 204, 87, 3, 91),
        "El Salvador": (0, 66, 178, 3, 574), "Ecuador": (1, 437, 178, 0, 18),
        "Southern Peru": (63, 11, 178, 0, 45), "Algeria": (2, 45, 251, 1, 11),
        "Bima, Sumbawa": (0, 1, 238, 0, 8),
    }
    print("  Dutch articles after the wrong date and after the right date, then number,")
    print("  median and largest count of the ordinary windows (Table 4)")
    for row in table("newspaper_pairs.csv"):
        length = timedelta(int(row["window_days"]))
        dates = [date.fromisoformat(row["wrong_date"]), date.fromisoformat(row["right_date"])]
        counts = windows[row["place"], "Delpher"]
        after = [counts[day, day + length - timedelta(1)] for day in dates]

        # Ordinary windows do not touch the weeks after the two dates. For the windows of
        # 21 days, these weeks are the first four months.
        quiet = timedelta(120) if length.days == 21 else length - timedelta(1)
        rest = sorted(n for (first, last), n in counts.items()
                      if not any(first <= day + quiet and last >= day for day in dates))
        value = (*after, len(rest), rest[len(rest) // 2], rest[-1])
        check(row["place"], value, expected[row["place"]])
    papers = windows["Managua, Nicaragua", "Papers Past"]
    check("New Zealand articles on Managua from 31 March 1930, and from 31 March 1931",
          [n for (first, last), n in papers.items() if (first.month, first.day) == (3, 31)], [0, 10])


def julian_weekday(year, month, day):
    """Day of the week of a date in the Julian calendar."""
    a = (14 - month) // 12
    y, m = year + 4800 - a, month + 12 * a - 3
    number = day + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083
    return ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")[number % 7]


def section_6(by_id):
    print("Section 6: contemporary reports")

    def text(name):
        return " ".join((DATA / "old_texts" / name).read_text(encoding="utf-8").split())

    courant = "op den 28sten November jl. des morgens ten half elf ure, te Bima eene hevige aardbeving"
    check("Bima, the sentence in the Javasche Courant", courant in text("javasche_courant_1837-07-12.txt"), True)
    printed = sorted(r["printed"] for r in table("contemporary_reports.csv") if r["entry"] == "1804")
    check("Bima, papers with the report, first and last printing", (len(printed), printed[0], printed[-1]),
          (9, "1837-07-12", "1837-11-04"))
    check("Bima, last printing before the date of the wrong entry", printed[-1] < by_id[1804].on().isoformat(), True)
    check("Jamaica, the sentence in Sloane's letter", "on Sunday the 19th of February" in text("sloane_1694.txt"), True)
    check("Jamaica, weekday of 19 February (Julian) in 1687 and 1688",
          [julian_weekday(year, 2, 19) for year in (1687, 1688)], ["Saturday", "Sunday"])
    check("Rabaul, weekday of 13 December in 1933 and 1934",
          [date(year, 12, 13).strftime("%A") for year in (1933, 1934)], ["Wednesday", "Thursday"])


def section_7(by_id):
    print("Section 7: flags, deaths and magnitudes")
    details = {int(r["id"]): r for r in table("ncei_details.csv")}
    flagged = [i for i in NINE if details[i]["duplicate_flag"] == "true"]
    check("wrong entries with a duplicate flag", flagged, [1989, 3461, 3949])
    check("right entries with a duplicate flag", [i for i in NINE.values() if details[i]["duplicate_flag"] == "true"], [3460, 3914])
    check("wrong entries served as published", sum(details[i]["published"] == "true" for i in NINE), 9)
    check("deaths on the wrong entries, all together", sum(by_id[i].deaths or 0 for i in NINE), 1000)
    check("magnitudes on the wrong entries", sorted(by_id[i].magnitude for i in NINE if by_id[i].magnitude), [5.6, 6.8, 6.9, 7.9])


def main():
    by_id = {e.id: e for e in map(Entry, table("ncei_events.csv"))}
    entries = [e for e in by_id.values() if e.year >= 1000 and e.month and e.day and e.position]
    pairs = pairs_one_year_apart(entries)
    section_1(by_id)
    section_3(by_id, entries, pairs)
    section_4(by_id, entries, pairs)
    section_5()
    section_6(by_id)
    section_7(by_id)
    if failed:
        raise SystemExit(f"{len(failed)} CHECKS FAILED: " + "; ".join(failed))
    print(f"ALL {len(passed)} CHECKS PASSED")


if __name__ == "__main__":
    main()
