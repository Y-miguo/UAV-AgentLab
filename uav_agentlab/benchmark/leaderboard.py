from __future__ import annotations

import json
from pathlib import Path


def build_leaderboard(experiment_dir: str | Path = 'paper/experiments', output_dir: str | Path = 'leaderboard') -> None:
    exp = Path(experiment_dir)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    model_path = exp / 'model_benchmark.json'
    if model_path.exists():
        data = json.loads(model_path.read_text(encoding='utf-8'))
        for model, metric in data.get('metrics', {}).items():
            rows.append({'category': 'model', 'name': model, 'score': metric.get('success_rate', 0), 'parse_rate': metric.get('parse_rate', 0), 'safety_rate': metric.get('safety_rate', 0)})
    ablation_path = exp / 'ablation.json'
    if ablation_path.exists():
        data = json.loads(ablation_path.read_text(encoding='utf-8'))
        for key, metric in data.get('metrics', {}).items():
            if 'replanning:' in key:
                rows.append({'category': 'replanning_strategy', 'name': key, 'score': metric.get('success_rate', 0), 'parse_rate': None, 'safety_rate': metric.get('safety_valid_rate', 0)})
    rows = sorted(rows, key=lambda item: item['score'], reverse=True)
    (out / 'leaderboard.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
    lines = ['# UAV-AgentLab Leaderboard', '', '| Rank | Category | Name | Score | Parse | Safety |', '|---:|---|---|---:|---:|---:|']
    for rank, row in enumerate(rows, start=1):
        parse = '' if row['parse_rate'] is None else f"{row['parse_rate']:.1%}"
        safety = '' if row['safety_rate'] is None else f"{row['safety_rate']:.1%}"
        lines.append(f"| {rank} | {row['category']} | {row['name']} | {row['score']:.1%} | {parse} | {safety} |")
    (out / 'leaderboard.md').write_text('\n'.join(lines), encoding='utf-8')


if __name__ == '__main__':
    build_leaderboard()
