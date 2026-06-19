# Contributing to UAV-AgentLab

Thank you for your interest in contributing.

## Development Setup

```powershell
python -m pip install -e ".[dev]"
pytest -q
```

## Contribution Areas

- Mission DSL actions and validators.
- Benchmark tasks and scenario design.
- Replanning strategies.
- Dashboard UI improvements.
- Paper experiment tooling.
- Future simulator adapters: PX4 SITL, Gazebo, AirSim, ROS2, MAVSDK.

## Pull Request Checklist

- Add tests for new behavior.
- Keep core framework independent from ROS or heavy simulator dependencies.
- Do not let LLM outputs execute arbitrary code.
- Preserve safety validation before execution.
- Update docs if user-facing behavior changes.

## Safety Policy

UAV-AgentLab is simulation-first. Real drone adapters must enforce human approval, geofencing, altitude limits, return-home behavior, and manual override.
