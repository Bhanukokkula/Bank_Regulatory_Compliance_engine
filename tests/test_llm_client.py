from unittest.mock import MagicMock, patch

import pytest

from covenant.llm.client import LLMClient, QuotaExceededError


class FakeResponse:
    def __init__(self, text: str):
        self.text = text


def test_generate_caches_to_disk(tmp_path):
    client = LLMClient(cache_dir=tmp_path)
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = FakeResponse("hello world")

    with patch.object(LLMClient, "_get_client", return_value=fake_client):
        result1 = client.generate("a prompt")
        result2 = client.generate("a prompt")  # should hit cache, not call again

    assert result1 == "hello world"
    assert result2 == "hello world"
    fake_client.models.generate_content.assert_called_once()


def test_generate_uses_cache_across_client_instances(tmp_path):
    client1 = LLMClient(cache_dir=tmp_path)
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = FakeResponse("cached value")
    with patch.object(LLMClient, "_get_client", return_value=fake_client):
        client1.generate("same prompt")

    client2 = LLMClient(cache_dir=tmp_path)
    with patch.object(
        LLMClient, "_get_client", side_effect=AssertionError("should not call the API")
    ):
        result = client2.generate("same prompt")
    assert result == "cached value"


def test_quota_error_stops_immediately_no_retry(tmp_path):
    client = LLMClient(cache_dir=tmp_path)
    fake_client = MagicMock()
    rate_limit_error = RuntimeError("429 RESOURCE_EXHAUSTED: quota exceeded for this model")
    fake_client.models.generate_content.side_effect = rate_limit_error

    with patch.object(LLMClient, "_get_client", return_value=fake_client):
        with pytest.raises(QuotaExceededError) as exc_info:
            client.generate("a prompt that triggers quota error")

    assert exc_info.value.where == "LLMClient.generate"
    # must call the API exactly once - no silent retries
    fake_client.models.generate_content.assert_called_once()


def test_non_quota_errors_propagate_unmodified(tmp_path):
    client = LLMClient(cache_dir=tmp_path)
    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = ValueError("some unrelated bug")

    with patch.object(LLMClient, "_get_client", return_value=fake_client):
        with pytest.raises(ValueError):
            client.generate("a prompt")
