"""
Unit Test: LLM Service & Integration Verification
Member 2 — AI Engineer (LLM Enforcement Dispatch)
"""

import os
import sys
import unittest

# Add root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.llm_service import generate_dispatch, _format_attribution_summary


class TestLLMService(unittest.TestCase):
    def setUp(self):
        self.sample_payload = {
            "trigger_station": {
                "name": "Shivajinagar",
                "reading": {
                    "total_aqi": 310.0,
                    "aqi_category": "Severe",
                    "dominant_pollutant": "PM10",
                },
            },
            "weather_snapshot": {
                "wind_speed_kmh": 14.5,
                "wind_direction_deg": 225.0,
                "wind_direction_cardinal": "SW",
            },
            "ranked_candidates": [
                {
                    "name": "Mundhwa Industrial Boiler Block C",
                    "source_type": "Industrial Stack",
                    "distance_m": 1250,
                    "score_breakdown": {"confidence_score": 0.88},
                }
            ],
            "actionable_intelligence": {
                "localized_advisory": {
                    "en": "Fallback EN advisory.",
                    "hi": "Fallback HI advisory.",
                    "mr": "Fallback MR advisory.",
                }
            },
        }

    def test_format_attribution_summary(self):
        summary = _format_attribution_summary(self.sample_payload)
        self.assertIn("Shivajinagar", summary)
        self.assertIn("310.0", summary)
        self.assertIn("PM10", summary)
        self.assertIn("Mundhwa Industrial Boiler Block C", summary)

    def test_generate_dispatch_without_api_key(self):
        # Temporarily unset API keys
        old_gemini_key = os.environ.pop("GEMINI_API_KEY", None)
        old_google_key = os.environ.pop("GOOGLE_API_KEY", None)
        try:
            result = generate_dispatch(self.sample_payload)
            self.assertIsInstance(result, dict)
            self.assertIn("en", result)
            self.assertIn("hi", result)
            self.assertIn("mr", result)
        finally:
            if old_gemini_key is not None:
                os.environ["GEMINI_API_KEY"] = old_gemini_key
            if old_google_key is not None:
                os.environ["GOOGLE_API_KEY"] = old_google_key

    def test_generate_dispatch_fallback_structure(self):
        result = generate_dispatch({})
        self.assertIsInstance(result, dict)
        self.assertIn("en", result)
        self.assertIn("hi", result)
        self.assertIn("mr", result)


if __name__ == "__main__":
    unittest.main()
