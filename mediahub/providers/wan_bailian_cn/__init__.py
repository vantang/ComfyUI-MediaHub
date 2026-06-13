"""Wan Bailian CN provider registration."""

from . import image, video


def register(registry) -> None:
    registry.register("Wan Bailian CN", "image.t2i.build", image.build_t2i_payload)
    registry.register("Wan Bailian CN", "image.i2i.build", image.build_i2i_payload)
    registry.register("Wan Bailian CN", "image.generate", image.generate_adapter)
    registry.register("Wan Bailian CN", "video.t2v.build", video.build_t2v_payload)
    registry.register("Wan Bailian CN", "video.i2v.build", video.build_i2v_payload)
    registry.register("Wan Bailian CN", "video.r2v.build", video.build_r2v_payload)
    registry.register("Wan Bailian CN", "video.edit.build", video.build_edit_payload)
    registry.register("Wan Bailian CN", "video.submit", video.submit_video)
    registry.register("Wan Bailian CN", "video.query", video.query_video)
    registry.register("Wan Bailian CN", "video.state", video.video_state)
    registry.register("Wan Bailian CN", "video.final_url", video.final_url)
