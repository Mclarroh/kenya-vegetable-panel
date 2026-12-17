# Kenya vegetable markets | Three-round panel analysis

**Larry Onyango · Agricultural economics and quantitative research**
Python · R · Stata · Power BI

How can an interviewer reach every quota while nearly one in six original participants is missing? This case study follows households, last-mile vendors and market intermediaries across 30 fictional markets. It separates changes among returning respondents from changes in the mix of people interviewed.

**Independent, AI-assisted portfolio exercise.** Every interview and result is simulated. The panel sizes reflect a public monitoring brief. No confidential records, client findings or organisational endorsements are involved.

[Indicator matrix](outputs/indicators.csv) · [Analysis plan](docs/methods.md) · [Data dictionary](docs/dictionary.md) · [Power BI guide](powerbi/README.md) · [Attrition diagnostics](outputs/attrition.csv)

## Power BI dashboards

[Households](#households) · [Vendors](#vendors) · [Market intermediaries](#market-intermediaries)

The cards show the second follow-up. The trend charts include replacements, while the paired changes track original respondents. Select any screenshot to enlarge it.

### Households

At the second follow-up, 1,244 of 1,500 original households participated. Among matched households, vegetable consumption rose by 0.35 days per week from baseline.

[![Household retention and vegetable consumption across three rounds](powerbi/screenshots/households.webp)](powerbi/screenshots/households.webp?raw=true)

[![Household purchase frequency, weekly spending and paired changes with 95% confidence intervals](powerbi/screenshots/households-detail.webp)](powerbi/screenshots/households-detail.webp?raw=true)

### Vendors

Weekly sales averaged KES 16,217.74 across all interviews at the second follow-up. The 498 returning vendors recorded an average increase of KES 793.76 from baseline.

[![Vendor retention, sales, number of suppliers and stock loss](powerbi/screenshots/vendors.png)](powerbi/screenshots/vendors.png?raw=true)

### Market intermediaries

Weekly volume peaked at the first follow-up. At the second follow-up, the 49 returning intermediaries handled 58.17 kg more per week on average than at baseline.

[![Intermediary retention, weekly volume, outlets served and delivery delays](powerbi/screenshots/intermediaries.webp)](powerbi/screenshots/intermediaries.webp?raw=true)

## What changed in the simulation?

![Three-wave retention and paired changes by cohort](outputs/overview.png)

| Cohort | Baseline | Original at follow-up 1 | Original at follow-up 2 | Rejoined at follow-up 2 |
|---|---:|---:|---:|---:|
| Consumer households | 1,500 | 1,283 | 1,244 | 175 |
| Last-mile vendors | 600 | 514 | 498 | 67 |
| Facilitators and wholesalers | 60 | 51 | 49 | 6 |
| Total | 2,160 | 1,848 | 1,791 | 248 |

**The final round included 369 replacements.** Among the 1,791 original respondents present, 248 had missed the first follow-up. A complete-case analysis would exclude those returnees. The main estimates retain them by matching each follow-up separately to baseline.

- **Households.** Vegetable consumption rose by 0.35 days per week among matched households (95% interval 0.27 to 0.44). Adjusting for differential response raised the estimate to 0.37. Households missing at the last round started about 0.29 days lower. Prioritise recontact of lower-frequency consumers before interpreting a trend.
- **Vendors.** Weekly sales rose by KES 270 at follow-up 1 (interval −59 to 589) and KES 794 at follow-up 2 (404 to 1,180). The first interval includes zero. Sales are nominal revenue, so check prices and quantities before drawing conclusions about earnings.
- **Intermediaries.** Weekly volume increased by 58 kg (11 to 104) among 49 matched respondents. The interval for change in delivery delay includes zero. Inspect both roles separately before proposing changes to logistics.

The generator deliberately inserts trends and selective nonresponse. There is no comparison arm. These estimates demonstrate monitoring methods and cannot establish programme impact.

## Reproduce

Download the repository ZIP, extract it and run from the directory containing this README. The checked-in data and output files can also be explored directly. Python 3.11–3.13 is recommended.

```sh
python -m pip install -r requirements.txt
python src/panel.py
python src/figure.py
python src/powerbi.py
python -m unittest discover -s tests -v
Rscript src/replicate.R
```

| Tool | Where to start | What to check |
|---|---|---|
| Python | [Generator and estimator](src/panel.py) | Generates interviews, linked CSV, Stata dataset, response cells, diagnostics and intervals |
| R | [Independent replication](src/replicate.R) | Rebuilds matches from raw IDs and checks four fields on all 27 rows |
| Stata | [Replication do-file](src/replicate.do) | Run in a fresh Stata 16+ session from the root with `do src/replicate.do`. Clears current data. Checks panel and survey estimates |
| Power BI | [Open project locally](powerbi/Vegetables.pbip) | Three pages with 12 KPI cards, 12 charts, three tables and 33 DAX measures. Open the extracted project on Windows, then refresh |
| Tests | [Quality checks](tests/test_panel.py) | Rejects duplicate IDs, invalid responses and broken links. Checks replacement exclusion, weights, Stata export and embedded report data |

**Verification as of 17 December 2026.** Python and base R 4.6.0 (webR) executed successfully. The two implementations agreed on retention counts, all-interview means, paired changes and response-adjusted changes within 0.0000001. Stata data round-tripped through pandas. Power BI report JSON passed schema validation. Power BI Desktop screenshots confirmed that the [three redesigned pages](powerbi/README.md#native-power-bi-desktop-verification) rendered with labelled navigation, KPI cards, charts and tables. On the unchanged model, the earlier [DAX verification query](tests/powerbi.dax) passed **99 of 99 checks** across 27 indicator rows. Native execution of the Stata do-file is still pending.

## Explore the files

- [Raw interviews](data/interviews.csv) and [linked analysis file](data/panel.csv) contain 6,480 rows each. The [Stata file](data/panel.dta) carries the same linked data.
- [Retention](outputs/retention.csv) counts people once per cohort per round. The [indicator matrix](outputs/indicators.csv) repeats those counts on three outcome rows. Never sum them across indicators.
- [Response cells](outputs/response_cells.csv) show unweighted response fractions by area and baseline group. [R output](outputs/r_replication.csv) provides the independent check.
- The [portfolio overview](outputs/overview.png) is generated in Python. It is separate from the interactive Power BI report.

The code, design assumptions and fictional outcomes are available for inspection. The repository contains no survey identifiers tied to real people.
