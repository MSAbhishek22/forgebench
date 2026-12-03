# Validation evidence — forgebench-expiry-s33

Generated and validated by ForgeBench. Every number below comes from a real subprocess test run at generation time (Python unittest, fresh copy of the starting repo per run).

- Family: expiry
- Seed: 33
- Starting repo: CartSathi-core @ 13951fe3275650103e75c29f0a2485676b94a0c7
- Feature module: `cartsathi/reservations.py`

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
| expiry_boundary_inclusive | at exactly expires_ts the reservation is already expired | PASS |
| ttl_extended | the hold lasts exactly the stated TTL | PASS |
| expired_checkout_allowed | checkout after expiry raises ReservationExpired | PASS |

**All gates pass: PASS**
