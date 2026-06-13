from . import image_21, video_20


def register(registry) -> None:
    registry.register("Agnes", "image.t2i.build", image_21.build_t2i_payload)
    registry.register("Agnes", "image.i2i.build", image_21.build_i2i_payload)
    registry.register("Agnes", "image.generate", image_21.generate_adapter)
    registry.register("Agnes", "video.build", video_20.build_video_payload)
    registry.register("Agnes", "video.submit", video_20.submit_video)
    registry.register("Agnes", "video.query", video_20.query_video)
    registry.register("Agnes", "video.state", video_20.video_state)
    registry.register("Agnes", "video.final_url", video_20.final_url)
