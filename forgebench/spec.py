"""SPECIFY stage: turn (family, seed) into a frozen, JSON-serialisable
feature spec. Generation is reproducible from the spec alone."""
import json
import random
from pathlib import Path

from .families import get_family

_REPO_INFO = json.loads(
    (Path(__file__).resolve().parent / "sample_repo.json").read_text())


def starting_commit():
    return _REPO_INFO["commit"]


def draw_spec(family_id, seed):
    family = get_family(family_id)
    rng = random.Random(seed)
    params = family.draw_params(rng)
    return {
        "task_id": "forgebench-%s-s%d" % (family_id, seed),
        "family": family_id,
        "title": family.TITLE,
        "seed": seed,
        "module": family.MODULE,
        "starting_repo": _REPO_INFO["repo"],
        "starting_commit": _REPO_INFO["commit"],
        "params": params,
        "requirements": family.requirements(params),
    }


def spec_to_json(spec):
    return json.dumps(spec, indent=2, sort_keys=True) + "\n"
