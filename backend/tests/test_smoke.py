"""Smoke test: Experta runs on this Python and honours rule salience."""

import compat  # noqa: F401  (must precede experta import)
from experta import Fact, KnowledgeEngine, Rule


class Signal(Fact):
    pass


class SalienceEngine(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.order = []

    @Rule(Signal(go=True), salience=10)
    def low(self):
        self.order.append("low")

    @Rule(Signal(go=True), salience=100)
    def high(self):
        self.order.append("high")

    @Rule(Signal(go=True), salience=50)
    def middle(self):
        self.order.append("middle")


def test_rules_fire_in_salience_order():
    engine = SalienceEngine()
    engine.reset()
    engine.declare(Signal(go=True))
    engine.run()
    assert engine.order == ["high", "middle", "low"]
