"""Mutant generation and application.

Mutants are deterministic, spec-derived breaks of the reference
implementation: each family declares mutants as (marker, old, new)
triples. The marker is a comment tag on exactly one line of the
rendered implementation; the mutant replaces `old` with `new` on that
line only. A mutant that cannot be applied is a factory bug and
raises — it is never silently skipped.
"""


def apply_mutant(impl_src, mutant):
    marker = mutant["marker"]
    old = mutant["old"]
    new = mutant["new"]
    lines = impl_src.split("\n")
    hits = [i for i, line in enumerate(lines) if marker in line]
    if len(hits) != 1:
        raise ValueError(
            "mutant %s: marker %r found on %d lines, expected exactly 1"
            % (mutant["name"], marker, len(hits)))
    i = hits[0]
    if old not in lines[i]:
        raise ValueError(
            "mutant %s: %r not present on marked line: %r"
            % (mutant["name"], old, lines[i]))
    lines[i] = lines[i].replace(old, new, 1)
    out = "\n".join(lines)
    if out == impl_src:
        raise ValueError("mutant %s produced no change" % mutant["name"])
    return out
