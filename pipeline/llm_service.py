"""
Pipeline Module: LLM Enforcement Dispatch Service
Member 2 — AI Engineer (LLM Enforcement Dispatch)

Integrates Google Gemini API to turn raw pollution data and source attribution into
multilingual city enforcement advisories (English, Hindi, Marathi).
"""

from __future__ import annotations

import os
import json
import logging
from typing import Dict, Any

log = logging.getLogger(__name__)

# Try importing google.generativeai
try:
    import google.generativeai as genai
    HAS_GENAI = True
except ImportError:
    genai = None
    HAS_GENAI = False
    log.warning("[llm_service] google-generativeai package is not installed.")

DEFAULT_MODEL = "gemini-1.5-flash"


def _format_attribution_summary(data: Dict[str, Any]) -> str:
    """Extract and format key attribution metrics into a concise string prompt for Gemini."""
    if not isinstance(data, dict):
        return "Pollution reading recorded."

    trigger = data.get("trigger_station", {})
    if not isinstance(trigger, dict):
        trigger = {}
    
    station_name = trigger.get("name", data.get("station_name", "Unknown Station"))
    reading = trigger.get("reading", {})
    if not isinstance(reading, dict):
        reading = {}

    aqi = reading.get("total_aqi", data.get("aqi", 0.0))
    category = reading.get("aqi_category", "Moderate" if aqi >= 100 else "Satisfactory")
    dominant = reading.get("dominant_pollutant", data.get("dominant_pollutant", "PM2.5"))

    candidates = data.get("ranked_candidates", [])
    top_candidate_str = "None identified"
    if candidates and isinstance(candidates, list) and len(candidates) > 0:
        top = candidates[0]
        if isinstance(top, dict):
            top_name = top.get("name", "Unknown Source")
            top_type = top.get("source_type", top.get("category", "Industrial/Construction"))
            top_dist = top.get("distance_m", 0)
            score_breakdown = top.get("score_breakdown", {})
            score = score_breakdown.get("confidence_score", top.get("confidence", 0.0)) if isinstance(score_breakdown, dict) else 0.0
            top_candidate_str = f"{top_name} ({top_type}, dist: {top_dist:.0f}m, confidence: {score*100:.0f}%)"

    weather = data.get("weather_snapshot", {})
    if not isinstance(weather, dict):
        weather = {}
    wind_spd = weather.get("wind_speed_kmh", 0.0)
    wind_dir = weather.get("wind_direction_deg", 0.0)
    cardinal = weather.get("wind_direction_cardinal", "")

    summary = (
        f"Station Name: {station_name}\n"
        f"AQI Reading: {aqi:.1f} ({category})\n"
        f"Dominant Pollutant: {dominant}\n"
        f"Wind Conditions: {wind_spd} km/h from {wind_dir}° ({cardinal})\n"
        f"Top Attributed Suspect: {top_candidate_str}\n"
    )
    return summary


def generate_dispatch(attribution_json: Dict[str, Any]) -> Dict[str, str]:
    """
    Calls Google Gemini API with the attribution payload to generate 2-sentence enforcement dispatches
    in English ('en'), Hindi ('hi'), and Marathi ('mr').

    Args:
        attribution_json: Full data-contract payload or actionable intelligence dict.

    Returns:
        Dict with keys: 'en', 'hi', 'mr' containing 2-sentence dispatches.
    """
    # Extract fallback advisory from payload if already present, or build standard default
    fallback_advisory: Dict[str, str] = {}
    if isinstance(attribution_json, dict):
        ai = attribution_json.get("actionable_intelligence", {})
        if isinstance(ai, dict) and "localized_advisory" in ai and isinstance(ai["localized_advisory"], dict):
            fallback_advisory = dict(ai["localized_advisory"])

    trigger = attribution_json.get("trigger_station", {}) if isinstance(attribution_json, dict) else {}
    station_name = trigger.get("name", "Shivajinagar") if isinstance(trigger, dict) else "Shivajinagar"
    reading = trigger.get("reading", {}) if isinstance(trigger, dict) else {}
    aqi_val = reading.get("total_aqi", 150.0) if isinstance(reading, dict) else 150.0

    if not fallback_advisory or not all(k in fallback_advisory for k in ["en", "hi", "mr"]):
        fallback_advisory = {
            "en": f"Air quality at {station_name} is currently recorded at AQI {aqi_val:.0f}. Enforcement team dispatched for field verification.",
            "hi": f"{station_name} पर AQI {aqi_val:.0f} दर्ज किया गया है। क्षेत्र सत्यापन के लिए प्रवर्तन दल रवाना।",
            "mr": f"{station_name} येथे AQI {aqi_val:.0f} नोंदवला गेला आहे. क्षेत्र पडताळणीसाठी अंमलबजावणी पथक रवाना.",
        }

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        log.info("[llm_service] GEMINI_API_KEY / GOOGLE_API_KEY not set. Using default localized advisory.")
        return fallback_advisory

    if not HAS_GENAI:
        log.warning("[llm_service] google-generativeai module not available. Using fallback advisory.")
        return fallback_advisory

    try:
        genai.configure(api_key=api_key)
        model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
        model = genai.GenerativeModel(model_name)

        summary_text = _format_attribution_summary(attribution_json)
        prompt = (
            "You are a city enforcement AI. Based on this pollution data, write a 2-sentence dispatch in English, Hindi, and Marathi. "
            "Output ONLY valid JSON with keys: en, hi, mr.\n\n"
            f"Pollution Data:\n{summary_text}"
        )

        try:
            response = model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            raw_text = response.text.strip()
        except Exception as api_err:
            log.debug("[llm_service] Retry generation without response_mime_type: %s", api_err)
            response = model.generate_content(prompt)
            raw_text = response.text.strip()

        # Clean markdown codeblocks if returned
        if raw_text.startswith("```"):
            lines = raw_text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            raw_text = "\n".join(lines).strip()

        parsed = json.loads(raw_text)
        if isinstance(parsed, dict) and "en" in parsed and "hi" in parsed and "mr" in parsed:
            return {
                "en": str(parsed["en"]).strip(),
                "hi": str(parsed["hi"]).strip(),
                "mr": str(parsed["mr"]).strip(),
            }
        else:
            log.warning("[llm_service] Gemini JSON missing required keys (en, hi, mr): %s", parsed)
            return fallback_advisory

    except Exception as exc:
        log.error("[llm_service] Error during Gemini dispatch generation: %s", exc)
        return fallback_advisory
