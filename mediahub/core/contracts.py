from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class MediaRequest:
    provider: str
    operation: str
    payload: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "operation": self.operation,
            "payload": self.payload,
        }


@dataclass(frozen=True)
class MediaJob:
    provider: str
    operation: str
    task_id: str
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "operation": self.operation,
            "task_id": self.task_id,
            "metadata": self.metadata,
        }


@dataclass(frozen=True)
class ImageResult:
    sources: list[tuple[str, str]]
    urls: list[str]
    raw: dict[str, Any]


@dataclass(frozen=True)
class VideoResult:
    path: Path
    url: str
    raw: dict[str, Any]
