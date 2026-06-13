from ..core.registry import registry
from . import agnes, minimax_cn, seed_volcengine


def register_providers() -> None:
    minimax_cn.register(registry)
    agnes.register(registry)
    seed_volcengine.register(registry)


register_providers()
