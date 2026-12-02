"""Behaviour of the rule base through the consultation entry point."""

import copy
from concurrent.futures import ThreadPoolExecutor

import pytest

from engine.engine import run_consultation
from engine.questions import InvalidAnswer
from tests.conftest import gap_cfs, plan_ids, result_of, walk

BASE = {
    "C1": "se", "C2": ["coding", "technical", "project", "hr"], "C3": 10, "C4": 1.5,
    "E1": "regular", "E2": "yes", "E3": "core", "E4": "confident", "E5": ["none"],
    "E6": "high", "E7": "yes",
    "SE_OOP_1": "b", "SE_DS_1": "c", "SE_CX_1": "c", "BEH_STAR_1": "a",
}


def with_changes(**changes):
    answers = copy.deepcopy(BASE)
    answers.update(changes)
    return answers


# ---- the system leads the consultation -----------------------------------


def test_first_question_is_the_role():
    response = run_consultation({})
    assert response["status"] == "need_input"
    assert response["question"]["id"] == "C1"


def test_questions_follow_context_evidence_diagnostic_order():
    asked, _ = walk(BASE)
    stages = {"C": 0, "E": 1, "S": 2, "B": 2}
    assert [stages[q[0]] for q in asked] == sorted(stages[q[0]] for q in asked)


def test_wrong_answer_triggers_follow_up_immediately():
    answers = {k: v for k, v in BASE.items() if not k.startswith(("SE_", "BEH_"))}
    answers["SE_OOP_1"] = "a"
    response = run_consultation(answers)
    assert response["question"]["id"] == "SE_OOP_2"
    assert response["question"]["is_follow_up"] is True
    assert "CF 0.50" in response["question"]["why_asking"]


def test_correct_answer_asks_no_follow_up():
    asked, _ = walk(BASE)
    assert "SE_OOP_2" not in asked


def test_project_questions_only_asked_when_a_project_exists():
    asked, _ = walk(with_changes(E2="no"))
    assert "E3" not in asked and "E4" not in asked


def test_other_roles_questions_are_ignored():
    answers = with_changes(ML_EVAL_1="b")
    assert result_of(answers) == result_of(BASE)


# ---- uncertainty ------------------------------------------------------------


def test_one_wrong_then_wrong_is_strong_evidence():
    result = result_of(with_changes(SE_OOP_1="a", SE_OOP_2="a"))
    assert gap_cfs(result)["se_oop"] == pytest.approx(0.75)


def test_not_sure_is_weaker_evidence_than_a_wrong_answer():
    wrong = gap_cfs(result_of(with_changes(SE_OOP_1="a", SE_OOP_2="a")))["se_oop"]
    unsure = gap_cfs(result_of(with_changes(SE_OOP_1="unsure", SE_OOP_2="unsure")))["se_oop"]
    assert unsure == pytest.approx(0.525)
    assert unsure < wrong


def test_not_sure_still_triggers_a_follow_up():
    answers = {k: v for k, v in BASE.items() if not k.startswith(("SE_", "BEH_"))}
    answers["SE_OOP_1"] = "unsure"
    assert run_consultation(answers)["question"]["id"] == "SE_OOP_2"


def test_wrong_then_right_gives_weaker_mixed_evidence():
    result = result_of(with_changes(SE_OOP_1="a", SE_OOP_2="c"))
    cf = gap_cfs(result)["se_oop"]
    assert cf == pytest.approx(0.4)
    assert cf < 0.75


def test_followup_evidence_is_not_double_counted():
    result = result_of(with_changes(SE_OOP_1="a", SE_OOP_2="a"))
    gap = next(g for g in result["gaps"] if g["name"] == "se_oop")
    counted = [c["rule_id"] for c in gap["contributions"] if c["counted"]]
    superseded = {c["rule_id"]: c["superseded_by"] for c in gap["contributions"] if not c["counted"]}
    assert counted == ["D-02"]
    assert superseded == {"D-03": "D-02"}


def test_independent_evidence_is_combined():
    result = result_of(with_changes(E1="occasional", E5=["coding"]))
    assert gap_cfs(result)["coding_practice"] == pytest.approx(0.84)


def test_self_rating_is_weaker_than_factual_evidence():
    self_rated = gap_cfs(result_of(with_changes(E4="no")))["project_explanation"]
    factual = gap_cfs(result_of(with_changes(E5=["project"])))["project_explanation"]
    assert self_rated == pytest.approx(0.48)
    assert factual == pytest.approx(0.8)
    assert self_rated < factual


# ---- incomplete information: ask, assume, ignore ---------------------------


def test_skipped_coding_question_is_asked_again_concretely():
    answers = {k: v for k, v in BASE.items() if k in ("C1", "C2", "C3", "C4")}
    answers["E1"] = "skip"
    response = run_consultation(answers)
    assert response["question"]["id"] == "E1b"


def test_follow_up_answer_resolves_the_skipped_question():
    result = result_of(with_changes(E1="skip", E1b="zero"))
    assert result["assumptions"] == []
    assert gap_cfs(result)["coding_practice"] == pytest.approx(0.6)


def test_unanswered_follow_up_leads_to_a_labelled_low_confidence_assumption():
    result = result_of(with_changes(E1="skip", E1b="skip"))
    assumption = result["assumptions"][0]
    assert (assumption["question_id"], assumption["value"], assumption["cf"]) == ("E1", "occasional", 0.5)
    assert gap_cfs(result)["coding_practice"] == pytest.approx(0.3)
    gap = next(g for g in result["gaps"] if g["name"] == "coding_practice")
    assert gap["acted_on"] is False


def test_skipped_answers_are_ignored_and_reported():
    result = result_of(with_changes(E3="skip", E4="skip", E6="skip"))
    affected = {n["affected_rule"] for n in result["not_considered"]}
    assert affected == {"D-07", "D-07 and D-08", "D-12"}
    assert "project_ownership" not in gap_cfs(result)


# ---- recommendations, heuristics and alternatives --------------------------


def test_strong_student_gets_light_revision_not_invented_gaps():
    result = result_of(BASE)
    assert result["gaps"] == []
    assert result["no_major_gaps"] is True
    assert plan_ids(result) == ["light_revision"]


def test_short_time_defers_building_a_new_project():
    result = result_of(with_changes(E2="no", C3=5))
    assert [d["activity_id"] for d in result["deferred"]] == ["build_small_project"]
    assert "build_small_project" not in plan_ids(result)


def test_enough_time_allows_building_a_project():
    result = result_of(with_changes(E2="no", C3=20, C4=5))
    assert result["deferred"] == []
    assert "build_small_project" in plan_ids(result)


def test_unknown_format_offers_alternative_plan_for_each_role():
    se = result_of(with_changes(C2=["unknown"]))
    assert [a["rule_id"] for a in se["alternative_plans"]] == ["ALT-01"]
    aiml_answers = {
        "C1": "aiml", "C2": ["unknown"], "C3": 10, "C4": 1.5, "E1": "regular",
        "E2": "yes", "E3": "core", "E4": "confident", "E5": ["none"], "E6": "high", "E7": "yes",
        "ML_EVAL_1": "a", "ML_OVER_1": "a", "ML_MET_1": "c", "BEH_STAR_1": "a",
    }
    aiml = result_of(aiml_answers)
    assert [a["rule_id"] for a in aiml["alternative_plans"]] == ["ALT-02"]


def test_known_format_has_no_alternative_plan():
    assert result_of(BASE)["alternative_plans"] == []


def test_prerequisites_come_first_in_the_plan():
    answers = {
        "C1": "aiml", "C2": ["technical", "project"], "C3": 10, "C4": 3.5, "E1": "regular",
        "E2": "yes", "E3": "some", "E4": "partly", "E5": ["none"], "E6": "high", "E7": "yes",
        "ML_EVAL_1": "b", "ML_EVAL_2": "c", "ML_OVER_1": "a", "ML_MET_1": "c", "BEH_STAR_1": "a",
    }
    ids = plan_ids(result_of(answers))
    assert ids.index("revise_ml_evaluation") < ids.index("review_own_project_evaluation")
    assert ids.index("revise_ml_evaluation") < ids.index("project_walkthrough")


def test_plan_never_exceeds_the_time_budget():
    result = result_of(with_changes(C3=2, C4=0.5, SE_OOP_1="a", SE_OOP_2="a",
                                    SE_DS_1="a", SE_DS_2="a", E1="none"))
    scheduled = sum(item["hours"] for item in result["plan"])
    assert scheduled <= result["summary"]["total_hours"]
    assert result["extra_time"]


def test_every_recommendation_has_a_why_chain():
    result = result_of(with_changes(SE_OOP_1="a", SE_OOP_2="a"))
    for item in result["plan"]:
        assert item["why"], item["activity_id"]
        assert item["why"][-1]["kind"] == "priority"


# ---- trace -------------------------------------------------------------------


def test_trace_lists_fired_rules_in_salience_order_per_phase():
    trace = result_of(with_changes(SE_OOP_1="a", SE_OOP_2="a"))["trace"]
    assert [t["step"] for t in trace] == list(range(1, len(trace) + 1))
    first_context = [t["rule_id"] for t in trace[:3]]
    assert all(rule.startswith("CTX") for rule in first_context)
    assert trace[0]["salience"] == 100
    saliences = [t["salience"] for t in trace]
    assert saliences.index(80) < saliences.index(50)


# ---- validation --------------------------------------------------------------


@pytest.mark.parametrize(
    "answers",
    [
        {"NOPE": "x"},
        {"C1": "cobol"},
        {"C1": ["se"]},
        {"C2": "coding"},
        {"C2": []},
        {"C2": ["coding", "pizza"]},
        {"C2": ["unknown", "coding"]},
        {"E5": ["none", "coding"]},
        {"C2": ["coding", "coding"]},
        {"C3": "5"},
        {"C3": 0},
        {"C3": 2.5},
        {"C4": 13},
        {"C4": 1.25},
        {"C3": True},
    ],
)
def test_invalid_answers_are_rejected(answers):
    with pytest.raises(InvalidAnswer):
        run_consultation(answers)


def test_concurrent_consultations_do_not_interfere():
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: result_of(with_changes(SE_OOP_1="a", SE_OOP_2="a")), range(8)))
    assert all(r["gaps"] == results[0]["gaps"] for r in results)


# ---- review fixes ---------------------------------------------------------------


def test_testing_work_alone_is_not_an_ownership_gap():
    result = result_of(with_changes(E3="docs_testing", E4="confident"))
    assert "project_ownership" not in gap_cfs(result)


def test_testing_work_that_cannot_be_explained_is_an_ownership_gap():
    result = result_of(with_changes(E3="docs_testing", E4="partly"))
    assert gap_cfs(result)["project_ownership"] == pytest.approx(0.42)


def test_diagnostic_checks_only_cover_areas_in_the_interview():
    asked, _ = walk(with_changes(C2=["project"]))
    assert not [q for q in asked if q.startswith(("SE_", "BEH_"))]


def test_unknown_format_runs_every_diagnostic_check():
    asked, _ = walk(with_changes(C2=["unknown"]))
    assert {"SE_OOP_1", "SE_DS_1", "SE_CX_1", "BEH_STAR_1"} <= set(asked)


def test_area_not_in_the_interview_is_reported_as_such():
    result = result_of(with_changes(C2=["coding"]))
    status = {a["area"]: a["status"] for a in result["area_status"]}
    assert status["behavioural"] == "not_in_interview"
    assert status["coding"] == "no_gap_found"


def test_exact_days_and_hours_set_the_time_budget():
    summary = result_of(with_changes(C3=3, C4=2))["summary"]
    assert (summary["days"], summary["hours_per_day"], summary["total_hours"]) == (3, 2, 6)
    assert summary["time_status"] == "short"


def test_assumption_comes_with_conditional_advice():
    assumption = result_of(with_changes(E1="skip", E1b="skip"))["assumptions"][0]
    assert len(assumption["conditional_advice"]) == 2


def test_very_short_time_offers_a_minimum_plan():
    rules = [a["rule_id"] for a in result_of(with_changes(C3=2))["alternative_plans"]]
    assert rules == ["ALT-03"]


def test_every_recommendation_has_a_reason_and_an_alternative():
    result = result_of(with_changes(SE_OOP_1="a", SE_OOP_2="a", E7="no"))
    for item in result["plan"]:
        assert item["reason"].startswith("Because ")
        assert item["alternative"]
