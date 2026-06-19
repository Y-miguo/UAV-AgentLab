from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

ActionType = Literal["TAKEOFF", "GOTO", "SEARCH_AREA", "CAPTURE_IMAGE", "HOVER", "RETURN_HOME", "LAND", "ABORT"]


class Point3D(BaseModel):
    x: float
    y: float
    z: float = 0.0

    def distance_xy_to(self, other: "Point3D") -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


class Area(BaseModel):
    name: str
    min_x: float
    max_x: float
    min_y: float
    max_y: float
    altitude_m: float = 10.0
    spacing_m: float = 20.0


class MissionConstraints(BaseModel):
    max_altitude_m: float = 30.0
    max_distance_from_home_m: float = 300.0
    return_battery_percent: float = 30.0
    requires_human_approval: bool = True
    geofence_min_x: float = -300.0
    geofence_max_x: float = 300.0
    geofence_min_y: float = -300.0
    geofence_max_y: float = 300.0


class SimObject(BaseModel):
    name: str
    type: str
    position: Point3D
    detection_radius_m: float = 15.0


class Obstacle(BaseModel):
    name: str
    center: Point3D
    radius_m: float
    blocks_altitude_below_m: float = 100.0


class MissionStep(BaseModel):
    type: ActionType
    target: Point3D | None = None
    area: Area | None = None
    altitude_m: float | None = None
    seconds: float | None = None
    label: str | None = None
    target_type: str | None = None

    @field_validator("type", mode="before")
    @classmethod
    def normalize_action_type(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        aliases = {
            "TAKE_PHOTO": "CAPTURE_IMAGE",
            "CAPTURE_PHOTO": "CAPTURE_IMAGE",
            "PHOTO": "CAPTURE_IMAGE",
            "TAKE_PICTURE": "CAPTURE_IMAGE",
            "CAPTURE_PICTURE": "CAPTURE_IMAGE",
            "RETURN_TO_HOME": "RETURN_HOME",
            "RTL": "RETURN_HOME",
            "GO_HOME": "RETURN_HOME",
            "MOVE_TO": "GOTO",
            "NAVIGATE_TO": "GOTO",
            "FLY_TO": "GOTO",
        }
        normalized = value.strip().upper()
        return aliases.get(normalized, normalized)

    @model_validator(mode="after")
    def validate_step_fields(self) -> "MissionStep":
        if self.type == "TAKEOFF" and self.altitude_m is None:
            raise ValueError("TAKEOFF requires altitude_m")
        if self.type == "GOTO" and self.target is None:
            raise ValueError("GOTO requires target")
        if self.type == "SEARCH_AREA" and self.area is None:
            raise ValueError("SEARCH_AREA requires area")
        if self.type == "HOVER" and self.seconds is None:
            raise ValueError("HOVER requires seconds")
        return self


class Mission(BaseModel):
    mission_id: str
    objective: str
    home: Point3D = Field(default_factory=lambda: Point3D(x=0, y=0, z=0))
    constraints: MissionConstraints = Field(default_factory=MissionConstraints)
    steps: list[MissionStep]
    objects: list[SimObject] = Field(default_factory=list)
    obstacles: list[Obstacle] = Field(default_factory=list)
    abort_conditions: list[str] = Field(default_factory=list)

    @field_validator("abort_conditions", mode="before")
    @classmethod
    def normalize_abort_conditions(cls, value: object) -> object:
        if not isinstance(value, list):
            return value
        aliases = {
            "battery_lower_reserve": "battery_below_reserve",
            "battery_low": "battery_below_reserve",
            "low_battery": "battery_below_reserve",
            "outside_geofence": "geofence_violation",
            "geofence_breach": "geofence_violation",
            "human_alert": "human_abort",
            "manual_abort": "human_abort",
            "operator_abort": "human_abort",
        }
        normalized = []
        for item in value:
            if isinstance(item, str):
                key = item.strip().lower()
                normalized.append(aliases.get(key, key))
            else:
                normalized.append(item)
        return normalized

    def to_json(self) -> str:
        return self.model_dump_json(indent=2)


def load_mission(path: str | Path) -> Mission:
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    return Mission.model_validate(data)


def parse_mission_json(text: str) -> Mission:
    return Mission.model_validate(json.loads(text))


def mission_from_mapping(data: dict[str, Any]) -> Mission:
    return Mission.model_validate(data)
