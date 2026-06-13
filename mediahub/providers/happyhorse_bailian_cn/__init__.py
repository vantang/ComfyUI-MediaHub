"""HappyHorse Bailian CN provider registration."""

from . import video


def register(registry) -> None:
    registry.register("HappyHorse Bailian CN", "video.t2v.build", video.build_t2v_payload)
    registry.register("HappyHorse Bailian CN", "video.i2v.build", video.build_i2v_payload)
    registry.register("HappyHorse Bailian CN", "video.r2v.build", video.build_r2v_payload)
    registry.register("HappyHorse Bailian CN", "video.edit.build", video.build_edit_payload)
    registry.register("HappyHorse Bailian CN", "video.submit", video.submit_video)
    registry.register("HappyHorse Bailian CN", "video.query", video.query_video)
    registry.register("HappyHorse Bailian CN", "video.state", video.video_state)
    registry.register("HappyHorse Bailian CN", "video.final_url", video.final_url)
