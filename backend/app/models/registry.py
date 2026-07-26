"""Model artifact registry, lazy loaders, GPU detection, and health checks."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from app.core.config import settings


@dataclass(frozen=True)
class ModelDescriptor:
    """Versioned registered model artifact metadata."""

    name: str
    version: str
    path: Path


class ModelRegistry:
    """Register model loaders and instantiate them once on first use."""

    def __init__(self, root: Path | None = None) -> None:
        self._root = root or Path(settings.model_registry_path)
        self._loaders: dict[str, Callable[[], Any]] = {}
        self._instances: dict[str, Any] = {}

    def register(self, descriptor: ModelDescriptor, loader: Callable[[], Any]) -> None:
        """Register a versioned lazy loader."""
        self._loaders[f"{descriptor.name}:{descriptor.version}"] = loader

    def get(self, name: str, version: str) -> Any:
        """Lazily load and cache a registered model instance."""
        key = f"{name}:{version}"
        if key not in self._instances:
            self._instances[key] = self._loaders[key]()
        return self._instances[key]

    def health(self) -> dict[str, str]:
        """Report registration and load status without forcing model load."""
        return {
            key: "loaded" if key in self._instances else "registered"
            for key in self._loaders
        }

    @staticmethod
    def gpu_available() -> bool:
        """Return whether PyTorch sees a CUDA-capable device."""
        try:
            import torch

            return bool(torch.cuda.is_available())
        except ImportError:
            return False
