import sqlite3

import pandas as pd
import pytest

from dbpa import abtest, data, funnel, kpis, voc
from dbpa.__main__ import run


@pytest.fixture(scope="module")
def sessions():
    return data.sessions()


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    return run(tmp_path_factory.mktemp("out"))


def test_data_is_reproducible():
    assert data.sessions(seed=1).equals(data.sessions(seed=1))


def test_funnel_never_grows(sessions):
    f = funnel.funnel(sessions)
    assert f["reached"].is_monotonic_decreasing
    assert f["reached"].iloc[0] == len(sessions)


def test_funnel_finds_planted_problem(results):
    assert results["drop"]["step"] == "id_verification"


def test_two_proportion_known_values():
    r = abtest.two_proportion(100, 1000, 130, 1000)
    assert r["abs_lift"] == pytest.approx(0.03)
    assert r["p_value"] == pytest.approx(0.0357, abs=0.001)
    assert r["ci_low"] < 0.03 < r["ci_high"]


def test_no_difference_is_not_significant():
    assert not abtest.two_proportion(500, 1000, 505, 1000)["significant"]


def test_sample_size_textbook():
    # 10% to 12% at alpha 0.05, power 0.8 needs about 3,840 per arm
    assert abtest.sample_size_per_arm(0.10, 0.20) == pytest.approx(3841, abs=5)


def test_srm_flags_broken_split():
    assert abtest.srm_check(5000, 5000)["ok"]
    assert not abtest.srm_check(5000, 5400)["ok"]


def test_ab_recovers_planted_effect(results):
    p = results["ab"]["primary"]
    assert p["significant"]
    # planted: ID step pass rate 0.60 -> 0.70, so conversion should rise about 1/6
    assert 0.10 < p["rel_lift"] < 0.30
    assert results["ab"]["srm"]["ok"]


def test_adoption_not_overclaimed(results):
    assert not results["ab"]["adoption"]["significant"]


def test_tagger_rules():
    assert voc.tag("Stuck on verifying my identity") == "id_verification"
    assert voc.tag("e-Transfer took two days") == "transfers"
    assert voc.tag("Face ID login stopped working") == "login"
    assert voc.tag("Nothing to see") == "other"


def test_tagger_matches_written_themes():
    tagged = voc.tag_reviews(data.app_reviews())
    assert voc.accuracy(tagged) > 0.95


def test_top_pain_point_is_id(results):
    assert results["pains"].iloc[0]["theme"] == "id_verification"


def test_kpi_periods_add_up(sessions):
    d, w, m = (kpis.report(sessions, f) for f in "DWM")
    assert d["accounts_opened"].sum() == w["accounts_opened"].sum() == m["accounts_opened"].sum() == sessions["account_opened"].sum()
    assert len(w) == 8


def test_post_launch_improves(results):
    pp = results["pre_post"].set_index("kpi")
    assert pp.loc["conversion"].iloc[1] > pp.loc["conversion"].iloc[0]


def test_sql_matches_python(sessions, tmp_path):
    db = tmp_path / "t.db"
    with sqlite3.connect(db) as con:
        sessions.to_sql("sessions", con, index=False)
        q = open("sql/funnel.sql").read()
        sql = pd.read_sql(q, con).set_index("variant")
    exp = sessions[sessions["period"] == "experiment"]
    for v in "AB":
        g = exp[exp["variant"] == v]
        assert sql.loc[v, "opened"] == g["account_opened"].sum()
        assert sql.loc[v, "conversion"] == pytest.approx(g["account_opened"].sum() / (g["step_index"] >= 1).sum(), abs=1e-4)


def test_weekly_sql_matches_python(sessions, tmp_path):
    db = tmp_path / "w.db"
    with sqlite3.connect(db) as con:
        sessions.to_sql("sessions", con, index=False)
        sql = pd.read_sql(open("sql/weekly_kpis.sql").read(), con)
    py = kpis.report(sessions, "W")
    assert list(sql["accounts_opened"]) == [int(x) for x in py["accounts_opened"]]
