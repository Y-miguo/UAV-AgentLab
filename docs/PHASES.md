# UAV-AgentLab Phase Plan

## Phase 1: Pure Python Execution Benchmark

- Mission DSL
- Safety validator
- MockSim simulation
- LLM provider abstraction
- Ollama local-model support
- Benchmark runner
- Trajectory visualization

## Phase 2: PX4 SITL / Gazebo Adapter

- Convert Mission DSL to MAVSDK commands
- Execute missions in PX4 SITL
- Compare MockSim and SITL outcomes

## Phase 3: AirSim / VLM Semantic Tasks

- Add visual scenes
- Add VLM hooks for semantic target detection
- Evaluate semantic navigation and inspection

## Phase 4: ROS2 / Real-Drone Migration

- ROS2 adapter
- MAVSDK real-drone adapter
- Human approval gates
- Emergency stop and manual override policy

## Phase 4A: Lightweight Web Dashboard

- Browser-based task selector.
- Run MockSim missions from the UI.
- Run hybrid replanning from the UI.
- Compare rule-based and Ollama/Gemma planners.
- Preview generated trajectory plots.
- Keep the dashboard dependency-light by using Python standard-library HTTP serving.
