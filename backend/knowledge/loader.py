"""Loads the domain knowledge (JSON frames) that the inference engine reasons over."""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent / "data"


def _read(name: str) -> Any:
    with (DATA_DIR / name).open(encoding="utf-8") as handle:
        return json.load(handle)


@dataclass(frozen=True)
class KnowledgeBase:
    """Read-only view of every knowledge file. Do not mutate."""

    questions: dict[str, dict]
    base_question_ids: tuple[str, ...]
    topics: dict[str, dict]
    areas: dict[str, dict]
    gaps: dict[str, dict]
    activities: dict[str, dict]
    roles: dict[str, dict]
    component_area: dict[str, str]
    format_relevance: dict[str, float]
    rule_docs: dict[str, dict]
    demo_cases: tuple[dict, ...]

    def rule_cf(self, rule_id: str) -> float:
        """The documented strength of a rule (single source of truth)."""
        return float(self.rule_docs[rule_id]["cf"])

    def option_ids(self, question_id: str) -> tuple[str, ...]:
        return tuple(o["id"] for o in self.questions[question_id]["options"])

    def option_label(self, question_id: str, option_id: str) -> str:
        for option in self.questions[question_id]["options"]:
            if option["id"] == option_id:
                return option["label"]
        return option_id

    def option(self, question_id: str, option_id: str) -> dict:
        for option in self.questions[question_id]["options"]:
            if option["id"] == option_id:
                return option
        raise KeyError(f"{question_id} has no option {option_id}")

    def time_status_for(self, days: float) -> str:
        for band in self.questions["C3"]["time_status_bands"]:
            if days <= band["max_days"]:
                return band["status"]
        return self.questions["C3"]["time_status_bands"][-1]["status"]

    def area_in_interview(self, area: str, components: list[str] | None) -> bool:
        """Whether the known interview format covers an area (unknown covers all)."""
        if not components:
            return False
        if "unknown" in components:
            return True
        return area in {self.component_area[c] for c in components}

    def topic_of(self, question_id: str) -> str | None:
        return self.questions[question_id].get("topic")

    def followup_of(self, question_id: str) -> str | None:
        """The follow-up question id for a base diagnostic question."""
        topic = self.topic_of(question_id)
        if topic is None or self.questions[question_id].get("step") != "base":
            return None
        return next(
            q["id"]
            for q in self.questions.values()
            if q.get("topic") == topic and q.get("step") == "followup"
        )


@lru_cache(maxsize=1)
def load_knowledge_base() -> KnowledgeBase:
    question_file = _read("questions.json")
    questions = {q["id"]: q for q in question_file["questions"]}
    base_ids = tuple(q["id"] for q in question_file["questions"] if not q.get("follow_up"))
    gap_file = _read("gaps.json")
    role_file = _read("roles.json")
    return KnowledgeBase(
        questions=questions,
        base_question_ids=base_ids,
        topics=question_file["topics"],
        areas=gap_file["areas"],
        gaps=gap_file["gaps"],
        activities=_read("activities.json")["activities"],
        roles=role_file["roles"],
        component_area=role_file["component_area"],
        format_relevance=role_file["format_relevance"],
        rule_docs={r["id"]: r for r in _read("rule_docs.json")["rules"]},
        demo_cases=tuple(_read("demo_cases.json")["cases"]),
    )
