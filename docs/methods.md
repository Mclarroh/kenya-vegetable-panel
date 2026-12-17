# Statistical analysis plan and field verification notes

## Design

Three waves mean baseline (0), follow-up 1 and follow-up 2. If a project has a prior baseline plus three new monitoring rounds, that requires four waves and a revised analysis. The simulated baseline includes 15 urban and 15 peri-urban markets. Each market has 50 households, 20 vendors, one facilitator and one wholesaler. The 30/30 split is illustrative. Each cohort has its own target population.

A market effect and time-specific market shocks induce correlation. A persistent latent characteristic affects outcomes and response. Follow-ups attempt each baseline slot anew. A missed original is replaced for that round only. A new identity never inherits a predecessor’s outcome history. The data simulate unit nonresponse only. Missing values on unrelated cohort fields are structural.

## Pre-analysis controls

1. Freeze the questionnaire, codebook, sampling frame and baseline tables. For real files verify reference periods, prices, units, eligibility, strata and primary sampling units before analysis.
2. Check a unique person and slot per wave, immutable slot attributes, positive weights and expected market totals. Require replacement links to refer to the absent original. Reject ambiguous or reused identities and refer discrepancies to the collection team.
3. Apply bounds and cohort-specific completeness checks. In real work, keep a separate correction log with issue, evidence, owner, resolution and revision. Do not overwrite original responses.
4. Reproduce baseline results independently. The R script reads interviews.csv and links people by person_id, independently of the Python slot lookup. The supplied Stata script verifies the exported baseline fields before calculating weighted statistics.

## Estimands

For a cohort of N original members, the unweighted retention proportion at t equals the number of originals interviewed at t divided by N. Attrition is one minus retention. The denominator includes those who missed a previous wave. A returnee counts once in retention. Replacements count only in the full interview series.

Market sampling weights 1.2 urban and 0.8 peri-urban illustrate a 60/40 target split against a 50/50 sample. These are invented relative weights. For real data use documented selection probabilities, nonresponse adjustments and calibration totals. No weights are shared between different cohort estimands.

For outcome y and original respondents present at t, estimate

$$
\widehat{D}_t = \frac{\sum_{i \in S_t} w_i(y_{it}-y_{i0})}{\sum_{i \in S_t} w_i}.
$$

The paired baseline varies by follow-up because different people respond. The separate all-interview series includes replacements and uses the slot weight. Its change can reflect different sample composition. The primary outcomes are days of vegetable consumption, nominal sales and weekly volume. Other measures are exploratory. Days of consumption are not a dietary diversity score.

## Uncertainty and selective response

Resample 15 markets with replacement independently per stratum, retaining all observations for each selected market together. Apply the same multiplicity to each participant’s paired observations. Report 2.5th and 97.5th percentiles of 2,000 replicate weighted mean differences (seed 912). Wave zero has a structural difference of zero. These intervals apply to the main paired estimate only. There is no adjustment for multiple comparisons or finite population correction.

For each follow-up, compare design-weighted baseline means among responders and absent originals. Divide their difference by the unweighted baseline sample standard deviation to aid comparison. The sign is retained minus absent. Differences suggest selection but cannot diagnose bias fully.

Within each cohort and wave, group original slots by area and whether the baseline primary outcome was below its cohort median. For response fraction r in each cell, use w/r for interviewed originals and zero for substitutes. Empty response cells stop the analysis. The adjusted estimate assumes that responses are exchangeable within each cell. Selection on unobserved characteristics can remain. Inspect the largest weight and Kish effective n = (sum w)^2 / sum(w^2) using adjusted weights. This diagnostic excludes clustering and is not a survey design effect.

## Interpretation

Compare main and adjusted estimates alongside response rates. Investigate discrepancies with recontact logs and qualitative field notes before recommending changes. A new respondent can inform the current market picture but cannot supply a missing original’s longitudinal change. No seasonality, inflation adjustment or causal counterfactual is modelled.
