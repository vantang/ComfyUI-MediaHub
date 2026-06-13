"""Seed Volcengine provider registration."""

from . import image, video


def register(registry) -> None:
    registry.register("Seed Volcengine", "image.t2i.build", image.build_t2i_payload)
    registry.register("Seed Volcengine", "image.i2i.build", image.build_i2i_payload)
    registry.register("Seed Volcengine", "image.generate", image.generate_adapter)
    registry.register("Seed Volcengine", "video.t2v.build", video.build_t2v_payload)
    registry.register("Seed Volcengine", "video.i2v.build", video.build_i2v_payload)
    registry.register("Seed Volcengine", "video.submit", video.submit_video)
    registry.register("Seed Volcengine", "video.query", video.query_video)
    registry.register("Seed Volcengine", "video.state", video.video_state)
    registry.register("Seed Volcengine", "video.final_url", video.final_url)
