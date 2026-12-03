"""Shared shape for one click task definition (a plain dict)."""


def task(number, slug, title, instruction, edits, test_src,
         fail_to_pass, pass_to_pass, mutants):
    return {
        "number": number,
        "slug": slug,
        "task_id": "task-%d-%s" % (number, slug),
        "title": title,
        "instruction": instruction,
        "edits": edits,
        "test_file": "test_forgebench_%s.py" % slug.replace("-", "_"),
        "test_src": test_src,
        "fail_to_pass": fail_to_pass,
        "pass_to_pass": pass_to_pass,
        "mutants": mutants,
    }
