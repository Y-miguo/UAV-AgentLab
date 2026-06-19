from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from uav_agentlab.mission_dsl.schema import Mission
from uav_agentlab.simulators.mocksim import SimulationResult


def plot_trajectory(mission: Mission, result: SimulationResult, output: str | Path) -> None:
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    width, height = 1000, 720
    margin = 70
    points = list(result.path)
    for obj in mission.objects:
        points.append(obj.position)
    for step in mission.steps:
        if step.area is not None:
            area = step.area
            points.extend([
                type(result.path[0])(x=area.min_x, y=area.min_y, z=0),
                type(result.path[0])(x=area.max_x, y=area.max_y, z=0),
            ])

    min_x = min(point.x for point in points)
    max_x = max(point.x for point in points)
    min_y = min(point.y for point in points)
    max_y = max(point.y for point in points)
    span_x = max(max_x - min_x, 1.0)
    span_y = max(max_y - min_y, 1.0)

    def map_xy(x: float, y: float) -> tuple[int, int]:
        px = margin + int((x - min_x) / span_x * (width - 2 * margin))
        py = height - margin - int((y - min_y) / span_y * (height - 2 * margin))
        return px, py

    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()

    for grid_index in range(6):
        gx = margin + grid_index * (width - 2 * margin) // 5
        gy = margin + grid_index * (height - 2 * margin) // 5
        draw.line((gx, margin, gx, height - margin), fill=(230, 230, 230))
        draw.line((margin, gy, width - margin, gy), fill=(230, 230, 230))

    for step in mission.steps:
        if step.area is not None:
            area = step.area
            corners = [map_xy(area.min_x, area.min_y), map_xy(area.max_x, area.min_y), map_xy(area.max_x, area.max_y), map_xy(area.min_x, area.max_y)]
            draw.line(corners + [corners[0]], fill=(80, 130, 200), width=3)
            draw.text(corners[0], f"area:{area.name}", fill=(80, 130, 200), font=font)

    path_pixels = [map_xy(point.x, point.y) for point in result.path]
    if len(path_pixels) > 1:
        draw.line(path_pixels, fill=(30, 90, 200), width=4)
    for index, pixel in enumerate(path_pixels):
        radius = 5
        draw.ellipse((pixel[0] - radius, pixel[1] - radius, pixel[0] + radius, pixel[1] + radius), fill=(30, 90, 200))
        if index in {0, len(path_pixels) - 1}:
            draw.text((pixel[0] + 7, pixel[1] - 7), str(index), fill=(30, 90, 200), font=font)

    home = map_xy(mission.home.x, mission.home.y)
    draw.rectangle((home[0] - 8, home[1] - 8, home[0] + 8, home[1] + 8), fill=(0, 150, 70))
    draw.text((home[0] + 10, home[1] - 10), "HOME", fill=(0, 120, 50), font=font)

    for obj in mission.objects:
        px, py = map_xy(obj.position.x, obj.position.y)
        draw.line((px - 10, py - 10, px + 10, py + 10), fill=(200, 40, 40), width=3)
        draw.line((px - 10, py + 10, px + 10, py - 10), fill=(200, 40, 40), width=3)
        draw.text((px + 12, py - 10), f"{obj.type}:{obj.name}", fill=(200, 40, 40), font=font)

    title = f"{mission.mission_id} | success={result.success} | path={result.path_length_m}m | battery={result.battery_used_percent}%"
    draw.text((margin, 20), title, fill=(0, 0, 0), font=font)
    draw.text((margin, height - 35), "Blue: UAV path | Green: home | Red: simulated object | Box: search area", fill=(80, 80, 80), font=font)
    image.save(output_path)
