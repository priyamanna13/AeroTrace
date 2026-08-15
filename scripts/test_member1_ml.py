import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock
import numpy as np
from sklearn.ensemble import IsolationForest

from pipeline.spike_detector import (
    _detect_ml_anomaly,
    evaluate_rules,
    THRESHOLD_TOTAL_AQI,
)


def test_fallback_under_24_hours():
    print("Testing fallback with < 24 hours of data...")
    session = MagicMock()
    # Mock only 10 historical readings
    now = datetime(2026, 6, 25, 12, 0, tzinfo=timezone.utc)
    mock_rows = [
        (now - timedelta(hours=i), 50.0 + (i % 5))
        for i in range(10, 0, -1)
    ]
    session.execute.return_value.all.return_value = mock_rows

    # High AQI >= 150 -> should fallback to threshold trigger
    is_spike, reason = _detect_ml_anomaly(session, "test-station", now, 160.0)
    assert is_spike is True, "Should trigger spike via fallback when AQI >= 150"
    assert "fallback" in reason, f"Reason should mention fallback: {reason}"
    print(f"  [PASS] High AQI fallback triggered: {reason}")

    # Normal AQI < 150 -> should not trigger
    is_spike, reason = _detect_ml_anomaly(session, "test-station", now, 80.0)
    assert is_spike is False, "Should not trigger spike when AQI < 150 under fallback"
    print("  [PASS] Normal AQI fallback did not trigger")


def test_ml_anomaly_detection_with_history():
    print("\nTesting ML anomaly detection with 7 days of historical baseline...")
    session = MagicMock()
    now = datetime(2026, 6, 25, 12, 0, tzinfo=timezone.utc)
    
    # Generate 7 days of normal hourly data around AQI 40-70
    np.random.seed(42)
    mock_rows = []
    for h in range(7 * 24, 0, -1):
        ts = now - timedelta(hours=h)
        # Normal diurnal curve around 50 +/- 15
        base_aqi = 50.0 + 10.0 * np.sin(ts.hour * np.pi / 12) + np.random.normal(0, 3)
        mock_rows.append((ts, base_aqi))

    session.execute.return_value.all.return_value = mock_rows

    # Normal reading at hour 12 (e.g. AQI 55) -> should NOT be an anomaly
    is_spike, reason = _detect_ml_anomaly(session, "test-station", now, 55.0)
    assert is_spike is False, f"Normal AQI 55 should not be an anomaly, got: {reason}"
    print("  [PASS] Normal reading AQI 55 correctly classified as non-anomaly")

    # Extreme spike at hour 12 (e.g. AQI 280) -> MUST be detected as anomaly
    is_spike, reason = _detect_ml_anomaly(session, "test-station", now, 280.0)
    assert is_spike is True, "Spike AQI 280 should be detected as anomaly"
    assert "ml_anomaly" in reason, f"Reason should mention ml_anomaly: {reason}"
    print(f"  [PASS] Extreme spike AQI 280 correctly detected as ML anomaly: {reason}")


def test_evaluate_rules_integration():
    print("\nTesting evaluate_rules with ml_verdict...")
    values = {"pm25": 140.0, "pm10": 300.0, "no2": 40.0, "so2": 20.0, "co": 1.0, "o3": 20.0}
    
    # ML triggered anomaly
    res = evaluate_rules(
        current_aqi=280.0,
        values=values,
        previous_aqi=60.0,
        gap_seconds=3600.0,
        ml_verdict=(True, "ml_anomaly: IsolationForest anomaly detected"),
    )
    assert res.triggered is True
    assert any("ml_anomaly" in r for r in res.reasons)
    print("  [PASS] evaluate_rules integrated ML anomaly reason")


if __name__ == "__main__":
    test_fallback_under_24_hours()
    test_ml_anomaly_detection_with_history()
    test_evaluate_rules_integration()
    print("\nALL MEMBER 1 ML TESTS PASSED SUCCESSFULLY!")
