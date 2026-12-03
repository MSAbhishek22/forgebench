"""ForgeBench command line.

  python -m forgebench.cli generate --family discount --seed 7
  python -m forgebench.cli generate --all --seeds 11,22,33,44
"""
import argparse
import sys
from pathlib import Path

from .families import FAMILIES
from .llm import generation_mode
from .pipeline import build_package

DEFAULT_OUT = Path(__file__).resolve().parent.parent / "output"


def _run_one(family_id, seed, out_root):
    result = build_package(family_id, seed, out_root)
    g = result["gates"]
    print("%s: gates %s | mutants %d/%d | hash %s"
          % (result["task_id"],
             "ALL PASS" if result["all_gates_pass"] else "FAILED %s" % g,
             result["mutants_killed"], result["mutants_total"],
             result["tree_hash"][:16]))
    return result["all_gates_pass"]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="forgebench")
    sub = parser.add_subparsers(dest="cmd", required=True)
    gen = sub.add_parser("generate", help="generate + validate + package")
    gen.add_argument("--family", choices=sorted(FAMILIES))
    gen.add_argument("--all", action="store_true",
                     help="all families x all seeds")
    gen.add_argument("--seed", type=int, default=7)
    gen.add_argument("--seeds", default="11,22,33,44",
                     help="comma-separated seeds for --all")
    gen.add_argument("--out", default=str(DEFAULT_OUT))
    clk = sub.add_parser(
        "click", help="generate the Innodata deliverable tasks (pallets/click)")
    clk.add_argument("--task", help="task number, slug or task-id")
    clk.add_argument("--all", action="store_true", help="all five tasks")
    clk.add_argument("--out", default=str(DEFAULT_OUT.parent / "deliverables"))
    args = parser.parse_args(argv)

    if args.cmd == "click":
        from .click_pipeline import build_click_package
        from .clicktasks import ALL_TASK_IDS

        keys = ALL_TASK_IDS if args.all else [args.task]
        if not args.all and not args.task:
            parser.error("--task is required unless --all is given")
        ok = True
        for key in keys:
            result = build_click_package(key, Path(args.out))
            g = result["gates"]
            print("%s: gates %s | mutants %d/%d | hash %s"
                  % (result["task_id"],
                     "ALL PASS" if result["all_gates_pass"]
                     else "FAILED %s" % g,
                     result["mutants_killed"], result["mutants_total"],
                     result["tree_hash"][:16]))
            ok = result["all_gates_pass"] and ok
        return 0 if ok else 1

    print("ForgeBench mode: %s" % generation_mode())
    out_root = Path(args.out)
    ok = True
    if args.all:
        seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
        for family_id in sorted(FAMILIES):
            for seed in seeds:
                ok = _run_one(family_id, seed, out_root) and ok
    else:
        if not args.family:
            parser.error("--family is required unless --all is given")
        ok = _run_one(args.family, args.seed, out_root)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
