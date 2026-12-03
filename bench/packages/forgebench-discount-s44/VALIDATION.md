# Validation evidence — forgebench-discount-s44

Generated and validated by ForgeBench. Every number below comes from a real subprocess test run at generation time (Python unittest, fresh copy of the starting repo per run).

- Family: discount
- Seed: 44
- Starting repo: CartSathi-core @ 13951fe3275650103e75c29f0a2485676b94a0c7
- Feature module: `cartsathi/discounts.py`

## Four gates

| Gate | Result | Detail |
|---|---|---|
| G1 reference passes feature tests | PASS | 8 tests ran, 0 failures, 0 errors |
| G2 untouched repo fails feature tests | PASS | 1 tests ran, 0 failures, 1 errors |
| G3 mutants killed | PASS | 4 of 4 killed |
| G4 existing suite still passes on reference | PASS | 11 tests ran, 0 failures, 0 errors |

## Mutants (spec-derived breaks of the reference)

| Mutant | Rule it breaks | Killed |
|---|---|---|
| threshold_off_by_one | code applies at exactly the minimum subtotal | PASS |
| rounding_flipped_to_floor | discount rounds half-up, not down | PASS |
| cap_removed | discount never exceeds the cap | PASS |
| eligibility_dropped | only eligible categories are discounted | PASS |

**All gates pass: PASS**
