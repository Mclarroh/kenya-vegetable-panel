# Data dictionary

Each row in interviews.csv is a completed interview. The linked file panel.csv and its Stata equivalent add baseline and analysis fields. Counts are integers. Currency is nominal Kenyan shillings. All IDs refer to simulated entities.

| Field | Definition |
|---|---|
| cohort, role | Household, Vendor or Intermediary. Intermediary roles are Facilitator and Wholesaler |
| market, area | Market cluster 1–30. Urban (1–15) or Peri-urban (16–30) |
| wave | 0 baseline, 1 first follow-up, 2 second follow-up |
| slot_id | Original position in the sample, stable across rounds |
| person_id | Interviewed entity ID. Original equals slot_id. Substitutes have an R suffix plus wave |
| replacement, replaces | 1 for a substitute and the missed baseline ID, otherwise 0 and blank |
| design_w | Illustrative relative sampling weight |
| veg_days | Household days eating vegetables in past 7 days, 0–7 |
| purchases | Household vegetable purchase trips in past 7 days |
| spend_kes | Weekly household vegetable expenditure |
| sales_kes | Weekly vendor vegetable revenue before costs |
| sources | Distinct vendor suppliers in last month |
| loss_pct | Vendor share of weekly stock lost, 0–100. Changes in percentage points |
| volume_kg | Kilograms handled by intermediary in last week |
| outlets | Outlets served by intermediary in last week |
| delay_hours | Intermediary delay per delivery, hours |
| retained, returned | Original interviewed this wave, original rejoining in wave 2 after missing wave 1 |
| base_* | Baseline value for the slot. Never attribute to a substitute |
| low_base | Original slot below its cohort median on the primary baseline outcome |
| ipw | Response-adjusted design weight for paired analysis. Zero for substitutes |

## Output tables

| Fields | Meaning |
|---|---|
| metric | One of the nine outcome columns above |
| interviews, retained, replacements, returned | Counts within cohort and round |
| retention | Fraction of baseline units present, 0–1 |
| all_mean | Design-weighted mean including substitutes |
| paired_base, paired_now | Weighted means on the same original respondents |
| change, ci_low, ci_high | Paired difference and 95% stratified market bootstrap limits |
| adjusted, sensitivity | Response-adjusted difference and adjusted minus main difference |
| baseline_gap, standardized_gap | Responders minus absent baseline mean, raw and scaled |
| max_ipw, effective_n | Largest adjusted weight and weight-only effective sample size |
| size, sum, mean | Original slots, retained originals and response fraction per cell |
