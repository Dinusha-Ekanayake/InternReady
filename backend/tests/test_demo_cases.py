"""The six demonstration cases and their expected key outputs (plan section 12)."""

import pytest

from tests.conftest import gap_cfs, plan_ids, result_of, walk


def result(demo_cases, case_id):
    return result_of(demo_cases[case_id]["answers"])


@pytest.mark.parametrize("case_id", ["D1", "D2", "D3", "D4", "D5", "D6"])
def test_every_demo_case_completes_without_further_questions(demo_cases, case_id):
    asked, response = walk(demo_cases[case_id]["answers"])
    assert response["status"] == "complete"
    assert set(asked) == set(demo_cases[case_id]["answers"])


def test_d1_follow_up_confirms_an_oop_gap(demo_cases):
    asked, _ = walk(demo_cases["D1"]["answers"])
    assert asked.index("SE_OOP_2") == asked.index("SE_OOP_1") + 1
    res = result(demo_cases, "D1")
    assert gap_cfs(res) == {"se_oop": pytest.approx(0.75)}
    assert plan_ids(res) == ["revise_oop"]
    assert res["alternative_plans"] == [] and res["assumptions"] == []


def test_d2_several_gaps_become_one_ranked_plan(demo_cases):
    res = result(demo_cases, "D2")
    assert set(gap_cfs(res)) == {
        "se_oop", "coding_practice", "behavioural_prep", "project_explanation", "communication",
    }
    assert gap_cfs(res)["coding_practice"] == pytest.approx(0.904)
    assert plan_ids(res)[0] == "daily_coding_practice"
    priorities = [item["priority"] for item in res["plan"]]
    assert priorities == sorted(priorities, reverse=True)
    assert len(res["plan"]) == 5


def test_d3_evaluation_gap_chains_into_the_project(demo_cases):
    res = result(demo_cases, "D3")
    assert gap_cfs(res)["ml_evaluation"] == pytest.approx(0.75)
    ids = plan_ids(res)
    assert ids == ["revise_ml_evaluation", "review_own_project_evaluation", "project_walkthrough"]
    assert sum(item["hours"] for item in res["plan"]) == pytest.approx(6.5)
    fired = {t["rule_id"] for t in res["trace"]}
    assert {"D-02", "R-01", "R-02", "P-02", "P-03"} <= fired


def test_d4_unknown_format_gives_a_plan_b(demo_cases):
    res = result(demo_cases, "D4")
    assert res["summary"]["format_known"] is False
    assert [a["rule_id"] for a in res["alternative_plans"]] == ["ALT-01"]
    assert len(res["alternative_plans"][0]["scenarios"]) == 2
    assert plan_ids(res) == ["daily_coding_practice"]


def test_d5_asks_assumes_and_ignores(demo_cases):
    res = result(demo_cases, "D5")
    assert [(a["question_id"], a["value"]) for a in res["assumptions"]] == [("E1", "occasional")]
    assert {n["affected_rule"] for n in res["not_considered"]} == {"D-07", "D-07 and D-08", "D-12"}
    assert gap_cfs(res)["coding_practice"] == pytest.approx(0.3)
    assert plan_ids(res) == ["star_stories"]


def test_d5_asks_the_concrete_follow_up_before_assuming(demo_cases):
    asked, _ = walk(demo_cases["D5"]["answers"])
    assert asked[asked.index("E1") + 1] == "E1b"


def test_d6_defers_the_project_and_fits_a_small_budget(demo_cases):
    res = result(demo_cases, "D6")
    assert [d["activity_id"] for d in res["deferred"]] == ["build_small_project"]
    assert plan_ids(res) == ["pick_coursework_project"]
    assert [i["activity_id"] for i in res["extra_time"]] == ["project_walkthrough"]
    assert res["summary"]["total_hours"] == pytest.approx(3.0)
    assert [a["rule_id"] for a in res["alternative_plans"]] == ["ALT-03"]
