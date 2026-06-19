from __future__ import annotations

import csv
import json
from pathlib import Path
from statistics import mean

from pydantic import BaseModel

from uav_agentlab.mission_dsl.schema import Mission, load_mission
from uav_agentlab.replanning.repair import run_replanning_loop
from uav_agentlab.safety.validator import validate_mission
from uav_agentlab.simulators.mocksim import MockSim


class ExperimentRow(BaseModel):
    suite: str
    task: str
    mission_id: str
    mode: str
    safety_valid: bool
    success: bool
    safety_violations: int
    failure_reason: str | None
    replan_attempts: int
    path_length_m: float
    flight_time_sec: float
    battery_used_percent: float


class ExperimentSummary(BaseModel):
    name: str
    rows: list[ExperimentRow]
    metrics: dict[str, dict[str, float]]


def run_suite_experiment(task_root: str | Path, mode: str = "standard") -> ExperimentSummary:
    paths = sorted(Path(task_root).rglob("*.json"))
    rows = [_run_one(path, mode=mode) for path in paths]
    return ExperimentSummary(name=f"suite_{mode}", rows=rows, metrics=_aggregate(rows))


def run_ablation_experiment(task_root: str | Path) -> ExperimentSummary:
    paths = sorted(Path(task_root).rglob("*.json"))
    rows: list[ExperimentRow] = []
    for mode in ["standard", "unsafe", "replan_rule", "replan_hybrid"]:
        rows.extend(_run_one(path, mode=mode) for path in paths)
    return ExperimentSummary(name="ablation", rows=rows, metrics=_aggregate(rows))


def save_experiment_outputs(summary: ExperimentSummary, output_dir: str | Path) -> None:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    json_path = output_path / f"{summary.name}.json"
    csv_path = output_path / f"{summary.name}.csv"
    md_path = output_path / f"{summary.name}_report.md"
    json_path.write_text(summary.model_dump_json(indent=2), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(ExperimentRow.model_fields.keys()))
        writer.writeheader()
        for row in summary.rows:
            writer.writerow(row.model_dump())
    md_path.write_text(_markdown_report(summary), encoding="utf-8")
    _draw_success_chart(summary, output_path / f"{summary.name}_success_rate.png")
    _draw_path_chart(summary, output_path / f"{summary.name}_path_length.png")


def _run_one(path: Path, mode: str) -> ExperimentRow:
    mission = load_mission(path)
    suite = path.parent.name
    safety = validate_mission(mission)
    simulator = MockSim()
    replan_attempts = 0
    if mode == "unsafe":
        result = simulator.run(mission, allow_unsafe=True)
    elif mode == "replan_rule":
        report = run_replanning_loop(mission, max_attempts=3, strategy="rule")
        result = report.final_result
        replan_attempts = len(report.attempts) - 1
    elif mode == "replan_hybrid":
        report = run_replanning_loop(mission, max_attempts=3, strategy="hybrid")
        result = report.final_result
        replan_attempts = len(report.attempts) - 1
    else:
        result = simulator.run(mission)
    return ExperimentRow(
        suite=suite,
        task=str(path),
        mission_id=mission.mission_id,
        mode=mode,
        safety_valid=safety.valid,
        success=result.success,
        safety_violations=result.safety_violations,
        failure_reason=result.failure_reason,
        replan_attempts=replan_attempts,
        path_length_m=result.path_length_m,
        flight_time_sec=result.flight_time_sec,
        battery_used_percent=result.battery_used_percent,
    )


def _aggregate(rows: list[ExperimentRow]) -> dict[str, dict[str, float]]:
    metrics: dict[str, dict[str, float]] = {}
    keys = sorted({f"{row.suite}:{row.mode}" for row in rows})
    for key in keys:
        suite, mode = key.split(":", 1)
        group = [row for row in rows if row.suite == suite and row.mode == mode]
        metrics[key] = {
            "task_count": len(group),
            "success_rate": sum(row.success for row in group) / len(group) if group else 0.0,
            "safety_valid_rate": sum(row.safety_valid for row in group) / len(group) if group else 0.0,
            "avg_path_length_m": mean([row.path_length_m for row in group]) if group else 0.0,
            "avg_flight_time_sec": mean([row.flight_time_sec for row in group]) if group else 0.0,
            "avg_replan_attempts": mean([row.replan_attempts for row in group]) if group else 0.0,
        }
    return metrics


def _markdown_report(summary: ExperimentSummary) -> str:
    lines = [f"# {summary.name} Experiment Report", "", "| Group | Tasks | Success Rate | Safety Valid | Avg Path (m) | Avg Time (s) | Avg Replans |", "|---|---:|---:|---:|---:|---:|---:|"]
    for key, metric in summary.metrics.items():
        lines.append(f"| {key} | {metric['task_count']:.0f} | {metric['success_rate']:.2%} | {metric['safety_valid_rate']:.2%} | {metric['avg_path_length_m']:.2f} | {metric['avg_flight_time_sec']:.2f} | {metric['avg_replan_attempts']:.2f} |")
    lines.extend(["", "## Notes", "", "This report is generated automatically by UAV-AgentLab Phase 5 experiment tooling."])
    return "\n".join(lines)


def _draw_success_chart(summary: ExperimentSummary, output: Path) -> None:
    labels = list(summary.metrics.keys())
    values = [summary.metrics[label]["success_rate"] for label in labels]
    _draw_bar_chart(labels, values, output, "Success Rate", percent=True)


def _draw_path_chart(summary: ExperimentSummary, output: Path) -> None:
    labels = list(summary.metrics.keys())
    values = [summary.metrics[label]["avg_path_length_m"] for label in labels]
    _draw_bar_chart(labels, values, output, "Average Path Length (m)", percent=False)


def _draw_bar_chart(labels: list[str], values: list[float], output: Path, title: str, percent: bool) -> None:
    from PIL import Image, ImageDraw, ImageFont

    width = 1400
    height = max(520, 80 + len(labels) * 34)
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    left = 320
    top = 70
    bar_h = 22
    gap = 12
    max_value = 1.0 if percent else max(values + [1.0])
    draw.text((40, 25), title, fill=(15, 23, 42), font=font)
    for index, (label, value) in enumerate(zip(labels, values)):
        y = top + index * (bar_h + gap)
        draw.text((30, y + 4), label[:42], fill=(51, 65, 85), font=font)
        bar_w = int((width - left - 90) * (value / max_value if max_value else 0))
        draw.rectangle((left, y, left + bar_w, y + bar_h), fill=(37, 99, 235))
        text = f"{value:.1%}" if percent else f"{value:.1f}"
        draw.text((left + bar_w + 8, y + 4), text, fill=(15, 23, 42), font=font)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
