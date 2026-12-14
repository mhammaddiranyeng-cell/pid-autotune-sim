import pytest

from pid_autotune.cli import main
from pid_autotune.plants import PLANTS, make_plant
from pid_autotune.report import ascii_plot, run_autotune, to_markdown


@pytest.fixture(scope="module")
def report():
    return run_autotune(make_plant("tank-level"))


def test_every_rule_evaluated(report):
    rules = {r.gains.rule for r in report.results}
    assert "simc-pi" in rules and "zn-pid" in rules and len(rules) == 7


def test_recommendation_respects_overshoot_limit(report):
    best = report.best
    assert best.settled
    assert best.setpoint.overshoot_pct <= report.max_overshoot
    eligible = [r for r in report.results
                if r.settled and r.setpoint.overshoot_pct <= report.max_overshoot]
    assert best.score == min(r.score for r in eligible)


def test_markdown_report(report):
    md = to_markdown(report, "Tank")
    assert md.startswith("# Tank")
    assert "Ku =" in md and "| Rule |" in md and "⭐" in md and "```" in md


def test_ascii_plot_shape():
    art = ascii_plot([0, 1, 2, 3], [0, 0.5, 1.0, 1.0], setpoint=1.0, width=20, height=6)
    lines = art.splitlines()
    assert len(lines) == 8 and "*" in art and "-" in lines[0]


def test_unknown_plant():
    with pytest.raises(ValueError):
        make_plant("reactor-9000")


@pytest.mark.parametrize("name", sorted(PLANTS))
def test_all_presets_autotune(name):
    rep = run_autotune(make_plant(name))
    assert rep.relay.ku > 0 and rep.relay.pu > 0
    assert any(r.settled for r in rep.results)


def test_cli_writes_report(tmp_path, capsys):
    out = tmp_path / "r.md"
    assert main(["--gain", "1.5", "--tau", "6", "--dead-time", "1", "--out", str(out)]) == 0
    assert "custom plant" in out.read_text(encoding="utf-8")
    assert main(["--list-plants"]) == 0
    assert "heat-exchanger" in capsys.readouterr().out
