# Validation evidence — forgebench-tax-s33

Generated and validated by ForgeBench. Every number below comes from a real subprocess test run at generation time (Python unittest, fresh copy of the starting repo per run).

- Family: tax
- Seed: 33
- Starting repo: CartSathi-core @ 13951fe3275650103e75c29f0a2485676b94a0c7
- Feature module: `cartsathi/taxes.py`

## Four gates

| Gate | Result | Detail |
|---|---|---|
| G1 reference passes feature tests | PASS | 6 tests ran, 0 failures, 0 errors |
| G2 untouched repo fails feature tests | PASS | 1 tests ran, 0 failures, 1 errors |
| G3 mutants killed | PASS | 3 of 3 killed |
| G4 existing suite still passes on reference | PASS | 11 tests ran, 0 failures, 0 errors |

## Mutants (spec-derived breaks of the reference)

| Mutant | Rule it breaks | Killed |
|---|---|---|
| default_rate_ignored | unlisted categories use the default rate | PASS |
| rounding_flipped_to_floor | line tax rounds half-up, not down | PASS |
| category_rate_wrong | each category is taxed at its own rate | PASS |

**All gates pass: PASS**
