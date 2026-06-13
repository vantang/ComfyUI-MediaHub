import pytest

from mediahub.core.contracts import MediaJob, MediaRequest
from mediahub.core.registry import ProviderRegistry


def test_media_contracts_never_serialize_api_keys():
    request = MediaRequest("Agnes", "image.generate", {"prompt": "cat"})
    job = MediaJob("Agnes", "video.resolve", "task-1", {"video_id": "video-1"})

    assert "api_key" not in request.to_dict()
    assert "api_key" not in job.to_dict()


def test_registry_dispatches_by_provider_and_operation():
    registry = ProviderRegistry()
    registry.register("Agnes", "image.generate", lambda **kwargs: kwargs["value"])

    assert registry.call("Agnes", "image.generate", value=42) == 42


def test_registry_reports_missing_adapter():
    with pytest.raises(ValueError, match="No adapter registered"):
        ProviderRegistry().call("Missing", "image.generate")

