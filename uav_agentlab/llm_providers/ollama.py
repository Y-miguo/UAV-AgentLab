from __future__ import annotations

import json
import re

from uav_agentlab.llm_providers.base import LLMProvider


class OllamaProvider(LLMProvider):
    def __init__(self, model: str = "gemma3", host: str = "http://localhost:11434", timeout: int = 120) -> None:
        self.model = model
        self.host = host.rstrip("/")
        self.timeout = timeout

    def generate_mission_json(self, prompt: str) -> str:
        import requests
        system_prompt = """
You are a UAV mission planner. Return ONLY valid JSON matching this schema:
{
  "mission_id": "string",
  "objective": "string",
  "home": {"x": 0, "y": 0, "z": 0},
  "constraints": {"max_altitude_m": 30, "max_distance_from_home_m": 300, "return_battery_percent": 30, "requires_human_approval": true},
  "steps": [
    {"type": "TAKEOFF", "altitude_m": 10},
    {"type": "GOTO", "target": {"x": 20, "y": 0, "z": 10}},
    {"type": "CAPTURE_IMAGE", "label": "point_a"},
    {"type": "RETURN_HOME"},
    {"type": "LAND"}
  ],
  "abort_conditions": ["battery_below_reserve", "geofence_violation", "human_abort"]
}
Allowed step types: TAKEOFF, GOTO, SEARCH_AREA, CAPTURE_IMAGE, HOVER, RETURN_HOME, LAND, ABORT.
Never output explanations or markdown.
""".strip()
        response = requests.post(f"{self.host}/api/generate", json={"model": self.model, "prompt": system_prompt + "\n\nMission request:\n" + prompt, "stream": False, "format": "json"}, timeout=self.timeout)
        response.raise_for_status()
        return self._extract_json(response.json().get("response", ""))

    def repair_mission_json(self, mission_json: str, failure_json: str) -> str:
        import requests

        system_prompt = """
You repair UAV mission JSON after a simulation failure. Return ONLY the full repaired mission JSON.
Rules:
- Keep the same schema and allowed actions.
- Do not remove TAKEOFF, RETURN_HOME, LAND, or abort_conditions.
- If failure_reason starts with path_blocked, add safe GOTO detour waypoints around the obstacle before retrying the blocked target.
- Keep altitude within max_altitude_m.
- Do not output markdown or explanations.
""".strip()
        prompt = system_prompt + "\n\nOriginal mission JSON:\n" + mission_json + "\n\nSimulation failure JSON:\n" + failure_json
        response = requests.post(
            f"{self.host}/api/generate",
            json={"model": self.model, "prompt": prompt, "stream": False, "format": "json"},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return self._extract_json(response.json().get("response", ""))

    def _extract_json(self, text: str) -> str:
        try:
            json.loads(text)
            return text
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, flags=re.DOTALL)
            if not match:
                raise
            candidate = match.group(0)
            json.loads(candidate)
            return candidate
