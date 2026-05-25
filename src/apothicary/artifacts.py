"""Filesystem artifact workspace for Apothicary runs."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from apothicary.packets import HandoffPacket, ReviewVerdict


class ArtifactWorkspace:
    """Writes per-task audit artifacts without making them Supervisor context."""

    def __init__(self, root: Path | str, task_id: str) -> None:
        self.root = Path(root)
        self.task_id = task_id
        self.run_dir = self.root / ".apothicary" / "runs" / task_id

    def ensure(self) -> None:
        """Create the standard Apothicary run workspace."""

        for relative in (
            "",
            "supervisor",
            "planner",
            "researcher",
            "worker",
            "reviewer",
            "handoffs",
            "evidence/terminal-output",
            "evidence/screenshots",
            "evidence/test-results",
            "deliverables",
            "pause-or-failure",
        ):
            (self.run_dir / relative).mkdir(parents=True, exist_ok=True)

    def path(self, relative: str) -> Path:
        """Return an absolute path inside the run workspace."""

        return self.run_dir / relative

    def write_text(self, relative: str, text: str) -> str:
        """Write text and return a stable artifact reference."""

        target = self.path(relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return self.artifact_ref(target)

    def write_json(self, relative: str, value: Any) -> str:
        """Write JSON and return a stable artifact reference."""

        target = self.path(relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(_jsonable(value), indent=2, sort_keys=True), encoding="utf-8")
        return self.artifact_ref(target)

    def write_packet(self, packet: HandoffPacket) -> str:
        """Write a compact sub-agent packet."""

        filename = f"step-{packet.step:03d}-{packet.from_role.value.lower()}-to-supervisor.json"
        return self.write_json(f"handoffs/{filename}", packet)

    def write_verdict(self, verdict: ReviewVerdict) -> str:
        """Write a reviewer verdict artifact."""

        return self.write_json("reviewer/verdicts.json", verdict)

    def artifact_ref(self, path: Path) -> str:
        """Return a portable artifact path relative to the run directory."""

        return path.relative_to(self.run_dir).as_posix()


def _jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return _jsonable(asdict(value))
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if hasattr(value, "value"):
        return value.value
    return value
