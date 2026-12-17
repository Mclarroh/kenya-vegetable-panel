* Run from repository root. Stata 16+. No user-written packages.
version 16
clear all
set more off
use "data/panel.dta", clear
isid person_id wave
isid slot_id wave
assert _N == 6480
assert retained == (slot_id == person_id)
assert replaces == slot_id if replacement
bysort slot_id (wave): assert wave == _n-1 & _N == 3
bysort cohort wave area low_base: egen double response = mean(retained)
assert response>0
assert abs(ipw - retained*design_w/response)<1e-7
egen strata = group(area)
svyset market [pweight=design_w], strata(strata)
tempfile out
tempname h
postfile `h' str15 cohort int wave str24 metric double (retained all_mean change adjusted) using "`out'", replace
foreach group in Household Vendor Intermediary {
    if "`group'" == "Household" local vars veg_days purchases spend_kes
    if "`group'" == "Vendor" local vars sales_kes sources loss_pct
    if "`group'" == "Intermediary" local vars volume_kg outlets delay_hours
    foreach v of local vars {
        bysort slot_id (wave): assert base_`v' == `v'[1]
        gen double diff = `v' - base_`v' if retained
        forvalues t=0/2 {
            gen byte chosen = cohort=="`group'" & wave==`t' & retained
            quietly count if chosen
            local n = r(N)
            quietly summarize `v' if cohort=="`group'" & wave==`t' [aw=design_w], meanonly
            scalar allavg = r(mean)
            quietly summarize diff if chosen [aw=ipw], meanonly
            scalar adj = r(mean)
            * Retain all markets for survey domain variance, even empty domains.
            gen double y = cond(chosen,diff,0)
            quietly svy, subpop(chosen): mean y
            scalar paired = _b[y]
            post `h' ("`group'") (`t') ("`v'") (`n') (allavg) (paired) (adj)
            drop chosen y
        }
        drop diff
    }
}
postclose `h'
import delimited using "outputs/indicators.csv", clear varnames(1) asdouble
foreach v in retained all_mean change adjusted {
    rename `v' py_`v'
}
merge 1:1 cohort wave metric using "`out'", assert(match) nogen
assert _N==27
foreach v in retained all_mean change adjusted {
    assert abs(`v'-py_`v')<1e-6
}
keep cohort wave metric retained all_mean change adjusted
export delimited using "outputs/stata_replication.csv", replace
display "PASS: 27 rows checked"
