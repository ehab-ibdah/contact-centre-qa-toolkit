"""Core calculations for contact-centre QA and workforce planning.

No third-party dependencies. All functions validate their inputs and raise
ValueError with a plain message instead of returning nonsense numbers.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class ScorecardItem:
    name: str
    weight: float
    score: float  # 0..1
    critical: bool = False


def qa_score(items: list[ScorecardItem]) -> float:
    """Weighted QA score as a percentage (0-100).

    A failed critical item (score 0) caps the result at 0, matching how
    most contact-centre scorecards treat compliance failures.
    """
    _check(bool(items), "scorecard needs at least one item")
    total_weight = sum(i.weight for i in items)
    _check(total_weight > 0, "weights must add up to more than zero")
    for i in items:
        _check(i.weight >= 0, f"weight for {i.name!r} cannot be negative")
        _check(0 <= i.score <= 1, f"score for {i.name!r} must be between 0 and 1")
        if i.critical and i.score == 0:
            return 0.0
    return round(100 * sum(i.weight * i.score for i in items) / total_weight, 2)


def calibration_agreement(rater_a: list[float], rater_b: list[float], tolerance: float = 5.0) -> float:
    """Percentage of paired QA scores that agree within `tolerance` points."""
    _check(len(rater_a) == len(rater_b) and bool(rater_a), "raters need the same non-zero number of scores")
    _check(tolerance >= 0, "tolerance cannot be negative")
    agreed = sum(1 for a, b in zip(rater_a, rater_b) if abs(a - b) <= tolerance)
    return round(100 * agreed / len(rater_a), 2)


def csat(responses: list[int], satisfied_from: int = 4) -> float:
    """CSAT percentage from 1-5 responses; satisfied = score >= satisfied_from."""
    _check(bool(responses), "need at least one response")
    _check(all(1 <= r <= 5 for r in responses), "responses must be between 1 and 5")
    return round(100 * sum(1 for r in responses if r >= satisfied_from) / len(responses), 2)


def nps(responses: list[int]) -> float:
    """Net Promoter Score from 0-10 responses (-100..100)."""
    _check(bool(responses), "need at least one response")
    _check(all(0 <= r <= 10 for r in responses), "responses must be between 0 and 10")
    promoters = sum(1 for r in responses if r >= 9)
    detractors = sum(1 for r in responses if r <= 6)
    return round(100 * (promoters - detractors) / len(responses), 2)


def qa_sample_size(population: int, confidence_z: float = 1.96, margin: float = 0.05, p: float = 0.5) -> int:
    """Sample size for QA monitoring with finite-population correction."""
    _check(population > 0, "population must be positive")
    _check(0 < margin < 1, "margin must be between 0 and 1")
    _check(0 < p < 1, "p must be between 0 and 1")
    n0 = confidence_z**2 * p * (1 - p) / margin**2
    return min(population, math.ceil(n0 / (1 + (n0 - 1) / population)))


def erlang_c_agents(calls_per_hour: float, aht_seconds: float, target_answer_seconds: float = 20,
                    service_level: float = 0.8, max_agents: int = 500) -> int:
    """Agents needed so `service_level` of calls are answered within target.

    Classic Erlang C model: Poisson arrivals, exponential handling times,
    no abandonment. Good for a first staffing estimate, not a roster.
    """
    _check(calls_per_hour > 0 and aht_seconds > 0, "calls and AHT must be positive")
    _check(0 < service_level < 1, "service level must be between 0 and 1")
    traffic = calls_per_hour * aht_seconds / 3600  # Erlangs
    for agents in range(math.floor(traffic) + 1, max_agents + 1):
        if _erlang_c_service_level(traffic, agents, aht_seconds, target_answer_seconds) >= service_level:
            return agents
    raise ValueError("could not reach the service level within max_agents")


def _erlang_c_service_level(traffic: float, agents: int, aht_seconds: float, target_seconds: float) -> float:
    # Probability of waiting (Erlang C), computed iteratively for stability.
    inv_b = 1.0
    for n in range(1, agents + 1):
        inv_b = 1 + inv_b * n / traffic
    erlang_b = 1 / inv_b
    rho = traffic / agents
    p_wait = erlang_b / (1 - rho * (1 - erlang_b))
    return 1 - p_wait * math.exp(-(agents - traffic) * target_seconds / aht_seconds)
