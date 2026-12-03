# Validation evidence — task-5-help-sections

Generated and validated by ForgeBench. Every number below comes from a real pytest subprocess run in a fresh clone of the base repository at the pinned commit (full outputs in `validation/`).

- Base repo: pallets/click @ cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (release 8.5.1)
- fail_to_pass: 3 tests · pass_to_pass: 2 tests

## Four gates

| Gate | Result | Detail |
|---|---|---|
| G1 reference passes feature tests | PASS | 5 passed, 0 failed, 0 errors |
| G2 untouched base fails feature tests | PASS | 3 failed + 0 errors of 3 fail_to_pass; 2 pass_to_pass passed |
| G3 mutants killed | PASS | 3 of 3 killed |
| G4 full upstream suite still passes | PASS | 2434 passed, 0 failed, 0 errors, 24 skipped |

## Mutants (spec-derived breaks of the reference)

| Mutant | Rule it breaks | Killed |
|---|---|---|
| sections-collapsed-to-default | a command's help_section must decide where it is listed | PASS |
| default-section-sorted-last | the default Commands section must render first | PASS |
| every-section-titled-commands | a named section must be headed by its own name | PASS |

**All gates pass: PASS**

Note: Harbor itself is not installed in the build environment, so this is local validation evidence produced by the ForgeBench pipeline in the Harbor package layout — not output of the Harbor runner.
