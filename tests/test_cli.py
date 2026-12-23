"""medabench command line (backlog Q3)."""
import csv
import os

import pytest

from medaroute import cli, tasksets as ts

pytestmark = pytest.mark.skipif(not os.path.isfile(os.path.join(ts.ROOT, "manifest.json")),
                                reason="task sets v1.0 not built")
EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "benchmark", "examples")


def test_list_and_verify(capsys):
    assert cli.main(["list"]) == 0
    assert "90 task sets" in capsys.readouterr().out
    assert cli.main(["verify"]) == 0
    assert "90 of 90 task sets OK" in capsys.readouterr().out


def test_run_user_router_and_score(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(EXAMPLES)
    out = str(tmp_path / "res.csv")
    cli.main(["run", "--track", "B", "--settings", "hard_worn_b0.30", "--router", "greedy_router:greedy",
              "--name", "Greedy", "--out", out])
    rows = list(csv.DictReader(open(out)))
    assert {r["router"] for r in rows} == {"A*", "Health-aware A*", "Greedy"} and len(rows) == 900
    cli.main(["score", out, "--ref", "Health-aware A*"])
    assert "Greedy" in capsys.readouterr().out
