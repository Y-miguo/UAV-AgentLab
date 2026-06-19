from __future__ import annotations

import csv
import json
from pathlib import Path

from pydantic import BaseModel

from uav_agentlab.benchmark.model_compare import compare_models


DEFAULT_PROMPTS = [
    '巡检 A、B、C 三个点，每个点拍照，然后返回降落。最大高度 30 米。',
    '搜索矩形区域内是否有烟雾，发现后拍照并返回。',
    '巡检工地，重点检查塔吊和材料区，最后返回起点。',
    '搜索园区里穿红衣服的人，发现后拍照并降落。',
    '飞到三个目标点，避开限制高度，完成后返航。',
]


class ModelBenchmarkSummary(BaseModel):
    models: list[str]
    prompt_count: int
    rows: list[dict]
    metrics: dict[str, dict[str, float]]


def run_model_benchmark(models: list[str], prompts: list[str] | None = None) -> ModelBenchmarkSummary:
    prompt_list = prompts or DEFAULT_PROMPTS
    rows: list[dict] = []
    for prompt_index, prompt in enumerate(prompt_list):
        comparisons = compare_models(prompt, models)
        for row in comparisons:
            data = row.model_dump()
            data['prompt_index'] = prompt_index
            data['prompt'] = prompt
            rows.append(data)
    metrics = {}
    for model in models:
        group = [row for row in rows if row['name'] == model]
        metrics[model] = {
            'prompt_count': len(group),
            'parse_rate': sum(bool(row['parsed']) for row in group) / len(group) if group else 0.0,
            'safety_rate': sum(bool(row['safety_valid']) for row in group) / len(group) if group else 0.0,
            'success_rate': sum(bool(row['success']) for row in group) / len(group) if group else 0.0,
            'avg_path_length_m': sum((row['path_length_m'] or 0.0) for row in group) / len(group) if group else 0.0,
        }
    return ModelBenchmarkSummary(models=models, prompt_count=len(prompt_list), rows=rows, metrics=metrics)


def save_model_benchmark(summary: ModelBenchmarkSummary, output_dir: str | Path) -> None:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / 'model_benchmark.json').write_text(summary.model_dump_json(indent=2), encoding='utf-8')
    with (output / 'model_benchmark.csv').open('w', newline='', encoding='utf-8-sig') as file:
        fields = ['prompt_index', 'name', 'provider', 'model', 'parsed', 'safety_valid', 'success', 'failure_reason', 'flight_time_sec', 'path_length_m', 'error', 'prompt']
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in summary.rows:
            writer.writerow({field: row.get(field) for field in fields})
    _draw_model_chart(summary, output / 'model_benchmark_success_rate.png')
    _write_report(summary, output / 'model_benchmark_report.md')


def _write_report(summary: ModelBenchmarkSummary, output: Path) -> None:
    lines = ['# Model Benchmark Report', '', '| Model | Prompts | Parse Rate | Safety Rate | Success Rate | Avg Path (m) |', '|---|---:|---:|---:|---:|---:|']
    for model, metric in summary.metrics.items():
        lines.append(f"| {model} | {metric['prompt_count']:.0f} | {metric['parse_rate']:.2%} | {metric['safety_rate']:.2%} | {metric['success_rate']:.2%} | {metric['avg_path_length_m']:.2f} |")
    output.write_text('\n'.join(lines), encoding='utf-8')


def _draw_model_chart(summary: ModelBenchmarkSummary, output: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    labels = list(summary.metrics.keys())
    values = [summary.metrics[label]['success_rate'] for label in labels]
    width, height = 1000, 360
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    draw.text((40, 25), 'Model Benchmark Success Rate', fill=(15, 23, 42), font=font)
    left, top, bar_h, gap = 230, 80, 30, 22
    for index, (label, value) in enumerate(zip(labels, values)):
        y = top + index * (bar_h + gap)
        draw.text((40, y + 8), label[:28], fill=(51, 65, 85), font=font)
        bar_w = int((width - left - 120) * value)
        draw.rectangle((left, y, left + bar_w, y + bar_h), fill=(5, 150, 105))
        draw.text((left + bar_w + 8, y + 8), f'{value:.1%}', fill=(15, 23, 42), font=font)
    image.save(output)
