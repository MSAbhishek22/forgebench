# ForgeBench-24 — results

24 packages = 6 families x 4 seeds (11, 22, 33, 44) on CartSathi-core. Every number below is from the actual bench run recorded in `results.json`; each package's own VALIDATION.md carries its per-gate detail.

- Packages passing all four gates: **24 / 24**
- G2 discrimination (untouched repo fails): **24 / 24**
- Regression breaks (G4 failures): **0**
- Mutants killed: **74 / 74 (100.0%)**
- Reproducibility (same seed -> identical tree hash): **24 / 24**

| Family | Packages | All gates pass | Mutants killed |
|---|---|---|---|
| bxgy | 4 | 4 | 12 / 12 |
| discount | 4 | 4 | 14 / 14 |
| expiry | 4 | 4 | 12 / 12 |
| loyalty | 4 | 4 | 12 / 12 |
| shipping | 4 | 4 | 12 / 12 |
| tax | 4 | 4 | 12 / 12 |

Surviving mutants: **none**

Not in this bench (planned, not run): the contestant-LLM anti-shortcut runs from BUILD_PLAN.md section 4 — the LLM proxies were unreachable from the build machine, so no contestant numbers are claimed.
