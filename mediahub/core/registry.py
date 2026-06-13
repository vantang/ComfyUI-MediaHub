from collections.abc import Callable
from typing import Any


class ProviderRegistry:
    def __init__(self):
        self._adapters: dict[tuple[str, str], Callable[..., Any]] = {}

    def register(self, provider: str, operation: str, adapter: Callable[..., Any]) -> None:
        self._adapters[(provider, operation)] = adapter

    def call(self, provider: str, operation: str, **kwargs):
        try:
            adapter = self._adapters[(provider, operation)]
        except KeyError as exc:
            raise ValueError(
                f"No adapter registered for provider={provider!r}, operation={operation!r}"
            ) from exc
        return adapter(**kwargs)


registry = ProviderRegistry()
