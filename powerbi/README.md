# Interactive Power BI project

Extract the complete repository to a writable directory. On Windows open Vegetables.pbip in Power BI Desktop with Power BI project and enhanced report format support. If prompted, enable those features, restart and reopen. Keep the Report and SemanticModel directories together. Click Refresh to populate the in-memory model, then save a PBIX copy if desired.

## Reading the executive pages

Use **Ctrl + click** on Households, Vendors or Intermediaries in Desktop edit mode. The dark green button marks the current page.

The four cards stay on follow-up 2 when you select a chart point. They show the original respondents retained, their share of the baseline sample, the weighted mean across all interviews and the change from baseline among matched original respondents. The last two cards use different groups, so subtracting the first trend value from the last can give a different result.

The first chart shows retention. Three trend charts show weighted means for all interviews. The bottom table shows original counts, replacements, rejoiners, paired change, interval and adjusted sensitivity estimate for that cohort’s primary outcome. Use a round selection to inspect the table and clear the selection to restore all rounds. Baseline change of zero is by definition.

The Power Query M source embeds outputs/indicators.csv as a UTF-8 base64 snapshot for portability. No local path, gateway or cloud connection is needed. The table has 27 rows at cohort × round × metric grain. DAX measures select one indicator and expect a single round. Totals across rounds intentionally return blank when multiple values occur. These are precomputed statistical estimates. Filtering summary rows cannot recompute standard errors or subgroup estimates.

To update, close Desktop, rerun src/panel.py and src/powerbi.py from the root, reopen and refresh. The generator rewrites project definitions, so save manual changes elsewhere first. If project import is unsupported, import outputs/indicators.csv directly into Desktop with decimal point locale. Filter to exactly one metric and use wave as the axis with all_mean as the value. Compare against outputs/retention.csv and the README.

## Native Power BI Desktop verification

The executive layout uses the same semantic model as the original. After refresh, check that each button opens the intended page and that selecting baseline leaves the four cards unchanged. The expected retained counts are 1,244 households, 498 vendors and 49 intermediaries. Check the labels and table widths at your usual zoom. Native visual verification of the redesign is pending.

On 17 December 2026 the Household, Vendor and Intermediary pages loaded after refresh. The Desktop query returned **PASS** with 27 indicator rows, 99 checks and zero failures for [the tested project](https://github.com/Mclarroh/kenya-vegetable-panel/tree/6c54463e4f7933b0cb7cc9622c6702a775040430).

To reproduce, open DAX query view after refreshing the model. Create a new query, paste the entire [verification query](../tests/powerbi.dax) and select **Run**. The query evaluates 33 measures for each of three rounds against fixed reference values from the original synthetic indicator matrix. A blank result or an absolute difference greater than 0.000001 fails a check. Review the Failed checks column if a measure differs.

The check covers the model values under round filters. It does not test every visual interaction, independently validate the underlying statistical methods or execute Stata. If the data change, investigate differences before revising the reference values.
