from uav_agentlab.mission_dsl.schema import Mission


def test_abort_condition_aliases_are_normalized():
    mission = Mission.model_validate({
        "mission_id": "alias_test",
        "objective": "test",
        "steps": [
            {"type": "TAKEOFF", "altitude_m": 10},
            {"type": "RETURN_HOME"},
            {"type": "LAND"},
        ],
        "abort_conditions": ["battery_lower_reserve", "human_alert", "outside_geofence"],
    })
    assert mission.abort_conditions == ["battery_below_reserve", "human_abort", "geofence_violation"]
