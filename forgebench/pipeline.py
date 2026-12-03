"""One-command pipeline: SPECIFY -> IMPLEMENT -> TESTGEN -> VALIDATE
-> PACKAGE for a single (family, seed)."""
from .families import get_family
from .package import tree_hash, write_package
from .spec import draw_spec
from .validate import validate_package


def build_package(family_id, seed, out_root):
    spec = draw_spec(family_id, seed)
    family = get_family(family_id)
    impl_src = family.render_impl(spec["params"])
    tests_src = family.render_tests(spec["params"])
    evidence = validate_package(
        spec, impl_src, tests_src, family.mutant_defs(spec["params"]))
    pkg = write_package(spec, impl_src, tests_src, evidence, out_root)
    return {
        "task_id": spec["task_id"],
        "family": family_id,
        "seed": seed,
        "all_gates_pass": evidence["all_gates_pass"],
        "gates": {k: v["pass"] for k, v in evidence["gates"].items()},
        "mutants_killed": evidence["gates"]["G3_mutants_killed"]["killed"],
        "mutants_total": evidence["gates"]["G3_mutants_killed"]["total"],
        "package_dir": str(pkg),
        "tree_hash": tree_hash(pkg),
    }
