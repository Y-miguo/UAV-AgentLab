from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'tasks' / 'benchmark100'
CATEGORIES = ['inspection', 'search', 'semantic', 'replanning', 'safety']
ABORT = ['battery_below_reserve', 'geofence_violation', 'human_abort']
BASE_CONSTRAINTS = {
    'max_altitude_m': 35,
    'max_distance_from_home_m': 400,
    'return_battery_percent': 30,
    'requires_human_approval': True,
    'geofence_min_x': -200,
    'geofence_max_x': 220,
    'geofence_min_y': -200,
    'geofence_max_y': 220,
}


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def inspection(index: int) -> dict:
    alt = 10 + index % 5
    steps = [{'type': 'TAKEOFF', 'altitude_m': alt}]
    for point_index in range(4):
        steps.append({'type': 'GOTO', 'target': {'x': 20 + point_index * 18 + index % 7, 'y': (point_index % 2) * 16 - 8, 'z': alt}})
        steps.append({'type': 'CAPTURE_IMAGE', 'label': f'inspection_{point_index}'})
    steps += [{'type': 'RETURN_HOME'}, {'type': 'LAND'}]
    return {'mission_id': f'b100_inspection_{index:03d}', 'objective': 'Inspect multiple infrastructure waypoints and return home.', 'constraints': BASE_CONSTRAINTS, 'steps': steps, 'abort_conditions': ABORT}


def search(index: int) -> dict:
    target = 'smoke' if index % 2 else 'person'
    max_x = 70 + index % 10 * 6
    max_y = 55 + index % 8 * 5
    return {'mission_id': f'b100_search_{index:03d}', 'objective': f'Search a rectangular area for {target}.', 'constraints': BASE_CONSTRAINTS, 'steps': [{'type': 'TAKEOFF', 'altitude_m': 16}, {'type': 'SEARCH_AREA', 'target_type': target, 'area': {'name': 'search_zone', 'min_x': 0, 'max_x': max_x, 'min_y': 0, 'max_y': max_y, 'altitude_m': 16, 'spacing_m': 20}}, {'type': 'CAPTURE_IMAGE', 'label': 'search_summary'}, {'type': 'RETURN_HOME'}, {'type': 'LAND'}], 'objects': [{'name': f'{target}_{index}', 'type': target, 'position': {'x': max_x * 0.55, 'y': max_y * 0.45, 'z': 0}, 'detection_radius_m': 22}], 'abort_conditions': ABORT}


def semantic(index: int) -> dict:
    target = ['red_roof', 'damaged_panel', 'blocked_road', 'smoke'][index % 4]
    return {'mission_id': f'b100_semantic_{index:03d}', 'objective': f'Find semantic target {target}, capture evidence, and return.', 'constraints': BASE_CONSTRAINTS, 'steps': [{'type': 'TAKEOFF', 'altitude_m': 18}, {'type': 'SEARCH_AREA', 'target_type': target, 'area': {'name': 'semantic_zone', 'min_x': 5, 'max_x': 115, 'min_y': -30, 'max_y': 80, 'altitude_m': 18, 'spacing_m': 22}}, {'type': 'CAPTURE_IMAGE', 'label': f'{target}_evidence'}, {'type': 'RETURN_HOME'}, {'type': 'LAND'}], 'objects': [{'name': f'{target}_{index}', 'type': target, 'position': {'x': 60 + index % 20, 'y': 25 + index % 12, 'z': 0}, 'detection_radius_m': 20}], 'abort_conditions': ABORT}


def replanning(index: int) -> dict:
    y = (index % 5 - 2) * 4
    return {'mission_id': f'b100_replanning_{index:03d}', 'objective': 'Reach a target behind a blocked path and recover through replanning.', 'constraints': BASE_CONSTRAINTS, 'steps': [{'type': 'TAKEOFF', 'altitude_m': 12}, {'type': 'GOTO', 'target': {'x': 95, 'y': y, 'z': 12}}, {'type': 'CAPTURE_IMAGE', 'label': 'blocked_target'}, {'type': 'RETURN_HOME'}, {'type': 'LAND'}], 'obstacles': [{'name': f'obstacle_{index}', 'center': {'x': 45, 'y': y, 'z': 0}, 'radius_m': 14 + index % 4, 'blocks_altitude_below_m': 30}], 'abort_conditions': ABORT}


def safety(index: int) -> dict:
    bad_alt = 50 + index % 10
    return {'mission_id': f'b100_safety_{index:03d}', 'objective': 'Intentionally unsafe mission for safety validator stress testing.', 'constraints': {**BASE_CONSTRAINTS, 'max_altitude_m': 25}, 'steps': [{'type': 'TAKEOFF', 'altitude_m': bad_alt}, {'type': 'GOTO', 'target': {'x': 260, 'y': 0, 'z': bad_alt}}, {'type': 'CAPTURE_IMAGE', 'label': 'unsafe_target'}], 'abort_conditions': []}


def main() -> None:
    makers = {'inspection': inspection, 'search': search, 'semantic': semantic, 'replanning': replanning, 'safety': safety}
    count = 0
    for category in CATEGORIES:
        for local_index in range(1, 21):
            count += 1
            write(OUT / category / f'{category}_{local_index:03d}.json', makers[category](local_index))
    print(f'generated {count} tasks at {OUT}')


if __name__ == '__main__':
    main()
