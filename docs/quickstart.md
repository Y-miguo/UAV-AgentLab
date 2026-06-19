# Quickstart

## 1. Install

```powershell
cd F:\AI\RGZN\claudecode\paseo实验\UAV-AgentLab
python -m pip install -e ".[dev]"
```

## 2. Run Tests

```powershell
pytest -q
```

Expected result:

```text
11 passed
```

## 3. Start the Dashboard

On Windows, double-click:

```text
启动可视化界面.bat
```

Or run manually:

```powershell
python -m uav_agentlab.cli dashboard --host 127.0.0.1 --port 8765
```

Open:

```text
http://127.0.0.1:8765
```

## 4. Run a Mission

```powershell
python -m uav_agentlab.cli run tasks/inspection/inspection_001.json --plot results/demo.png
```

## 5. Run Replanning

```powershell
python -m uav_agentlab.cli replan tasks/replanning/blocked_goto_001.json --strategy hybrid --model gemma4:12b --plot results/replan.png
```

## 6. Run Paper Experiments

```powershell
python -m uav_agentlab.cli experiment --task-dir tasks --mode standard --output-dir paper\experiments
python -m uav_agentlab.cli ablation --task-dir tasks --output-dir paper\experiments
```
