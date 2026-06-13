from ...core.contracts import MediaJob
from ...minimax_cn import (
    build_i2v_payload,
    build_t2v_payload,
    query_t2v_task,
    retrieve_video_download_url,
    submit_t2v_task,
)


def build_t2v(**kwargs) -> dict:
    return build_t2v_payload(**kwargs)


def build_i2v(**kwargs) -> dict:
    return build_i2v_payload(**kwargs)


def submit(api_key: str, payload: dict) -> MediaJob:
    return MediaJob("MiniMax CN", "video.resolve", submit_t2v_task(api_key, payload))


def query(api_key: str, job: MediaJob) -> dict:
    return query_t2v_task(api_key, job.task_id)


def state(raw: dict) -> str:
    if raw.get("status") == "Success":
        return "completed"
    if raw.get("status") == "Fail":
        return "failed"
    return "pending"


def final_url(api_key: str, job: MediaJob, raw: dict) -> str:
    file_id = raw.get("file_id")
    if not file_id:
        raise RuntimeError("MiniMax CN completed video response did not contain file_id")
    return retrieve_video_download_url(api_key, str(file_id))
