# UAV-AgentLab Phase 5 Paper Experiment Report

## What Phase 5 Adds

Phase 5 turns the runnable prototype into a paper-oriented experiment framework.

Implemented outputs:

- Benchmark experiment JSON.
- Benchmark experiment CSV.
- Ablation experiment JSON.
- Ablation experiment CSV.
- Paper-ready success-rate charts.
- Paper-ready path-length charts.
- Markdown experiment reports.

## Generated Files

- `paper/experiments/suite_standard.csv`
- `paper/experiments/suite_standard.json`
- `paper/experiments/suite_standard_report.md`
- `paper/experiments/suite_standard_success_rate.png`
- `paper/experiments/suite_standard_path_length.png`
- `paper/experiments/ablation.csv`
- `paper/experiments/ablation.json`
- `paper/experiments/ablation_report.md`
- `paper/experiments/ablation_success_rate.png`
- `paper/experiments/ablation_path_length.png`

## Key Observations

- Inspection, search, and semantic tasks are solved successfully by the standard execution pipeline.
- Replanning tasks intentionally fail in standard mode because obstacles block direct paths.
- Replanning modes recover most blocked-path missions.
- The remaining failed replanning case is the intentionally unsafe validation task, which is expected to remain rejected.

## Paper Use

These outputs can be used for:

- experiment tables;
- ablation study tables;
- success-rate figures;
- path-efficiency figures;
- README badges and project documentation;
- the first draft of the paper's Experiments section.
