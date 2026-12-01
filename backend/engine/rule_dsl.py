"""The decorator that turns a method into a documented knowledge-base rule."""

import functools
from collections.abc import Callable
from typing import Any

import compat  # noqa: F401  (must precede any experta import)
from experta import Rule


def kb_rule(rule_id: str, *patterns: Any, salience: int) -> Callable:
    """Declare an Experta rule that records itself in the reasoning trace.

    ``rule_id`` must match an entry in ``knowledge/data/rule_docs.json``.
    """

    def decorate(function: Callable) -> Rule:
        @functools.wraps(function)
        def wrapper(engine: Any, **bindings: Any) -> Any:
            engine.begin_firing(rule_id, salience)
            return function(engine, **bindings)

        rule = Rule(*patterns, salience=salience)(wrapper)
        rule.rule_id = rule_id
        return rule

    return decorate
