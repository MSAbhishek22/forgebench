# Validation evidence — forgebench-loyalty-s11

Generated and validated by ForgeBench. Every number below comes from a real subprocess test run at generation time (Python unittest, fresh copy of the starting repo per run).

- Family: loyalty
- Seed: 11
- Starting repo: CartSathi-core @ 13951fe3275650103e75c29f0a2485676b94a0c7
- Feature module: `cartsathi/loyalty.py`

## Four gates

| Gate | Result | Detail |
|---|---|---|
| G1 reference passes feature tests | PASS | 8 tests ran, 0 failures, 0 errors |
| G2 untouched repo fails feature tests | PASS | 1 tests ran, 0 failures, 1 errors |
| G3 mutants killed | PASS | 3 of 3 killed |
| G4 existing suite still passes on reference | PASS | 11 tests ran, 0 failures, 0 errors |

## Mutants (spec-derived breaks of the reference)

| Mutant | Rule it breaks | Killed |
|---|---|---|
| balance_check_dropped | redeeming more than the balance raises ValueError | PASS |
| earn_counts_shipping | points are earned on the subtotal only, not shipping | PASS |
| redemption_cap_removed | the redemption discount is capped at a percent of subtotal | PASS |

**All gates pass: PASS**
