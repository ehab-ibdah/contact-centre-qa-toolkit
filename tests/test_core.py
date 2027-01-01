import pytest
from ccqa import ScorecardItem, qa_score, calibration_agreement, csat, nps, qa_sample_size, erlang_c_agents


def test_qa_score_weighted():
    items = [ScorecardItem("greeting", 20, 1), ScorecardItem("resolution", 80, 0.5)]
    assert qa_score(items) == 60.0


def test_qa_score_critical_failure_zeroes():
    items = [ScorecardItem("compliance", 10, 0, critical=True), ScorecardItem("tone", 90, 1)]
    assert qa_score(items) == 0.0


def test_calibration_agreement():
    assert calibration_agreement([90, 80, 70], [92, 70, 71], tolerance=5) == pytest.approx(66.67)


def test_csat_and_nps():
    assert csat([5, 4, 3, 5]) == 75.0
    assert nps([10, 9, 6, 7]) == 25.0


def test_sample_size_shrinks_with_population():
    assert qa_sample_size(100) < qa_sample_size(100000) <= 385


def test_erlang_c_known_case():
    # 100 calls/hour, 3-minute AHT, 80% in 20s -> commonly cited answer: 8 agents
    assert erlang_c_agents(100, 180, 20, 0.8) == 8


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        csat([9])
    with pytest.raises(ValueError):
        qa_score([])
