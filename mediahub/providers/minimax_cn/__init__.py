from . import image, video


def register(registry) -> None:
    registry.register("MiniMax CN", "image.t2i.build", image.build_t2i)
    registry.register("MiniMax CN", "image.i2i.build", image.build_i2i)
    registry.register("MiniMax CN", "image.generate", image.generate)
    registry.register("MiniMax CN", "video.t2v.build", video.build_t2v)
    registry.register("MiniMax CN", "video.i2v.build", video.build_i2v)
    registry.register("MiniMax CN", "video.submit", video.submit)
    registry.register("MiniMax CN", "video.query", video.query)
    registry.register("MiniMax CN", "video.state", video.state)
    registry.register("MiniMax CN", "video.final_url", video.final_url)
