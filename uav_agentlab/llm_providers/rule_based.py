from __future__ import annotations

import json

from uav_agentlab.llm_providers.base import LLMProvider


class RuleBasedProvider(LLMProvider):
    """Fallback planner for deterministic tests when no LLM server is available."""

    def generate_mission_json(self, prompt: str) -> str:
        lowered = prompt.lower()
        if "搜索" in prompt or "search" in lowered:
            mission = {
                "mission_id": "rule_based_area_search",
                "objective": prompt,
                "constraints": {"max_altitude_m": 30, "max_distance_from_home_m": 300, "return_battery_percent": 30, "requires_human_approval": True},
                "steps": [
                    {"type": "TAKEOFF", "altitude_m": 15},
                    {"type": "SEARCH_AREA", "area": {"name": "zone_a", "min_x": 0, "max_x": 80, "min_y": 0, "max_y": 60, "altitude_m": 15, "spacing_m": 20}},
                    {"type": "CAPTURE_IMAGE", "label": "search_summary"},
                    {"type": "RETURN_HOME"},
                    {"type": "LAND"}
                ],
                "objects": [{"name": "smoke_1", "type": "smoke", "position": {"x": 40, "y": 40, "z": 0}, "detection_radius_m": 20}],
                "abort_conditions": ["battery_below_reserve", "geofence_violation", "human_abort"]
            }
        else:
            mission = {
                "mission_id": "rule_based_inspection",
                "objective": prompt,
                "constraints": {"max_altitude_m": 30, "max_distance_from_home_m": 300, "return_battery_percent": 30, "requires_human_approval": True},
                "steps": [
                    {"type": "TAKEOFF", "altitude_m": 10},
                    {"type": "GOTO", "target": {"x": 20, "y": 0, "z": 10}},
                    {"type": "CAPTURE_IMAGE", "label": "point_a"},
                    {"type": "GOTO", "target": {"x": 40, "y": 10, "z": 10}},
                    {"type": "CAPTURE_IMAGE", "label": "point_b"},
                    {"type": "GOTO", "target": {"x": 60, "y": -5, "z": 10}},
                    {"type": "CAPTURE_IMAGE", "label": "point_c"},
                    {"type": "RETURN_HOME"},
                    {"type": "LAND"}
                ],
                "abort_conditions": ["battery_below_reserve", "geofence_violation", "human_abort"]
            }
        return json.dumps(mission, ensure_ascii=False, indent=2)
