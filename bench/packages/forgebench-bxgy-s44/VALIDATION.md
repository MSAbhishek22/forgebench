# Validation evidence — forgebench-bxgy-s44

Generated and validated by ForgeBench. Every number below comes from a real subprocess test run at generation time (Python unittest, fresh copy of the starting repo per run).

- Family: bxgy
- Seed: 44
- Starting repo: CartSathi-core @ 13951fe3275650103e75c29f0a2485676b94a0c7
- Feature module: `cartsathi/bundles.py`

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
| group_size_off_by_one | a group is buy-X plus get-Y units, not buy-X alone | PASS |
| most_expensive_free | the cheapest units are the free ones | PASS |
| offer_on_wrong_category | the offer applies to the named category only | PASS |

**All gates pass: PASS**
