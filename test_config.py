import pytest

from config import validate_config


def test_validate_config_valid():
    """validate_config should not raise for valid config values."""
    validate_config(["https://www.example.com"], 60)


@pytest.mark.parametrize(
    "target_urls, interval_seconds",
    [
        ([], 60),  # Empty target URLs
        (["https://www.example.com"], 0),  # Zero interval
        (["https://www.example.com"], -10),  # Negative interval
    ],
)
def test_validate_config_invalid(target_urls, interval_seconds):
    """validate_config should raise ValueError for invalid config values."""
    with pytest.raises(ValueError):
        validate_config(target_urls, interval_seconds)
