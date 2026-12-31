"""Rebuild the quarterly series, comparisons and chart from the Excel source.

Run with Python 3.9+ from any directory. No packages or network access required.
All source amounts are signed USD millions. Round only for presentation.
"""
import csv
from datetime import date, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from chart import draw

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "data" / "CapEx_2019Q1_2026Q3.xlsx"
NAMES = ("Microsoft", "Alphabet", "Meta", "Amazon")
PERIODS = [f"{2019 + i//4} Q{1 + i%4}" for i in range(31)]
YEARS = (2024, 2025, 2026)


def read_sheet(book, number):
    """Read cached cell values and the URLs of native links in this workbook."""
    base = "xl/worksheets/"
    xml = ET.fromstring(book.read(f"{base}sheet{number}.xml"))
    strings = ["".join(v.itertext()) for v in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    cells = {}
    for c in xml.findall(".//{*}c"):
        value = c.findtext("{*}v")
        if value is not None:
            cells[c.get("r")] = strings[int(value)] if c.get("t") == "s" else value
    links = {}
    if xml.find("{*}hyperlinks") is not None:
        rels = ET.fromstring(book.read(f"{base}_rels/sheet{number}.xml.rels"))
        urls = {r.get("Id"): r.get("Target") for r in rels}
        key = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        links = {a.get("ref"): urls[a.get(key)] for a in xml.find("{*}hyperlinks")}
    return cells, links


def write_csv(name, header, rows):
    dest = ROOT / "results" / name
    dest.parent.mkdir(exist_ok=True)
    with dest.open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def iso(serial):
    return (date(1899, 12, 30) + timedelta(days=int(serial))).isoformat()


def extract():
    with ZipFile(BOOK) as book:
        chart, _ = read_sheet(book, 1)
        raw, releases = read_sheet(book, 2)
        sec, filings = read_sheet(book, 3)
    sources, series = [], {}
    for i, period in enumerate(PERIODS):
        row = str(i + 7)
        if raw["B" + row] != period:
            raise ValueError("Unexpected quarter: " + period)
        series[period] = {}
        for j, firm in enumerate(NAMES):
            col = "CDEF"[j]
            n = str(i * 4 + j + 7)
            if raw[col + "6"] != firm or sec["B" + n] != firm:
                raise ValueError("Unexpected firm: " + firm)
            signed = int(raw[col + row])
            spend = -signed
            if spend < 0 or abs(float(chart[col + row]) - spend / 1000) > 1e-8:
                raise ValueError(f"Check {period}, {firm} against Chart data")
            series[period][firm] = spend
            sources.append([period, firm, signed, releases["HIJK"[j] + row],
                            iso(sec["C" + n]), iso(sec["D" + n]), int(sec["E" + n]),
                            sec["F" + n], int(sec["G" + n]), sec["J" + n],
                            iso(sec["K" + n]), filings["I" + n], filings["J" + n]])
    write_csv("sources.csv", ["quarter", "company", "release_usd_millions", "release_url",
              "sec_start", "sec_end", "sec_months", "sec_line", "sec_usd_millions",
              "form", "filed", "cash_flow_url", "filing_url"], sources)
    # Only compare SEC periods fully covered by the sample. An earlier start
    # occurs in Microsoft's fiscal year ending June 2019.
    checks = []
    for period, firm, _, _, start, end, months, _, filed, *_ in sources:
        parts = [series[p][firm] for p in PERIODS if start <= quarter_end(p) <= end]
        if months <= 3 or len(parts) * 3 != months:
            continue
        checks.append([firm, start, end, sum(parts), -filed, sum(parts) + filed])
    write_csv("reconciliation.csv", ["company", "start", "end", "quarter_sum_usd_millions",
              "filing_usd_millions", "difference_usd_millions"], checks)
    print(f"{len(sources)} observations verified against workbook. Cumulative differences:")
    for check in checks:
        if check[-1]:
            print(*check)
    return series


def quarter_end(period):
    return period[:4] + ("-03-31", "-06-30", "-09-30", "-12-31")[int(period[-1]) - 1]


def growth(old, new):
    return 100 * (new / old - 1)


def main():
    series = extract()
    rows = []
    for period, firms in series.items():
        values = list(firms.values())
        rows.append([period] + [f"{x/1000:.3f}" for x in values + [sum(values)]])
    write_csv("quarterly_usd_billions.csv", ["quarter", *NAMES, "total"], rows)
    first, last = [sum(series[p].values()) for p in ("2019 Q1", "2024 Q4")]
    print(f"2019 Q1 to 2024 Q4: USD {first/1000:.3f}B to {last/1000:.3f}B, {last/first:.2f}x")

    # Only compare January–September, including in years with Q4 data.
    totals = {f: [sum(series[f"{y} Q{q}"][f] for q in (1, 2, 3)) for y in YEARS]
              for f in NAMES}
    for group, names in [("All four", NAMES), ("Excluding Amazon", NAMES[:3])]:
        totals[group] = [sum(totals[f][i] for f in names) for i in range(3)]
    increase = totals["All four"][2] - totals["All four"][1]
    comparison = []
    for label, (a, b, c) in totals.items():
        g1, g2 = growth(a, b), growth(b, c)
        share = f"{100*(c-b)/increase:.2f}" if label in NAMES else ""
        comparison.append([label, a, b, c, f"{g1:.2f}", f"{g2:.2f}", f"{g2-g1:.2f}", c-b, share])
        print(f"{label}: {g1:.2f}% then {g2:.2f}%, {g2-g1:+.2f} percentage points")
    write_csv("jan_sep.csv", ["series", "2024_usd_millions", "2025_usd_millions",
              "2026_usd_millions", "2025_growth_pct", "2026_growth_pct", "change_pp",
              "2026_increase_usd_millions", "share_of_increase_pct"], comparison)
    draw(series, ROOT / "figures" / "quarterly.svg")


if __name__ == "__main__":
    main()

