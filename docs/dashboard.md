# Dashboard

UAV-AgentLab includes a formal visual dashboard.

## Windows One-Click Start

Double-click:

```text
启动可视化界面.bat
```

## Manual Start

```powershell
python -m uav_agentlab.cli dashboard --host 127.0.0.1 --port 8765
```

Open:

```text
http://127.0.0.1:8765
```

## Dashboard Features

- Left navigation: Lab, Tasks, Leaderboard, Reports.
- Task cards with mission metadata.
- Simulation execution.
- Hybrid replanning.
- Model comparison.
- Event timeline.
- Trajectory plot preview.
- Result gallery.
- Report viewer.

## Screenshot

See:

```text
results/formal_dashboard.png
results/phase5_dashboard.png
```
