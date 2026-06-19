from __future__ import annotations

from pydantic import BaseModel, Field

from uav_agentlab.mission_dsl.schema import Area, Mission, Point3D
from uav_agentlab.safety.validator import validate_mission


class TelemetryEvent(BaseModel):
    time_sec: float
    position: Point3D
    battery_percent: float
    event: str
    detail: str = ""


class SimulationResult(BaseModel):
    success: bool
    mission_id: str
    events: list[TelemetryEvent]
    path: list[Point3D]
    flight_time_sec: float
    path_length_m: float
    battery_used_percent: float
    safety_violations: int
    detected_objects: list[str] = Field(default_factory=list)
    failure_reason: str | None = None
    failed_step_index: int | None = None
    current_position: Point3D | None = None


class MockSim:
    def __init__(self, speed_mps: float = 5.0, battery_drain_per_meter: float = 0.02) -> None:
        self.speed_mps = speed_mps
        self.battery_drain_per_meter = battery_drain_per_meter

    def run(self, mission: Mission, allow_unsafe: bool = False) -> SimulationResult:
        safety_report = validate_mission(mission)
        if not safety_report.valid and not allow_unsafe:
            return SimulationResult(success=False, mission_id=mission.mission_id, events=[], path=[mission.home], flight_time_sec=0, path_length_m=0, battery_used_percent=0, safety_violations=len(safety_report.issues), failure_reason="Safety validation failed: " + "; ".join(issue.code for issue in safety_report.issues))

        position = mission.home
        battery = 100.0
        time_sec = 0.0
        path = [position]
        events: list[TelemetryEvent] = []
        detected: list[str] = []
        total_distance = 0.0
        airborne = False

        def log(event: str, detail: str = "") -> None:
            events.append(TelemetryEvent(time_sec=round(time_sec, 2), position=position, battery_percent=round(battery, 2), event=event, detail=detail))

        def move_to(target: Point3D) -> tuple[Point3D, str | None]:
            nonlocal position, battery, time_sec, total_distance
            start = position
            blocked_by = self._blocked_by_obstacle(mission, start, target)
            if blocked_by is not None:
                log("blocked", blocked_by)
                return start, blocked_by
            distance = ((position.x - target.x) ** 2 + (position.y - target.y) ** 2 + (position.z - target.z) ** 2) ** 0.5
            total_distance += distance
            time_sec += distance / self.speed_mps if self.speed_mps > 0 else 0
            battery -= distance * self.battery_drain_per_meter
            position = target
            path.append(position)
            log("move", f"Moved {distance:.1f} m")
            return start, None

        def scan_objects(target_type: str | None = None, segment_start: Point3D | None = None) -> None:
            for obj in mission.objects:
                if obj.name in detected:
                    continue
                if target_type is not None and obj.type != target_type:
                    continue
                if self._distance_to_segment_xy(obj.position, segment_start or position, position) <= obj.detection_radius_m:
                    detected.append(obj.name)
                    log("object_detected", f"{obj.type}:{obj.name}")

        for step in mission.steps:
            if battery <= mission.constraints.return_battery_percent:
                log("abort", "Battery below reserve threshold")
                return self._result(False, mission, events, path, time_sec, total_distance, battery, 0, detected, "battery_below_reserve", failed_step_index=None, current_position=position)
            if step.type == "TAKEOFF":
                _, blocked_by = move_to(Point3D(x=position.x, y=position.y, z=step.altitude_m or 10))
                if blocked_by:
                    return self._result(False, mission, events, path, time_sec, total_distance, battery, 0, detected, f"path_blocked:{blocked_by}", failed_step_index=None, current_position=position)
                airborne = True
                log("takeoff", f"Altitude {position.z} m")
            elif step.type == "GOTO" and step.target is not None:
                segment_start, blocked_by = move_to(step.target)
                if blocked_by:
                    return self._result(False, mission, events, path, time_sec, total_distance, battery, 0, detected, f"path_blocked:{blocked_by}", failed_step_index=mission.steps.index(step), current_position=position)
                scan_objects(segment_start=segment_start)
            elif step.type == "SEARCH_AREA" and step.area is not None:
                for waypoint in self._lawnmower(step.area):
                    segment_start, blocked_by = move_to(waypoint)
                    if blocked_by:
                        return self._result(False, mission, events, path, time_sec, total_distance, battery, 0, detected, f"path_blocked:{blocked_by}", failed_step_index=mission.steps.index(step), current_position=position)
                    scan_objects(step.target_type, segment_start=segment_start)
            elif step.type == "CAPTURE_IMAGE":
                log("image_captured", step.label or "image")
            elif step.type == "HOVER":
                hover_time = step.seconds or 0
                time_sec += hover_time
                battery -= hover_time * 0.01
                log("hover", f"{hover_time:.1f} seconds")
            elif step.type == "RETURN_HOME":
                _, blocked_by = move_to(Point3D(x=mission.home.x, y=mission.home.y, z=position.z))
                if blocked_by:
                    return self._result(False, mission, events, path, time_sec, total_distance, battery, 0, detected, f"path_blocked:{blocked_by}", failed_step_index=mission.steps.index(step), current_position=position)
                log("return_home")
            elif step.type == "LAND":
                _, blocked_by = move_to(Point3D(x=position.x, y=position.y, z=0))
                if blocked_by:
                    return self._result(False, mission, events, path, time_sec, total_distance, battery, 0, detected, f"path_blocked:{blocked_by}", failed_step_index=mission.steps.index(step), current_position=position)
                airborne = False
                log("land")
            elif step.type == "ABORT":
                log("abort", "Mission abort step reached")
                return self._result(False, mission, events, path, time_sec, total_distance, battery, 0, detected, "abort_step_reached", failed_step_index=mission.steps.index(step), current_position=position)

        success = not airborne and position.z == 0
        return self._result(success, mission, events, path, time_sec, total_distance, battery, 0, detected, None if success else "mission_did_not_land", failed_step_index=None, current_position=position)

    def _result(self, success: bool, mission: Mission, events: list[TelemetryEvent], path: list[Point3D], time_sec: float, total_distance: float, battery: float, safety_violations: int, detected: list[str], failure_reason: str | None, failed_step_index: int | None = None, current_position: Point3D | None = None) -> SimulationResult:
        return SimulationResult(success=success, mission_id=mission.mission_id, events=events, path=path, flight_time_sec=round(time_sec, 2), path_length_m=round(total_distance, 2), battery_used_percent=round(100 - battery, 2), safety_violations=safety_violations, detected_objects=detected, failure_reason=failure_reason, failed_step_index=failed_step_index, current_position=current_position or (path[-1] if path else mission.home))

    def _lawnmower(self, area: Area) -> list[Point3D]:
        points: list[Point3D] = []
        y = area.min_y
        direction = 1
        while y <= area.max_y + 1e-9:
            points.append(Point3D(x=area.min_x if direction > 0 else area.max_x, y=y, z=area.altitude_m))
            points.append(Point3D(x=area.max_x if direction > 0 else area.min_x, y=y, z=area.altitude_m))
            y += max(area.spacing_m, 1.0)
            direction *= -1
        return points

    def _distance_to_segment_xy(self, point: Point3D, start: Point3D, end: Point3D) -> float:
        dx = end.x - start.x
        dy = end.y - start.y
        if dx == 0 and dy == 0:
            return point.distance_xy_to(end)
        t = ((point.x - start.x) * dx + (point.y - start.y) * dy) / (dx * dx + dy * dy)
        t = max(0.0, min(1.0, t))
        projection = Point3D(x=start.x + t * dx, y=start.y + t * dy, z=0)
        return point.distance_xy_to(projection)

    def _blocked_by_obstacle(self, mission: Mission, start: Point3D, end: Point3D) -> str | None:
        if max(start.z, end.z) >= 1000:
            return None
        for obstacle in mission.obstacles:
            if max(start.z, end.z) > obstacle.blocks_altitude_below_m:
                continue
            if self._distance_to_segment_xy(obstacle.center, start, end) <= obstacle.radius_m:
                return obstacle.name
        return None
