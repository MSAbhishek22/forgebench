# Validation evidence — task-1-option-abbrev

Generated and validated by ForgeBench. Every number below comes from a real pytest subprocess run in a fresh clone of the base repository at the pinned commit (full outputs in `validation/`).

- Base repo: pallets/click @ cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (release 8.5.1)
- fail_to_pass: 5 tests · pass_to_pass: 4 tests

## Four gates

| Gate | Result | Detail |
|---|---|---|
| G1 reference passes feature tests | PASS | 9 passed, 0 failed, 0 errors |
| G2 untouched base fails feature tests | PASS | 5 failed + 0 errors of 5 fail_to_pass; 4 pass_to_pass passed |
| G3 mutants killed | PASS | 3 of 3 killed |
| G4 full upstream suite still passes | PASS | 2434 passed, 0 failed, 0 errors, 24 skipped |

## Mutants (spec-derived breaks of the reference)

| Mutant | Rule it breaks | Killed |
|---|---|---|
| single-match-never-resolves | a unique prefix must resolve to its one matching option | PASS |
| ambiguity-silently-ignored | an ambiguous prefix must error and name the candidates | PASS |
| prefix-direction-reversed | the typed text must be a prefix of the option name, not the reverse | PASS |

**All gates pass: PASS**

Note: Harbor itself is not installed in the build environment, so this is local validation evidence produced by the ForgeBench pipeline in the Harbor package layout — not output of the Harbor runner.
