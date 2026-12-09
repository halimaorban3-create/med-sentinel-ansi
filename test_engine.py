from engine import analyze_event

def test_empty_event_is_low():
    result = analyze_event({})
    assert result["risk_score"] == 0
    assert result["level"] == "منخفض"

def test_multiple_signals_raise_score():
    result = analyze_event({
        "unusual_login": True, "external_indicator": True,
        "internal_evidence": True, "source_reliability": "high",
        "multiple_signals": True
    })
    assert result["risk_score"] == 100
    assert result["level"] == "مرتفع"

def test_low_reliability_reduces_score():
    result = analyze_event({"external_indicator": True, "source_reliability": "low"})
    assert result["risk_score"] == 10
