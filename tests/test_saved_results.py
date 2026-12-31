"""The plant data cannot be published, so these tests check the README against the saved hold-out results."""
import ast
import re
from collections import Counter
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def holdout_seeds():
    rows = {}
    for path in sorted((ROOT / "extra_checks").glob("results_Z1_seeds_*.txt")):
        for seed, row in re.findall(r"^seed (\d+): (\{.*\})", path.read_text(encoding="utf-8"), re.M):
            assert int(seed) not in rows, f"seed {seed} appears twice"
            rows[int(seed)] = ast.literal_eval(row)
    return rows


def test_readme_quotes_the_holdout_results():
    rows = holdout_seeds()
    assert sorted(rows) == list(range(200, 250))
    total = Counter()
    for row in rows.values():
        total.update({k: v for k, v in row.items() if isinstance(v, int)})
    det = total["det"]
    assert f"| {det} of {50 * 11} steps |" in README
    assert f"| {total['T1']} of {det} ({total['T1'] / det:.1%}) |" in README
    assert f"| {total['pcflow']} of 50 seeds |" in README
    assert f"| **{total['vflow']} of 50 seeds** |" in README
    assert f"| **{total['T3final']} of {det} ({total['T3final'] / det:.1%})**" in README
    assert total["T3final"] == total["T3true"], "README: the same as with the true flowsheet"
    assert f"| {total['extra']} in the 50 runs |" in README
    assert f"onset order alone | {total['ogflow']} of 50 seeds |" in README
    assert f"onset times, no graph | {total['T3onset']} of {det} ({total['T3onset'] / det:.1%}) |" in README
    assert sum(row["T3onset"] > row["T3true"] for row in rows.values()) == 4, "README: 4 of the 50 seeds"


def test_readme_quotes_the_noise_only_check():
    text = (ROOT / "extra_checks" / "results_Z11_noise_only.txt").read_text(encoding="utf-8")
    runs = sum(map(int, re.findall(r"^(\d+) noise-only runs", text, re.M)))
    events = {rows: sum(map(int, re.findall(rf"^{rows} training rows: (\d+) false events", text, re.M))) for rows in (100, 401)}
    assert f"100 rows gave {events[100]} false events in {runs} runs and 401 rows gave {events[401]}" in README
    assert max(map(float, re.findall(r"T2\| = (\S+)", text))) < 1e-13


def test_notebook_is_valid_and_saved_without_errors():
    nb = nbformat.read(ROOT / "NYS_corrected.ipynb", as_version=4)
    nbformat.validate(nb)
    code = [c for c in nb.cells if c.cell_type == "code"]
    assert any(c.outputs for c in code)
    assert not [o for c in code for o in c.outputs if o.output_type == "error"]


def test_scripts_parse():
    for path in (ROOT / "extra_checks").glob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_files_linked_in_the_readme_exist():
    for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", README):
        assert (ROOT / link).exists(), link
