from ..core.registry import registry
from . import agnes, fliq, happyhorse_bailian_cn, minimax_cn, seed_volcengine, wan_bailian_cn


def register_providers() -> None:
    minimax_cn.register(registry)
    agnes.register(registry)
    seed_volcengine.register(registry)
    wan_bailian_cn.register(registry)
    happyhorse_bailian_cn.register(registry)
    fliq.register(registry)


register_providers()
