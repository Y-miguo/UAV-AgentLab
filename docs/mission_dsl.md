# Mission DSL

UAV-AgentLab uses a restricted JSON Mission DSL so that LLM outputs are inspectable, validated, and executable.

## Mission Fields

- `mission_id`: unique mission name.
- `objective`: natural-language objective.
- `home`: launch position.
- `constraints`: safety constraints.
- `steps`: ordered mission steps.
- `objects`: optional simulated targets.
- `obstacles`: optional blocked areas.
- `abort_conditions`: required abort policies.

## Supported Actions

- `TAKEOFF`
- `GOTO`
- `SEARCH_AREA`
- `CAPTURE_IMAGE`
- `HOVER`
- `RETURN_HOME`
- `LAND`
- `ABORT`

## Example

```json
{
  "mission_id": "inspection_demo",
  "objective": "Inspect three points and return home.",
  "constraints": {
    "max_altitude_m": 30,
    "max_distance_from_home_m": 300,
    "return_battery_percent": 30,
    "requires_human_approval": true
  },
  "steps": [
    {"type": "TAKEOFF", "altitude_m": 10},
    {"type": "GOTO", "target": {"x": 20, "y": 0, "z": 10}},
    {"type": "CAPTURE_IMAGE", "label": "point_a"},
    {"type": "RETURN_HOME"},
    {"type": "LAND"}
  ],
  "abort_conditions": ["battery_below_reserve", "geofence_violation", "human_abort"]
}
```

## LLM Normalization

The parser normalizes common LLM variations:

- `TAKE_PHOTO` → `CAPTURE_IMAGE`
- `MOVE_TO` → `GOTO`
- `RTL` → `RETURN_HOME`
- `battery_lower_reserve` → `battery_below_reserve`
- `human_alert` → `human_abort`
