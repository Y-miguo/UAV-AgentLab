from __future__ import annotations

import json
import mimetypes
import time
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from uav_agentlab.benchmark.evaluator import evaluate_paths
from uav_agentlab.benchmark.model_compare import compare_models
from uav_agentlab.mission_dsl.schema import load_mission
from uav_agentlab.replanning.repair import run_replanning_loop
from uav_agentlab.simulators.mocksim import MockSim
from uav_agentlab.visualization.plot import plot_trajectory


DASHBOARD_HTML = (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")


class DashboardHandler(BaseHTTPRequestHandler):
    project_root: Path

    def log_message(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send_text(DASHBOARD_HTML, "text/html; charset=utf-8")
        elif parsed.path == "/api/tasks":
            self._send_json(self._tasks_payload())
        elif parsed.path == "/api/task":
            self._send_json(self._task_detail(parsed.query))
        elif parsed.path == "/api/results":
            self._send_json(self._results_payload())
        elif parsed.path == "/api/report":
            self._send_json(self._report_payload())
        elif parsed.path == "/api/run":
            self._handle_run(parsed.query)
        elif parsed.path == "/api/replan":
            self._handle_replan(parsed.query)
        elif parsed.path == "/api/eval":
            paths = sorted((self.project_root / "tasks").rglob("*.json"))
            self._send_json(evaluate_paths(paths).model_dump())
        elif parsed.path.startswith("/results/"):
            self._send_file(self.project_root / parsed.path.lstrip("/"))
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/compare":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        specs = [item.strip() for item in payload.get("models", "rule").split(",") if item.strip()]
        rows = compare_models(payload.get("prompt", ""), specs)
        self._send_json({"rows": [row.model_dump() for row in rows]})

    def _handle_run(self, query: str) -> None:
        task = parse_qs(query).get("task", [""])[0]
        mission = load_mission(self._safe_task_path(task))
        result = MockSim().run(mission)
        plot_path = self.project_root / "results" / f"dashboard_run_{int(time.time())}.png"
        plot_trajectory(mission, result, plot_path)
        self._send_json({"task": task, "result": result.model_dump(), "plot_url": "/" + str(plot_path.relative_to(self.project_root)).replace("\\", "/") + "?"})

    def _handle_replan(self, query: str) -> None:
        task = parse_qs(query).get("task", [""])[0]
        mission = load_mission(self._safe_task_path(task))
        report = run_replanning_loop(mission, max_attempts=3, strategy="hybrid")
        plot_path = self.project_root / "results" / f"dashboard_replan_{int(time.time())}.png"
        plot_trajectory(report.final_mission, report.final_result, plot_path)
        data = report.model_dump()
        data["plot_url"] = "/" + str(plot_path.relative_to(self.project_root)).replace("\\", "/") + "?"
        self._send_json(data)

    def _tasks_payload(self) -> dict:
        task_root = self.project_root / "tasks"
        tasks = []
        for path in sorted(task_root.rglob("*.json")):
            relative = str(path.relative_to(self.project_root)).replace("\\", "/")
            suite = path.parent.name
            try:
                mission = load_mission(path)
                tasks.append({"path": relative, "suite": suite, "mission_id": mission.mission_id, "objective": mission.objective, "steps": len(mission.steps), "objects": len(mission.objects), "obstacles": len(mission.obstacles)})
            except Exception as exc:
                tasks.append({"path": relative, "suite": suite, "mission_id": path.stem, "objective": str(exc), "steps": 0, "objects": 0, "obstacles": 0})
        suites = []
        for folder in sorted(task_root.iterdir()):
            if folder.is_dir():
                suites.append({"name": folder.name, "count": len(list(folder.glob("*.json")))})
        return {"tasks": tasks, "suites": suites}

    def _task_detail(self, query: str) -> dict:
        task = parse_qs(query).get("task", [""])[0]
        mission = load_mission(self._safe_task_path(task))
        return mission.model_dump()

    def _results_payload(self) -> dict:
        result_root = self.project_root / "results"
        items = []
        for path in sorted(result_root.glob("*.json"), key=lambda item: item.stat().st_mtime, reverse=True)[:20]:
            items.append({"name": path.name, "path": str(path.relative_to(self.project_root)).replace("\\", "/"), "size": path.stat().st_size, "modified": int(path.stat().st_mtime)})
        images = []
        image_paths = list(result_root.glob("*.png"))
        paper_root = self.project_root / "paper" / "experiments"
        if paper_root.exists():
            image_paths.extend(paper_root.glob("*.png"))
        for path in sorted(image_paths, key=lambda item: item.stat().st_mtime, reverse=True)[:18]:
            images.append({"name": path.name, "url": "/" + str(path.relative_to(self.project_root)).replace("\\", "/"), "size": path.stat().st_size})
        return {"json": items, "images": images}

    def _report_payload(self) -> dict:
        candidates = ["phase4_report.md", "phase3_report.md", "phase2_report.md"]
        for name in candidates:
            path = self.project_root / "results" / name
            if path.exists():
                return {"name": name, "content": path.read_text(encoding="utf-8")}
        return {"name": None, "content": "No report generated yet."}

    def _safe_task_path(self, task: str) -> Path:
        candidate = (self.project_root / task).resolve()
        task_root = (self.project_root / "tasks").resolve()
        if task_root not in candidate.parents or candidate.suffix != ".json":
            raise ValueError("Invalid task path")
        return candidate

    def _send_json(self, data: object) -> None:
        self._send_text(json.dumps(data, ensure_ascii=False, indent=2), "application/json; charset=utf-8")

    def _send_text(self, text: str, content_type: str) -> None:
        encoded = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _send_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(404)
            return
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def create_handler(project_root: Path) -> type[DashboardHandler]:
    return type("ConfiguredDashboardHandler", (DashboardHandler,), {"project_root": project_root.resolve()})


def run_dashboard(project_root: str | Path = ".", host: str = "127.0.0.1", port: int = 8765) -> None:
    root = Path(project_root).resolve()
    server = ThreadingHTTPServer((host, port), create_handler(root))
    print(f"UAV-AgentLab dashboard running at http://{host}:{port}")
    server.serve_forever()



