"""MYCIN-style certainty factors (CF).

A CF is *heuristic support for a conclusion*, not a probability of passing or
failing an interview. All functions are pure.
"""

from dataclasses import dataclass

STRONG_THRESHOLD = 0.7
SUSPECTED_THRESHOLD = 0.4
ACTION_THRESHOLD = SUSPECTED_THRESHOLD  # gaps below this are not acted on

EVIDENCE_CF_ANSWERED = 1.0
EVIDENCE_CF_SELF_RATING = 0.6
EVIDENCE_CF_ASSUMED = 0.5
# 'Not sure' on a diagnostic question signals a gap, but more weakly than
# choosing a wrong answer, so it carries less evidential weight.
EVIDENCE_CF_UNSURE = 0.7

_PRECISION = 4


def _round(value: float) -> float:
    return round(value, _PRECISION)


@dataclass(frozen=True)
class Contribution:
    """One rule's support for a conclusion, with the evidence it used."""

    rule_id: str
    cf: float
    evidence: tuple[str, ...]
    premises: tuple[str, ...]


@dataclass(frozen=True)
class Aggregate:
    """Result of combining all contributions to one conclusion."""

    cf: float
    accepted: tuple[Contribution, ...]
    superseded: tuple[tuple[Contribution, str], ...]


def rule_cf(rule_strength: float, premise_cfs: list[float]) -> float:
    """CF(conclusion) = CF(rule) x min(CF(premises))."""
    weakest = min(premise_cfs) if premise_cfs else 1.0
    return _round(rule_strength * weakest)


def combine(cf1: float, cf2: float) -> float:
    """Combine two independent positive CFs: CF1 + CF2 x (1 - CF1)."""
    return _round(cf1 + cf2 * (1.0 - cf1))


def status(cf: float) -> str:
    if cf >= STRONG_THRESHOLD:
        return "strong"
    if cf >= SUSPECTED_THRESHOLD:
        return "suspected"
    return "insufficient"


_LABELS = {
    "strong": "Strong evidence",
    "suspected": "Suspected",
    "insufficient": "Insufficient evidence",
}


def label(cf: float) -> str:
    return _LABELS[status(cf)]


def aggregate(contributions: list[Contribution]) -> Aggregate:
    """Combine contributions without counting the same evidence twice.

    Contributions are taken strongest first. One that shares an evidence id
    with an already accepted contribution is superseded (the stronger one
    wins); the rest are combined with the MYCIN formula.
    """
    ordered = sorted(contributions, key=lambda c: (-c.cf, c.rule_id))
    accepted: list[Contribution] = []
    superseded: list[tuple[Contribution, str]] = []
    used_evidence: dict[str, str] = {}
    total = 0.0

    for contribution in ordered:
        clash = next(
            (used_evidence[e] for e in contribution.evidence if e in used_evidence),
            None,
        )
        if clash is not None:
            superseded.append((contribution, clash))
            continue
        accepted.append(contribution)
        for item in contribution.evidence:
            used_evidence[item] = contribution.rule_id
        total = combine(total, contribution.cf)

    return Aggregate(
        cf=total,
        accepted=tuple(accepted),
        superseded=tuple(superseded),
    )
