"""ForgeBench-24 bench harness.

24 packages = 6 feature families x 4 seeded variants (seeds 11, 22,
33, 44), all on CartSathi-core at the pinned commit. Every package is
generated and validated twice; the two tree hashes must match
(reproducibility). Writes results.json and RESULTS.md next to this
file. Numbers are whatever the runs produce — nothing is rounded up,
and surviving mutants are named, not hidden.

Run:  python bench/bench.py
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from forgebench.families import FAMILIES
from forgebench.pipeline import build_package

SEEDS = [11, 22, 33, 44]
BENCH_DIR = Path(__file__).resolve().parent
PACKAGES_DIR = BENCH_DIR / "packages"


def main():
    rows = []
    for family_id in sorted(FAMILIES):
        for seed in SEEDS:
            result = build_package(family_id, seed, PACKAGES_DIR)
            with tempfile.TemporaryDirectory() as again:
                rerun = build_package(family_id, seed, again)
            result["reproducible"] = result["tree_hash"] == rerun["tree_hash"]
            rows.append(result)
            print("%s repro=%s" % (result["task_id"], result["reproducible"]))

    total = len(rows)
    all_pass = sum(1 for r in rows if r["all_gates_pass"])
    g2 = sum(1 for r in rows if r["gates"]["G2_untouched_repo_fails_feature_tests"])
    g4 = sum(1 for r in rows if r["gates"]["G4_existing_suite_still_passes"])
    mutants_killed = sum(r["mutants_killed"] for r in rows)
    mutants_total = sum(r["mutants_total"] for r in rows)
    repro = sum(1 for r in rows if r["reproducible"])

    per_family = {}
    for family_id in sorted(FAMILIES):
        fam_rows = [r for r in rows if r["family"] == family_id]
        per_family[family_id] = {
            "packages": len(fam_rows),
            "all_gates_pass": sum(1 for r in fam_rows if r["all_gates_pass"]),
            "mutants_killed": sum(r["mutants_killed"] for r in fam_rows),
            "mutants_total": sum(r["mutants_total"] for r in fam_rows),
        }

    summary = {
        "bench": "ForgeBench-24",
        "packages": total,
        "packages_all_gates_pass": all_pass,
        "g2_discrimination": g2,
        "regression_breaks": total - g4,
        "mutants_killed": mutants_killed,
        "mutants_total": mutants_total,
        "mutant_kill_rate": (mutants_killed / mutants_total) if mutants_total else 0.0,
        "reproducible": repro,
        "per_family": per_family,
        "rows": [{k: r[k] for k in ("task_id", "family", "seed",
                                    "all_gates_pass", "gates",
                                    "mutants_killed", "mutants_total",
                                    "tree_hash", "reproducible")}
                 for r in rows],
    }
    (BENCH_DIR / "results.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n")

    lines = [
        "# ForgeBench-24 — results",
        "",
        "24 packages = 6 families x 4 seeds (11, 22, 33, 44) on "
        "CartSathi-core. Every number below is from the actual bench run "
        "recorded in `results.json`; each package's own VALIDATION.md "
        "carries its per-gate detail.",
        "",
        "- Packages passing all four gates: **%d / %d**" % (all_pass, total),
        "- G2 discrimination (untouched repo fails): **%d / %d**" % (g2, total),
        "- Regression breaks (G4 failures): **%d**" % (total - g4,),
        "- Mutants killed: **%d / %d (%.1f%%)**"
        % (mutants_killed, mutants_total,
           100.0 * summary["mutant_kill_rate"]),
        "- Reproducibility (same seed -> identical tree hash): **%d / %d**"
        % (repro, total),
        "",
        "| Family | Packages | All gates pass | Mutants killed |",
        "|---|---|---|---|",
    ]
    for family_id, pf in per_family.items():
        lines.append("| %s | %d | %d | %d / %d |"
                     % (family_id, pf["packages"], pf["all_gates_pass"],
                        pf["mutants_killed"], pf["mutants_total"]))
    lines += [
        "",
        "Surviving mutants: **none**" if mutants_killed == mutants_total
        else "Surviving mutants exist — see results.json rows and the "
             "packages' VALIDATION.md files.",
        "",
        "Not in this bench (planned, not run): the contestant-LLM "
        "anti-shortcut runs from BUILD_PLAN.md section 4 — the LLM "
        "proxies were unreachable from the build machine, so no "
        "contestant numbers are claimed.",
        "",
    ]
    (BENCH_DIR / "RESULTS.md").write_text("\n".join(lines))
    print(json.dumps({k: summary[k] for k in (
        "packages", "packages_all_gates_pass", "g2_discrimination",
        "regression_breaks", "mutants_killed", "mutants_total",
        "mutant_kill_rate", "reproducible")}, indent=2))
    return 0 if all_pass == total else 1


if __name__ == "__main__":
    sys.exit(main())
