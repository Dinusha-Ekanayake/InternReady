import pytest

from engine.certainty import (
    Contribution,
    aggregate,
    combine,
    label,
    rule_cf,
    status,
)


def test_rule_cf_multiplies_by_weakest_premise():
    assert rule_cf(0.8, [1.0, 0.6]) == pytest.approx(0.48)


def test_rule_cf_without_premises_is_rule_cf():
    assert rule_cf(0.7, []) == pytest.approx(0.7)


def test_combine_is_mycin_formula():
    assert combine(0.6, 0.6) == pytest.approx(0.84)


def test_combine_with_zero_leaves_value_unchanged():
    assert combine(0.5, 0.0) == pytest.approx(0.5)


def test_combine_is_commutative():
    assert combine(0.3, 0.7) == pytest.approx(combine(0.7, 0.3))


@pytest.mark.parametrize(
    "cf, expected_status, expected_label",
    [
        (0.85, "strong", "Strong evidence"),
        (0.7, "strong", "Strong evidence"),
        (0.69, "suspected", "Suspected"),
        (0.4, "suspected", "Suspected"),
        (0.39, "insufficient", "Insufficient evidence"),
        (0.0, "insufficient", "Insufficient evidence"),
    ],
)
def test_status_and_label_thresholds(cf, expected_status, expected_label):
    assert status(cf) == expected_status
    assert label(cf) == expected_label


def test_independent_evidence_is_combined():
    a = Contribution("D-05", 0.6, ("E1",), ("E1=none",))
    b = Contribution("D-09", 0.6, ("E5",), ("E5 includes coding",))
    result = aggregate([a, b])
    assert result.cf == pytest.approx(0.84)
    assert [c.rule_id for c in result.accepted] == ["D-05", "D-09"]
    assert result.superseded == ()


def test_overlapping_evidence_is_not_double_counted():
    suspected = Contribution("D-03", 0.5, ("Q1",), ())
    confirmed = Contribution("D-02", 0.85, ("Q1", "Q2"), ())
    result = aggregate([suspected, confirmed])
    assert result.cf == pytest.approx(0.85)
    assert [c.rule_id for c in result.accepted] == ["D-02"]
    assert [(c.rule_id, by) for c, by in result.superseded] == [("D-03", "D-02")]


def test_aggregate_is_order_independent():
    a = Contribution("D-03", 0.5, ("Q1",), ())
    b = Contribution("D-02", 0.85, ("Q1", "Q2"), ())
    c = Contribution("D-05", 0.6, ("E1",), ())
    assert aggregate([a, b, c]).cf == pytest.approx(aggregate([c, b, a]).cf)


def test_aggregate_of_nothing_is_zero():
    result = aggregate([])
    assert result.cf == 0.0
    assert result.accepted == ()


def test_overlap_with_a_third_contribution_combines_the_rest():
    strong = Contribution("D-02", 0.85, ("Q1", "Q2"), ())
    overlapping = Contribution("D-03", 0.5, ("Q1",), ())
    independent = Contribution("D-05", 0.6, ("E1",), ())
    result = aggregate([strong, overlapping, independent])
    assert result.cf == pytest.approx(combine(0.85, 0.6))
