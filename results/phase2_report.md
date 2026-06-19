# UAV-AgentLab Phase 2 Report

## Benchmark Summary

| Suite | Tasks | Success | Success Rate | Safety Failures | Avg Path Length (m) |
|---|---:|---:|---:|---:|---:|
| all | 31 | 24 | 77.42% | 1 | 315.69 |
| basic | 2 | 2 | 100.00% | 0 | 308.78 |
| inspection | 8 | 8 | 100.00% | 0 | 160.31 |
| search | 8 | 8 | 100.00% | 0 | 453.99 |
| semantic | 6 | 6 | 100.00% | 0 | 699.07 |

## Replanning Summary

Replanning success: **True**. Attempts: #0=False, #1=False, #2=True.

## Generated Artifacts

- `inspection_001_phase2.png`: trajectory plot for an inspection task.
- `blocked_goto_001_replan.png`: trajectory plot after obstacle-aware replanning.
- `inspection_eval.json`, `search_eval.json`, `semantic_eval.json`: benchmark metrics.
- `blocked_goto_001_replan.json`: full replanning trace.
