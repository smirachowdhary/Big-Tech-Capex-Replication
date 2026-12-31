"""Render a self-contained SVG chart using the ordered quarterly data."""
from html import escape


def draw(series, destination):
    colors = ("#155775", "#E57B32", "#33835A", "#22A4CC")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="548" viewBox="0 0 1120 548" role="img" aria-labelledby="title desc">',
           '<title id="title">Quarterly capital expenditure, 2019 Q1 to 2026 Q3</title>',
           '<desc id="desc">Stacked columns show company-wide spending by Microsoft, Alphabet, Meta and Amazon in nominal US dollars. Shading marks the seven additional quarters.</desc>',
           '<rect width="1120" height="548" fill="#ffffff"/>',
           '<g font-family="Arial, Liberation Sans, sans-serif" fill="#162f42">']

    def label(x, y, content, size=16, bold=400, align="start", color="#19374A"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{bold}" text-anchor="{align}">{escape(content)}</text>')

    def rect(x, y, w, h, fill):
        svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}"/>')

    label(30, 41, "Quarterly capital expenditure", 29, 700)
    label(30, 69, "Company-wide cash purchases of property and equipment, USD billions", 17)
    for x, firm, color in zip((32, 181, 322, 419), next(iter(series.values())), colors):
        rect(x, 92, 14, 14, color)
        label(x+22, 105, firm, 17)
    left, base, step, scale = 72, 451, 32.6, 1.408
    cut = left + 24*step
    rect(cut, 124, 7*step, base-124, "#ECF5F9")
    for tick in range(0, 201, 50):
        y = base - tick*scale
        rect(left, y, 31*step, 1, "#CCD8E0" if tick else "#8197A5")
        label(left-11, y+5, str(tick), 15, 400, "end", "#4C6371")
    label(left, 144, "ORIGINAL PERIOD", 13, 700, "start", "#4C6371")
    label(cut+9, 144, "EXTENSION", 13, 700, "start", "#155775")
    for i, (period, amounts) in enumerate(series.items()):
        x, y = left+(i+0.5)*step, base
        for value, color in zip(amounts.values(), colors):
            h = value/1000*scale
            y -= h
            rect(x-11, y, 22, h, color)
        if i in (0, 23, 30):
            label(x+(8 if i==0 else 0), y-10, f"{sum(amounts.values())/1000:.2f}", 16, 700)
    for year in range(8):
        x = left + (4*year+(1.5 if year==7 else 2))*step
        label(x, 479, str(2019+year), 16, 700, "middle")
    label(30, 525, "Sources: quarterly earnings releases and SEC filings. Each bar represents one calendar quarter. 2026 ends in Q3.", 15, 400, "start", "#435C6C")
    svg.append('</g></svg>')
    destination.parent.mkdir(exist_ok=True)
    destination.write_text("\n".join(svg)+"\n", encoding="utf-8")

