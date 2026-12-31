# Energy Demand in the Age of AI

**Smira Chowdhary** · YEL Winter Cohort 2026 · Track C, Replication Sprint

I replicated [Figure 7](https://www.imf.org/-/media/files/publications/wp/2025/english/wpiea2025081-print-pdf.pdf#page=16) of Bogmans et al. (2025) using public financial statements from Microsoft, Alphabet, Meta and Amazon. I extended the quarterly series through September 2026 and tested how much the result depended on Amazon.

**The fivefold increase held.** Combined quarterly capital expenditure rose from $14.33 billion in Q1 2019 to $72.34 billion in Q4 2024, a factor of 5.05. The replication matches the paper’s broad finding, with some differences in individual quarterly values.

[Excel workbook](data/CapEx_2019Q1_2026Q3.xlsx) · [Quarterly data](results/quarterly_usd_billions.csv) · [Quarterly sources](results/sources.csv) · [Growth calculations](results/jan_sep.csv)

## Figure 7 compared with the replication

| Original · Bogmans et al. (2025), p. 13 | Replication · public financial statements |
|:---:|:---:|
| <img src="figures/imf-figure-7.webp" width="430" alt="IMF Figure 7, quarterly capital expenditures for the four firms from 2019 through 2024"> | <img src="figures/replication.webp" width="350" alt="Excel replication for the same four companies and 24 quarters"> |

Both panels show nominal USD billions. The original chart’s axis ends at $75 billion and the Excel chart’s at $80 billion. Company colors differ between panels. The original figure credits S&P Capital IQ.

## Extension through Q3 2026

<p align="center"><img src="figures/extension.webp" width="549" alt="Excel extension of Figure 7. Spending by the four firms rose to a combined $201.92 billion in Q3 2026."></p>

## Did the acceleration depend on Amazon?

Amazon accounted for **34.84%** of the increase from January–September 2025 to January–September 2026. Its capital spending includes fulfillment and logistics, so I repeated the calculation without Amazon. Growth still accelerated.

| January–September | All four ($ billions) | Year-over-year growth | Excluding Amazon ($ billions) | Year-over-year growth |
|---|---:|---:|---:|---:|
| 2024 | 156.003 | — | 100.838 | — |
| 2025 | 257.419 | 65.01% | 165.122 | 63.75% |
| 2026 | 496.723 | 92.96% | 321.053 | 94.43% |

These growth comparisons use the same nine months because Q4 2026 was unavailable at the time of the study. The [company breakdown](results/jan_sep.csv) reports dollar changes, contributions and growth rates. Amazon recorded the largest dollar increase. Alphabet had the highest percentage growth in 2026.

These companies report spending across their businesses. Removing Amazon tests whether one firm drives the result. It cannot isolate AI investment, measure electricity consumption or verify the paper’s energy price projections.

## Data and method

The workbook contains 124 company-quarter observations across 31 quarters. The first 96 cover the original sample. The extension adds 28.

1. Take the three-month cash flow figure for purchases of property and equipment, called *additions* by Microsoft. Retain Meta’s net figures where reported. Exclude separately reported lease payments and noncash acquisitions.
2. Assign each observation to the calendar quarter in which the reporting period ends. This accounts for Microsoft’s June fiscal year-end. Treat Facebook and Meta as one series.
3. Preserve the reported negative cash flows in USD millions. Multiply each by −1 and divide by 1,000 to plot positive spending in nominal USD billions.
4. Compare the sum of the relevant quarters with the matching SEC reporting period. The [reconciliation](results/reconciliation.csv) reports two differences. Amazon’s quarterly sum exceeded its 2020 filing by $1 million. Meta’s was $1 million below its filing for the first nine months of 2021. The cause is unconfirmed. Both sets of figures are preserved.

The [source index](results/sources.csv) links each observation to the relevant release, SEC cash flow statement and filing. SEC periods can overlap. Use only the `release_usd_millions` column to build the quarterly series.

## Reproduce the results

From the repository root, run the following command with Python 3.9 or newer. The script uses the standard library and runs offline.

```bash
python3 scripts/replicate.py
```

On Windows, use `py scripts/replicate.py`. The script reads the Excel workbook, checks each amount against the saved chart data and rebuilds the four CSV files in [results](results/). It also generates a separate SVG chart locally. The supplied Excel screenshots and original figure remain unchanged.

Growth equals the percentage change in January–September totals from the prior year. Each company’s contribution equals its dollar increase divided by the four companies’ combined dollar increase. Percentage-point changes use unrounded rates.

## References

- Bogmans, C., Gomez-Gonzalez, P., Ganpurev, G., Melina, G., Pescatori, A., & Thube, S. (2025). [*Power Hungry: How AI Will Drive Energy Demand*](https://doi.org/10.5089/9798229007207.001). IMF Working Paper 25/81, Figure 7.
- Soto, P. E., Thieu, M., & Allen, J. S. (2026). [*The AI Buildout and the Economy: Publicly Available Data to Assess AI’s Impact*](https://doi.org/10.17016/2380-7172.4119). Federal Reserve Board, FEDS Notes, Figure 4 and footnote 2.
- [Alphabet](https://abc.xyz/investor/earnings/), [Amazon](https://ir.aboutamazon.com/quarterly-results/default.aspx), [Meta](https://investor.atmeta.com/financials/default.aspx) and [Microsoft](https://www.microsoft.com/en-us/investor/sec-filings) financial disclosures, cross-checked against [SEC EDGAR](https://www.sec.gov/search-filings).

AI assistance was used to compile and check public data, prepare the workbook and code, and edit the write-up.
