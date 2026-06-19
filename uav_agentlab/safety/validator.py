from __future__ import annotations

from pydantic import BaseModel

from uav_agentlab.mission_dsl.schema import Mission, Point3D


class SafetyIssue(BaseModel):
    code: str
    message: str
    severity: str = "error"


class SafetyReport(BaseModel):
    valid: bool
    issues: list[SafetyIssue]


def _inside_geofence(point: Point3D, mission: Mission) -> bool:
    c = mission.constraints
    return c.geofence_min_x <= point.x <= c.geofence_max_x and c.geofence_min_y <= point.y <= c.geofence_max_y


def validate_mission(mission: Mission) -> SafetyReport:
    issues: list[SafetyIssue] = []
    c = mission.constraints
    if not mission.steps:
        return SafetyReport(valid=False, issues=[SafetyIssue(code="empty_mission", message="Mission has no steps.")])

    action_types = [step.type for step in mission.steps]
    if "RETURN_HOME" not in action_types:
        issues.append(SafetyIssue(code="missing_return_home", message="Mission should include RETURN_HOME."))
    if "LAND" not in action_types:
        issues.append(SafetyIssue(code="missing_land", message="Mission should include LAND."))
    if not mission.abort_conditions:
        issues.append(SafetyIssue(code="missing_abort_conditions", message="Mission should define abort conditions."))

    for index, step in enumerate(mission.steps):
        points: list[Point3D] = []
        if step.type == "TAKEOFF" and step.altitude_m is not None and step.altitude_m > c.max_altitude_m:
            issues.append(SafetyIssue(code="altitude_limit", message=f"Step {index} TAKEOFF altitude exceeds limit."))
        if step.target is not None:
            points.append(step.target)
        if step.area is not None:
            area = step.area
            if area.altitude_m > c.max_altitude_m:
                issues.append(SafetyIssue(code="altitude_limit", message=f"Step {index} SEARCH_AREA altitude exceeds limit."))
            points.extend([
                Point3D(x=area.min_x, y=area.min_y, z=area.altitude_m),
                Point3D(x=area.min_x, y=area.max_y, z=area.altitude_m),
                Point3D(x=area.max_x, y=area.min_y, z=area.altitude_m),
                Point3D(x=area.max_x, y=area.max_y, z=area.altitude_m),
            ])
        for point in points:
            if point.z > c.max_altitude_m:
                issues.append(SafetyIssue(code="altitude_limit", message=f"Step {index} target altitude exceeds limit."))
            if mission.home.distance_xy_to(point) > c.max_distance_from_home_m:
                issues.append(SafetyIssue(code="distance_limit", message=f"Step {index} exceeds max distance from home."))
            if not _inside_geofence(point, mission):
                issues.append(SafetyIssue(code="geofence_violation", message=f"Step {index} target is outside geofence."))
    if c.return_battery_percent < 10:
        issues.append(SafetyIssue(code="battery_reserve_low", message="Return battery reserve is too low."))
    return SafetyReport(valid=not issues, issues=issues)
