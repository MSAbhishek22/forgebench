# Validation evidence — forgebench-shipping-s33

Generated and validated by ForgeBench. Every number below comes from a real subprocess test run at generation time (Python unittest, fresh copy of the starting repo per run).

- Family: shipping
- Seed: 33
- Starting repo: CartSathi-core @ 13951fe3275650103e75c29f0a2485676b94a0c7
- Feature module: `cartsathi/shipping_tiers.py`

## Four gates

| Gate | Result | Detail |
|---|---|---|
| G1 reference passes feature tests | PASS | 9 tests ran, 0 failures, 0 errors |
| G2 untouched repo fails feature tests | PASS | 1 tests ran, 0 failures, 1 errors |
| G3 mutants killed | PASS | 3 of 3 killed |
| G4 existing suite still passes on reference | PASS | 11 tests ran, 0 failures, 0 errors |

## Mutants (spec-derived breaks of the reference)

| Mutant | Rule it breaks | Killed |
|---|---|---|
| band_threshold_off_by_one | a band starts at exactly its minimum subtotal | PASS |
| surcharge_dropped | oversize units add a per-unit surcharge | PASS |
| surcharge_wrong_category | the surcharge applies to the named category only | PASS |

**All gates pass: PASS**
