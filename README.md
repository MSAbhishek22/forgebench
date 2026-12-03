# ForgeBench

**One repo in, checked coding tasks out.**

ForgeBench is a task factory, built for the Innodata AI Hackathon
(Track 1 — Coding Task Factory). It takes one real repository, pinned at
one commit, and produces feature-development task packages for
evaluating AI coding systems.

Every package has to pass four checks before it ships:

- **G1 — Solvable.** The reference solution passes the new feature tests.
- **G2 — Real.** The untouched repo fails every new feature test, and
  passes every must-keep-passing test.
- **G3 — Tests have teeth.** Deliberately broken versions of the
  solution (mutants, made by breaking one spec rule at a time) fail the
  feature tests.
- **G4 — Nothing broke.** The repo's full existing test suite still
  passes with the solution applied.

Fail any gate and the package does not ship. Each package carries its
own evidence file with the real run numbers.

## Why the tests can be trusted

The tests are written **from the task spec**, and the reference solution
is produced **from the same spec by a separate code path**. Neither reads
the other. If they disagree, the task is wrong and the pipeline stops.
Mutants come from the spec's rules too, so a mutant that survives always
points at a rule no test covers.

## What is in this repo

- `forgebench/` — the pipeline: five stages (SPECIFY → IMPLEMENT →
  TESTGEN → VALIDATE → PACKAGE), the click task definitions
  (`clicktasks/`), the four-gate validator, and the packager.
- `deliverables/` — the five finished task packages for pallets/click,
  plus `VALIDATION_SUMMARY.md`.
- `bench/` — ForgeBench-24, an internal bench on a small sample repo
  (24 packages, all gates, all mutants, reproducibility check).
- `sample_repo/` — CartSathi-core, the small working repo the internal
  bench runs on.
- `tests/` — ForgeBench's own test suite (9 tests).

## Run it

```
# the five deliverable packages (into deliverables/)
python -m forgebench.cli click --all

# one task only
python -m forgebench.cli click --task 3

# ForgeBench's own tests
python -m unittest discover -s tests -t .
```

You need Python 3, git, and pytest (the gates run the target repo's
suite with pytest). The click base repo must be cloned next to this
repo as `click-base`, checked out at the base commit below.

## The deliverable run

- Base repo: **pallets/click**, release 8.5.1, commit
  `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- Upstream suite at that commit: **2,434 passed, 24 skipped, 1 xfailed**
  (pytest 9.2.0) — and the same result after each of the five solutions.
- The five tasks: shortened long options (parser), "did you mean"
  hints for Choice values (types), a new Duration type (types),
  command aliases (core), named help sections (help formatting).
- Mutants: 3 per task, 15 of 15 caught.
- Each package was also re-checked from its packaged files alone, on a
  clean clone: solved clone passes, unsolved clone fails on exactly
  the new tests.

## Tools and models used (declared, as the rules ask)

- The five click task definitions were written by hand and driven
  through the pipeline. **No AI model output is inside any package.**
- The pipeline's optional LLM drafting steps (requirements prose,
  implementation drafts) were not reachable from the build machine, so
  the factory ran in its deterministic mode throughout.
- General coding assistance was used while building the pipeline
  itself; the gate evidence above is from real pytest runs, not from
  any model's say-so.

## Honest limits

- **Harbor is not installed on our machine.** All validation is local
  pipeline validation — real pytest runs with full logs, presented in
  the Harbor v0.25.x package layout (`task.toml`, `instruction.md`,
  `environment/Dockerfile`, `solution/solution.patch`, `tests/test.sh`,
  `fail_to_pass.json`, `pass_to_pass.json`). It is not Harbor runner
  output, and nothing here claims otherwise.
- Python target repos only; one input repo at a time.
- The internal bench (ForgeBench-24) runs on our own small sample
  repo. It proves the pipeline repeats. The click packages are the
  deliverable.
