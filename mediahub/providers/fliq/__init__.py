from . import common, image, video


def register(registry) -> None:
    registry.register("Fliq", "media.urls", common.urls)
    registry.register("Fliq", "image.options", image.options)
    registry.register("Fliq", "image.t2i.build", image.build_t2i)
    registry.register("Fliq", "image.i2i.build", image.build_i2i)
    registry.register("Fliq", "image.generate", image.generate)
    registry.register("Fliq", "video.options", video.options)
    registry.register("Fliq", "video.t2v.build", video.build_t2v)
    registry.register("Fliq", "video.i2v.build", video.build_i2v)
    registry.register("Fliq", "video.r2v.build", video.build_r2v)
    registry.register("Fliq", "video.submit", video.submit)
    registry.register("Fliq", "video.query", video.query)
    registry.register("Fliq", "video.state", video.state)
    registry.register("Fliq", "video.final_url", video.final_url)
