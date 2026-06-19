# Demo and Leaderboard Assets

## Demo GIF

The README demo animation is generated from existing dashboard and experiment screenshots.

```powershell
python scripts\make_demo_gif.py
```

Generated files:

- `assets/demo.gif`
- `assets/demo_cover.png`

## Leaderboard

Generate a Markdown and JSON leaderboard from model benchmark and ablation outputs:

```powershell
python -m uav_agentlab.cli leaderboard --experiment-dir paper\experiments --output-dir leaderboard
```

Generated files:

- `leaderboard/leaderboard.md`
- `leaderboard/leaderboard.json`
