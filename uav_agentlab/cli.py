from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from uav_agentlab.benchmark.evaluator import evaluate_paths, save_evaluation
from uav_agentlab.benchmark.model_benchmark import run_model_benchmark, save_model_benchmark
from uav_agentlab.benchmark.model_compare import compare_models, save_comparison
from uav_agentlab.benchmark.leaderboard import build_leaderboard
from uav_agentlab.dashboard.server import run_dashboard
from uav_agentlab.experiments.runner import run_ablation_experiment, run_suite_experiment, save_experiment_outputs
from uav_agentlab.llm_providers.ollama import OllamaProvider
from uav_agentlab.llm_providers.rule_based import RuleBasedProvider
from uav_agentlab.mission_dsl.schema import load_mission, parse_mission_json
from uav_agentlab.replanning.repair import run_replanning_loop
from uav_agentlab.reporting.summary import build_markdown_summary
from uav_agentlab.safety.validator import validate_mission
from uav_agentlab.simulators.mocksim import MockSim
from uav_agentlab.visualization.plot import plot_trajectory

app = typer.Typer(help="UAV-AgentLab CLI")
console = Console()


@app.command()
def validate(task: Path) -> None:
    mission = load_mission(task)
    report = validate_mission(mission)
    console.print_json(report.model_dump_json(indent=2))
    raise typer.Exit(0 if report.valid else 1)


@app.command()
def run(task: Path, plot: Optional[Path] = None, output: Optional[Path] = None, allow_unsafe: bool = False) -> None:
    mission = load_mission(task)
    result = MockSim().run(mission, allow_unsafe=allow_unsafe)
    console.print_json(result.model_dump_json(indent=2))
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(result.model_dump_json(indent=2), encoding="utf-8")
    if plot:
        plot_trajectory(mission, result, plot)
        console.print(f"Saved plot to [bold]{plot}[/bold]")
    raise typer.Exit(0 if result.success else 1)


@app.command()
def eval(task_dir: Path, output: Path = Path("results/eval.json")) -> None:
    paths = sorted(task_dir.rglob("*.json"))
    result = evaluate_paths(paths)
    save_evaluation(result, output)
    table = Table(title="UAV-AgentLab Evaluation")
    table.add_column("Tasks")
    table.add_column("Success")
    table.add_column("Success Rate")
    table.add_column("Safety Failures")
    table.add_row(str(result.task_count), str(result.success_count), f"{result.success_rate:.2%}", str(result.safety_failure_count))
    console.print(table)
    console.print(f"Saved evaluation to [bold]{output}[/bold]")
    raise typer.Exit(0 if result.success_count == result.task_count else 1)


@app.command()
def replan(task: Path, output: Path = Path("results/replan_report.json"), plot: Optional[Path] = None, max_attempts: int = 2, strategy: str = "rule", model: str = "gemma4:12b") -> None:
    mission = load_mission(task)
    llm_provider = OllamaProvider(model=model) if strategy in {"llm", "hybrid"} else None
    report = run_replanning_loop(mission, max_attempts=max_attempts, strategy=strategy, llm_provider=llm_provider)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    console.print_json(report.model_dump_json(indent=2))
    console.print(f"Saved replan report to [bold]{output}[/bold]")
    if plot:
        plot_trajectory(report.final_mission, report.final_result, plot)
        console.print(f"Saved replan plot to [bold]{plot}[/bold]")
    raise typer.Exit(0 if report.success else 1)


@app.command()
def plan(prompt: str, provider: str = "rule", model: str = "gemma3", output: Optional[Path] = None, run_after: bool = False) -> None:
    llm = OllamaProvider(model=model) if provider == "ollama" else RuleBasedProvider()
    mission = parse_mission_json(llm.generate_mission_json(prompt))
    report = validate_mission(mission)
    console.print("[bold]Generated mission:[/bold]")
    console.print_json(mission.to_json())
    console.print("[bold]Safety report:[/bold]")
    console.print_json(report.model_dump_json(indent=2))
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(mission.to_json(), encoding="utf-8")
        console.print(f"Saved mission to [bold]{output}[/bold]")
    if run_after:
        result = MockSim().run(mission)
        console.print("[bold]Simulation result:[/bold]")
        console.print_json(result.model_dump_json(indent=2))
    raise typer.Exit(0 if report.valid else 1)


@app.command()
def goals() -> None:
    goals_data = {"phase_1_core_no_ros": True, "mission_dsl": True, "safety_validator": True, "mocksim_backend": True, "ollama_provider": True, "benchmark_runner": True, "trajectory_plot": True, "future_adapters": ["PX4 SITL", "Gazebo", "AirSim", "ROS2", "MAVSDK real drone"]}
    console.print_json(json.dumps(goals_data, ensure_ascii=False, indent=2))


@app.command()
def report(results_dir: Path = Path("results"), output: Path = Path("results/phase2_report.md")) -> None:
    build_markdown_summary(results_dir, output)
    console.print(f"Saved Markdown report to [bold]{output}[/bold]")


@app.command()
def compare(prompt: str, models: str = "rule,ollama:gemma4:12b", output: Path = Path("results/model_compare.json")) -> None:
    specs = [item.strip() for item in models.split(",") if item.strip()]
    rows = compare_models(prompt, specs)
    save_comparison(rows, output)
    table = Table(title="Model Planning Comparison")
    table.add_column("Model")
    table.add_column("Parsed")
    table.add_column("Safe")
    table.add_column("Success")
    table.add_column("Path")
    table.add_column("Error/Failure")
    for row in rows:
        table.add_row(row.name, str(row.parsed), str(row.safety_valid), str(row.success), "" if row.path_length_m is None else f"{row.path_length_m:.1f}", row.error or row.failure_reason or "")
    console.print(table)
    console.print(f"Saved model comparison to [bold]{output}[/bold]")
    raise typer.Exit(0 if all(row.success for row in rows) else 1)


@app.command("benchmark-models")
def benchmark_models(models: str = "rule,ollama:gemma4:12b", output_dir: Path = Path("paper/experiments")) -> None:
    specs = [item.strip() for item in models.split(",") if item.strip()]
    summary = run_model_benchmark(specs)
    save_model_benchmark(summary, output_dir)
    table = Table(title="Model Benchmark")
    table.add_column("Model")
    table.add_column("Parse")
    table.add_column("Safety")
    table.add_column("Success")
    table.add_column("Avg Path")
    for model, metric in summary.metrics.items():
        table.add_row(model, f"{metric['parse_rate']:.1%}", f"{metric['safety_rate']:.1%}", f"{metric['success_rate']:.1%}", f"{metric['avg_path_length_m']:.1f}")
    console.print(table)
    console.print(f"Saved model benchmark outputs to [bold]{output_dir}[/bold]")


@app.command()
def leaderboard(experiment_dir: Path = Path("paper/experiments"), output_dir: Path = Path("leaderboard")) -> None:
    build_leaderboard(experiment_dir, output_dir)
    console.print(f"Saved leaderboard to [bold]{output_dir}[/bold]")


@app.command()
def dashboard(host: str = "127.0.0.1", port: int = 8765) -> None:
    console.print(f"Starting dashboard at http://{host}:{port}")
    run_dashboard(project_root=Path("."), host=host, port=port)


@app.command()
def experiment(task_dir: Path = Path("tasks"), mode: str = "standard", output_dir: Path = Path("paper/experiments")) -> None:
    summary = run_suite_experiment(task_dir, mode=mode)
    save_experiment_outputs(summary, output_dir)
    _print_experiment_table(summary.metrics)
    console.print(f"Saved experiment outputs to [bold]{output_dir}[/bold]")


@app.command()
def ablation(task_dir: Path = Path("tasks"), output_dir: Path = Path("paper/experiments")) -> None:
    summary = run_ablation_experiment(task_dir)
    save_experiment_outputs(summary, output_dir)
    _print_experiment_table(summary.metrics)
    console.print(f"Saved ablation outputs to [bold]{output_dir}[/bold]")


def _print_experiment_table(metrics: dict[str, dict[str, float]]) -> None:
    table = Table(title="Paper Experiment Summary")
    table.add_column("Group")
    table.add_column("Tasks")
    table.add_column("Success")
    table.add_column("Safety")
    table.add_column("Avg Path")
    table.add_column("Avg Replans")
    for key, metric in metrics.items():
        table.add_row(key, f"{metric['task_count']:.0f}", f"{metric['success_rate']:.1%}", f"{metric['safety_valid_rate']:.1%}", f"{metric['avg_path_length_m']:.1f}", f"{metric['avg_replan_attempts']:.2f}")
    console.print(table)


if __name__ == "__main__":
    app()
