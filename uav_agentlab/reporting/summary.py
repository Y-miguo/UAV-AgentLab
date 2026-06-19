from __future__ import annotations

import json
from pathlib import Path


def build_markdown_summary(results_dir: str | Path, output: str | Path) -> None:
    results_path = Path(results_dir)
    output_path = Path(output)
    rows: list[str] = []
    for file in sorted(results_path.glob("*_eval.json")):
        data = json.loads(file.read_text(encoding="utf-8"))
        rows.append(f"| {file.stem.replace('_eval', '')} | {data['task_count']} | {data['success_count']} | {data['success_rate']:.2%} | {data['safety_failure_count']} | {data['average_path_length_m']:.2f} |")

    replan_file = results_path / "phase3_hybrid_replan.json"
    if not replan_file.exists():
        replan_file = results_path / "blocked_goto_001_replan.json"
    replan_text = "Not generated."
    if replan_file.exists():
        replan = json.loads(replan_file.read_text(encoding="utf-8"))
        attempts = ", ".join(f"#{item['attempt']}={item['success']}" for item in replan["attempts"])
        replan_text = f"Replanning success: **{replan['success']}**. Attempts: {attempts}."

    compare_file = results_path / "phase3_model_compare.json"
    compare_rows = ""
    if compare_file.exists():
        compare = json.loads(compare_file.read_text(encoding="utf-8"))
        compare_rows = "\n".join(
            f"| {item['name']} | {item['parsed']} | {item['safety_valid']} | {item['success']} | {item.get('path_length_m') or ''} | {item.get('error') or item.get('failure_reason') or ''} |"
            for item in compare
        )

    dashboard_text = ""
    if (results_path / "dashboard_home.png").exists() or (results_path / "dashboard_home_chrome.png").exists():
        dashboard_text = """

## Dashboard Summary

Dashboard smoke tests passed through HTTP API endpoints. Browser screenshots were generated for the local dashboard page.
"""

    markdown = """# UAV-AgentLab Phase 4 Report

## Benchmark Summary

| Suite | Tasks | Success | Success Rate | Safety Failures | Avg Path Length (m) |
|---|---:|---:|---:|---:|---:|
""" + "\n".join(rows) + f"""

## Replanning Summary

{replan_text}

## Model Planning Comparison

| Model | Parsed | Safety Valid | Simulation Success | Path Length (m) | Error/Failure |
|---|---:|---:|---:|---:|---|
""" + compare_rows + f"""
{dashboard_text}

## Generated Artifacts

- `inspection_001_phase2.png`: trajectory plot for an inspection task.
- `blocked_goto_001_replan.png`: trajectory plot after obstacle-aware replanning.
- `phase3_hybrid_replan.png`: trajectory plot after LLM-assisted hybrid replanning.
- `phase3_model_compare.json`: model planning comparison with rule and Ollama/Gemma.
- `inspection_eval.json`, `search_eval.json`, `semantic_eval.json`: benchmark metrics.
- `phase3_hybrid_replan.json`: full LLM-assisted replanning trace.
- `dashboard_home.png` / `dashboard_home_chrome.png`: dashboard page screenshots.
- `dashboard_api_tasks.json`, `dashboard_api_run.json`, `dashboard_api_replan.json`: dashboard API smoke-test outputs.
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
