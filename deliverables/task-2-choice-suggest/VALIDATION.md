# Validation evidence — task-2-choice-suggest

Generated and validated by ForgeBench. Every number below comes from a real pytest subprocess run in a fresh clone of the base repository at the pinned commit (full outputs in `validation/`).

- Base repo: pallets/click @ cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (release 8.5.1)
- fail_to_pass: 4 tests · pass_to_pass: 3 tests

## Four gates

| Gate | Result | Detail |
|---|---|---|
| G1 reference passes feature tests | PASS | 7 passed, 0 failed, 0 errors |
| G2 untouched base fails feature tests | PASS | 4 failed + 0 errors of 4 fail_to_pass; 3 pass_to_pass passed |
| G3 mutants killed | PASS | 3 of 3 killed |
| G4 full upstream suite still passes | PASS | 2434 passed, 0 failed, 0 errors, 24 skipped |

## Mutants (spec-derived breaks of the reference)

| Mutant | Rule it breaks | Killed |
|---|---|---|
| cutoff-so-high-nothing-suggests | close (but not identical) values must produce a suggestion | PASS |
| single-suggestion-uses-list-form | one close choice uses the singular 'Did you mean X?' form | PASS |
| suggestions-compared-against-nothing | suggestions must be drawn from the accepted choices | PASS |

**All gates pass: PASS**

Note: Harbor itself is not installed in the build environment, so this is local validation evidence produced by the ForgeBench pipeline in the Harbor package layout — not output of the Harbor runner.
