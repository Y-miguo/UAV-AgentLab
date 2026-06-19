# UAV-AgentLab: An Execution-Centered Benchmark and Simulation Framework for LLM-based UAV Mission Agents

## Abstract

Large language models (LLMs) are increasingly used as high-level planners for embodied agents. However, applying LLMs to unmanned aerial vehicle (UAV) missions raises unique safety, reproducibility, and evaluation challenges. Directly mapping natural-language instructions to flight actions is risky because model outputs can be malformed, incomplete, or unsafe. This paper presents **UAV-AgentLab**, an execution-centered benchmark and simulation framework for LLM-based UAV mission agents. UAV-AgentLab introduces a structured UAV Mission DSL, a safety validator, a lightweight cross-platform simulator, failure-aware replanning, local model integration through Ollama, and a visual dashboard for experiment inspection. Unlike question-answering UAV benchmarks, UAV-AgentLab evaluates whether generated plans can actually be validated, simulated, logged, repaired, and scored. We provide benchmark tasks covering waypoint inspection, area search, semantic search, safety validation, and obstacle-triggered replanning. Experiments show that standard execution succeeds on inspection, search, and semantic tasks, while blocked-path tasks require replanning. Rule-based and hybrid replanning recover most blocked missions, demonstrating the value of feedback-driven execution. UAV-AgentLab is designed as an open-source foundation for reproducible UAV agent research and future integration with PX4, Gazebo, AirSim, ROS2, and real-drone adapters.

**Keywords:** UAV agents, large language models, mission planning, safety validation, benchmark, simulation, replanning

## 1. Introduction

Large language models have shown strong ability to interpret natural-language instructions, decompose goals, and generate structured plans. These capabilities make LLMs attractive for robotic and UAV mission planning. A user may want to describe a mission such as: "Inspect three construction sites, capture images, avoid restricted areas, and return home." A high-level planning model can translate this instruction into steps such as takeoff, fly to targets, capture images, return home, and land.

However, UAVs differ from many embodied agents because unsafe actions can cause physical damage, privacy violations, or regulatory risks. Therefore, an LLM should not directly control motors, low-level attitude commands, or unverified flight actions. Instead, LLMs should operate at the semantic mission layer, where outputs can be constrained, validated, simulated, and rejected before execution.

Existing work on UAVs and LLMs includes natural-language control demos, vision-language navigation benchmarks, UAV reasoning datasets, and foundation-model-assisted path planning. These works are valuable but often emphasize either model reasoning, a single agent demo, or a specific navigation task. There remains a need for an execution-centered framework where different planners can produce UAV mission plans, the plans can be checked against safety constraints, executed in simulation, repaired after failures, and compared using reproducible metrics.

This paper presents UAV-AgentLab, a lightweight open-source framework for this purpose. The current implementation is intentionally simulation-first and cross-platform. It uses a pure Python MockSim backend for fast iteration, supports local models such as Gemma through Ollama, and provides a Windows-friendly dashboard for non-expert users. The framework is designed to later support PX4 SITL, Gazebo, AirSim, ROS2, MAVSDK, and real-drone deployment.

## 2. Contributions

This work makes four main contributions.

1. **A structured UAV Mission DSL.** We define an intermediate mission representation that constrains LLM outputs to verifiable actions such as TAKEOFF, GOTO, SEARCH_AREA, CAPTURE_IMAGE, RETURN_HOME, LAND, and ABORT.

2. **A safety-constrained execution pipeline.** UAV-AgentLab validates mission plans using altitude limits, geofence constraints, distance limits, return-home requirements, landing requirements, and abort-condition checks before simulation.

3. **An execution-centered benchmark and replanning framework.** Instead of evaluating only text answers, UAV-AgentLab executes missions in MockSim, records telemetry, detects failures such as blocked paths, and supports rule-based and hybrid LLM-assisted replanning.

4. **A reproducible open-source experiment platform.** The system includes CLI tools, benchmark tasks, automatic CSV/JSON reporting, paper-ready figures, and a visual dashboard for task execution, model comparison, and result inspection.

## 3. Related Work

### 3.1 LLMs for Robotic Planning

LLMs have been used to translate natural-language instructions into robot actions, code, behavior trees, and task plans. These approaches are promising but require grounding, validation, and feedback loops when deployed in physical or simulated environments. For UAVs, this problem is more safety-critical because flight actions must respect constraints and operational boundaries.

### 3.2 UAV Vision-Language and Reasoning Benchmarks

Recent UAV benchmarks evaluate visual question answering, vision-language navigation, low-altitude scene understanding, and UAV decision reasoning. Such benchmarks help measure model perception and reasoning capability. UAV-AgentLab complements these efforts by focusing on executable mission plans, safety validation, telemetry logs, and simulation outcomes.

### 3.3 UAV Mission Planning and Replanning

Traditional UAV planning methods use waypoint planning, graph search, sampling-based planning, coverage planning, and model predictive control. LLMs should not replace these low-level methods directly. Instead, UAV-AgentLab treats LLMs as high-level mission planners and uses deterministic validators and simulators to constrain execution.

## 4. System Overview

UAV-AgentLab follows a simulation-first architecture:

```text
Natural-language mission
→ LLM or rule-based planner
→ Mission DSL
→ Safety validator
→ MockSim execution
→ Telemetry and event logs
→ Failure feedback
→ Replanning
→ Metrics, figures, and dashboard
```

The LLM does not directly control motors or attitude commands. It generates mission-level plans. The runtime validates and interprets these plans using a deterministic simulator. This design makes model behavior inspectable, reproducible, and safer than direct control.

## 5. UAV Mission DSL

The Mission DSL is a JSON-compatible representation. A mission contains a mission identifier, objective, home position, constraints, ordered steps, optional simulated objects, optional obstacles, and abort conditions.

Supported primitive actions include:

- TAKEOFF
- GOTO
- SEARCH_AREA
- CAPTURE_IMAGE
- HOVER
- RETURN_HOME
- LAND
- ABORT

The DSL intentionally restricts the action space. This prevents arbitrary code execution and makes validation possible. The implementation also normalizes common LLM output variations, such as converting TAKE_PHOTO to CAPTURE_IMAGE and RTL to RETURN_HOME.

## 6. Safety Validation

The safety validator checks each mission before execution. Current checks include:

- empty mission rejection;
- missing RETURN_HOME;
- missing LAND;
- missing abort conditions;
- altitude limit violations;
- max-distance violations;
- geofence violations;
- low battery reserve policy.

This safety layer is independent of the LLM. Even if the model produces unsafe or malformed output, the system can reject or repair the plan before simulation.

## 7. Simulation and Replanning

### 7.1 MockSim

MockSim is a lightweight deterministic simulator designed for benchmark execution and continuous testing. It simulates UAV position, altitude, flight time, path length, battery usage, object detection, obstacles, blocked paths, return-home behavior, landing, and event logs.

### 7.2 Failure Feedback

When execution fails, MockSim returns structured feedback, including failure reason, failed step index, current position, telemetry events, and partial path. For example, a mission may fail with `path_blocked:crane_1` if a direct GOTO segment intersects a simulated obstacle.

### 7.3 Replanning Strategies

UAV-AgentLab supports multiple replanning strategies:

- **standard:** execute once without repair;
- **unsafe:** execute without safety rejection for ablation;
- **replan_rule:** use deterministic detour insertion;
- **replan_hybrid:** try LLM repair and fall back to rule-based repair if needed.

This enables ablation experiments that measure the contribution of safety validation and replanning.

## 8. Benchmark Tasks

The current benchmark contains 31 tasks across five groups:

- basic tasks;
- waypoint inspection;
- area search;
- semantic target search;
- obstacle and safety replanning tasks.

Each task is a JSON mission with structured constraints, steps, and optional objects or obstacles. The benchmark is intentionally lightweight so it can run on Windows, Linux, and macOS without requiring ROS or PX4.

## 9. Experiments

### 9.1 Metrics

We report the following metrics:

- task count;
- mission success rate;
- safety-valid rate;
- average path length;
- average flight time;
- average replanning attempts.

### 9.2 Standard Execution

Standard execution evaluates each task without replanning. Inspection, search, and semantic tasks succeed under the default pipeline. Replanning tasks intentionally fail in standard mode because obstacles block direct paths.

The standard experiment outputs are saved in:

- `paper/experiments/suite_standard.csv`
- `paper/experiments/suite_standard.json`
- `paper/experiments/suite_standard_success_rate.png`
- `paper/experiments/suite_standard_path_length.png`

### 9.3 Ablation Study

The ablation experiment compares standard execution, unsafe execution, rule-based replanning, and hybrid replanning. The key observation is that blocked-path missions cannot be solved by standard execution, while replanning recovers most blocked cases. The remaining failure is an intentionally unsafe validation case, which should remain rejected.

The ablation outputs are saved in:

- `paper/experiments/ablation.csv`
- `paper/experiments/ablation.json`
- `paper/experiments/ablation_success_rate.png`
- `paper/experiments/ablation_path_length.png`

## 10. Dashboard and Usability

UAV-AgentLab includes a Windows-friendly dashboard. Users can double-click `启动可视化界面.bat` to launch the system. The dashboard provides task cards, simulation controls, hybrid replanning controls, model comparison, event timelines, trajectory plots, result galleries, and experiment reports. This makes the framework usable by researchers who are not familiar with ROS or command-line UAV tools.

## 11. Discussion

UAV-AgentLab demonstrates that LLM-based UAV mission planning should be treated as a constrained execution problem rather than a direct-control problem. The framework separates high-level reasoning from safety validation and execution. The current MockSim backend is intentionally simple, but it enables fast iteration, reproducible tests, and paper-oriented experiments.

Limitations remain. The current simulator does not model realistic dynamics, wind, sensing uncertainty, or collision geometry in detail. The semantic tasks use simulated target objects rather than real perception models. The hybrid LLM replanning uses local Ollama models but still requires stronger schema repair and model-specific prompting for robust large-scale evaluation.

## 12. Future Work

Future work will extend UAV-AgentLab in four directions:

1. integrate PX4 SITL and Gazebo for more realistic flight simulation;
2. integrate AirSim and vision-language models for visual semantic navigation;
3. expand the benchmark to 100+ standardized tasks;
4. add real-drone adapters through MAVSDK or ROS2 with strict safety gates.

## 13. Conclusion

This paper presented UAV-AgentLab, an execution-centered benchmark and simulation framework for LLM-based UAV mission agents. The framework introduces a Mission DSL, safety validator, MockSim execution backend, failure-aware replanning, local model integration, paper experiment tooling, and a visual dashboard. UAV-AgentLab provides a practical foundation for reproducible research on safe, inspectable, and executable UAV mission planning with large language models.
