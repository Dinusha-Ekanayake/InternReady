"""Knowledge-base verification (lecture slide 124): consistency and completeness."""

import inspect
import random

import compat  # noqa: F401
import pytest
from experta import Rule

import knowledge.rules_alternative as rules_alternative
import knowledge.rules_context as rules_context
import knowledge.rules_diagnostic as rules_diagnostic
import knowledge.rules_missing as rules_missing
import knowledge.rules_priority as rules_priority
import knowledge.rules_recommend as rules_recommend
from engine.engine import InternReadyEngine
from tests.conftest import random_consultation, random_result

RULE_MODULES = (
    rules_context, rules_diagnostic, rules_missing,
    rules_recommend, rules_priority, rules_alternative,
)
MODULE_PREFIX = {
    "KB-1 Context": "CTX-", "KB-2 Diagnostic": "D-", "KB-3 Missing information": "MI-",
    "KB-4 Recommendation": "R-", "KB-5 Prioritisation": "P-", "KB-6 Alternatives": "ALT-",
}


@pytest.fixture(scope="module")
def engine_rules(kb):
    engine = InternReadyEngine(kb)
    return {r.rule_id: r for r in engine.get_rules() if isinstance(r, Rule) and hasattr(r, "rule_id")}


# ---- documentation matches the code ----------------------------------------


def test_every_rule_has_a_rule_doc_and_the_reverse(kb, engine_rules):
    assert set(engine_rules) == set(kb.rule_docs)


def test_rule_count_is_in_the_planned_range(engine_rules):
    assert 25 <= len(engine_rules) <= 31


def test_documented_salience_matches_the_rule(kb, engine_rules):
    for rule_id, rule in engine_rules.items():
        assert rule.salience == kb.rule_docs[rule_id]["salience"], rule_id


def test_rule_ids_follow_their_module_prefix(kb):
    for rule_id, doc in kb.rule_docs.items():
        assert rule_id.startswith(MODULE_PREFIX[doc["module"]]), rule_id


def test_every_rule_is_marked_as_a_draft_pending_review(kb):
    for doc in kb.rule_docs.values():
        assert doc["review_status"] == "draft"
        assert doc["source"].startswith("Draft")


def test_every_rule_documents_its_rationale(kb):
    for doc in kb.rule_docs.values():
        assert doc["rationale"], doc["id"]
        expected = "provisional" if doc["cf"] is not None else "not_applicable"
        assert doc["weight_status"] == expected, doc["id"]


def test_every_activity_offers_an_alternative(kb):
    for activity_id, activity in kb.activities.items():
        assert activity["alternative"], activity_id


def test_rule_strengths_are_valid_certainty_factors(kb):
    for doc in kb.rule_docs.values():
        if doc["cf"] is not None:
            assert 0.0 < doc["cf"] <= 1.0, doc["id"]


def test_diagnostic_rules_that_assert_gaps_have_a_strength(kb):
    for rule_id in ("D-02", "D-03", "D-04", *[f"D-{n:02d}" for n in range(5, 14)]):
        assert kb.rule_docs[rule_id]["cf"] is not None


def test_confirmed_rule_is_stronger_than_suspected_than_mixed(kb):
    assert kb.rule_cf("D-02") > kb.rule_cf("D-03") > kb.rule_cf("D-04")


def test_confirmed_rules_fire_before_suspected_rules(kb):
    assert kb.rule_docs["D-02"]["salience"] > kb.rule_docs["D-03"]["salience"]


# ---- completeness ------------------------------------------------------------


def test_every_gap_has_at_least_one_activity(kb):
    addressed = {g for a in kb.activities.values() for g in a["addresses"]}
    assert set(kb.gaps) <= addressed


def test_activity_references_are_valid(kb):
    for activity_id, activity in kb.activities.items():
        assert activity["area"] in kb.areas
        assert activity["est_hours"] > 0
        assert set(activity["addresses"]) <= set(kb.gaps)
        assert set(activity["prerequisite_of"]) <= set(kb.activities), activity_id


def test_gap_references_are_valid(kb):
    for gap in kb.gaps.values():
        assert gap["area"] in kb.areas
        assert gap["practice_questions"]


def test_every_question_is_used_by_a_rule(kb):
    source = "".join(inspect.getsource(module) for module in RULE_MODULES)
    for question_id, question in kb.questions.items():
        if question["kind"] == "mcq":
            assert question["topic"] in kb.topics, question_id
        else:
            assert f'qid="{question_id}"' in source or f'"{question_id}"' in source, question_id


def test_every_mcq_is_well_formed(kb):
    for question in (q for q in kb.questions.values() if q["kind"] == "mcq"):
        ids = [o["id"] for o in question["options"]]
        assert question["correct"] in ids
        assert "unsure" in ids
        assert len(ids) == len(set(ids))
    assert 12 <= sum(1 for q in kb.questions.values() if q["kind"] == "mcq") <= 14


def test_every_base_question_has_one_follow_up_on_the_same_topic(kb):
    for question_id, question in kb.questions.items():
        if question.get("step") == "base":
            follow_up = kb.followup_of(question_id)
            assert kb.questions[follow_up]["role"] == question["role"]


def test_topics_point_at_real_gaps_and_areas(kb):
    for topic in kb.topics.values():
        assert topic["gap"] in kb.gaps
        assert topic["area"] == kb.gaps[topic["gap"]]["area"]


def test_every_role_defines_a_relevance_for_every_area(kb):
    for role in kb.roles.values():
        assert set(role["area_relevance"]) == set(kb.areas)


def test_demo_cases_cover_d1_to_d6(kb):
    assert [c["id"] for c in kb.demo_cases] == ["D1", "D2", "D3", "D4", "D5", "D6"]


# ---- consistency (no contradictory conclusions) ------------------------------


def test_random_step_by_step_consultations_terminate(kb):
    rng = random.Random(7)
    for _ in range(4):
        assert random_consultation(kb, rng)["summary"]


def test_random_consultations_are_internally_consistent(kb):
    rng = random.Random(20261201)
    for _ in range(100):
        result = random_result(kb, rng)
        plan = [i["activity_id"] for i in result["plan"]]
        extra = [i["activity_id"] for i in result["extra_time"]]
        deferred = [d["activity_id"] for d in result["deferred"]]

        assert len(set(plan)) == len(plan)
        assert not set(plan) & set(deferred)
        assert not set(plan) & set(extra)
        assert sum(i["hours"] for i in result["plan"]) <= result["summary"]["total_hours"] + 1e-9
        assert plan or extra or deferred
        for gap in result["gaps"]:
            assert 0.0 < gap["cf"] <= 1.0
            counted = [c for c in gap["contributions"] if c["counted"]]
            evidence = [e for c in counted for e in c["evidence"]]
            assert len(evidence) == len(set(evidence)), "evidence was double counted"
        _assert_prerequisites_respected(kb, plan)
        for row in result["schedule"]:
            assert row["hours"] <= result["summary"]["hours_per_day"] + 1e-9


def _assert_prerequisites_respected(kb, plan):
    for first in plan:
        for second in kb.activities[first]["prerequisite_of"]:
            if second in plan:
                assert plan.index(first) < plan.index(second), (first, second)
