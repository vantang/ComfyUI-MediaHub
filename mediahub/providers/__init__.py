from ..core.registry import registry
from . import agnes, minimax_cn


def register_providers() -> None:
    minimax_cn.register(registry)
    agnes.register(registry)


register_providers()
