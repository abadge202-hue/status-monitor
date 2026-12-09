import pytest

from config import validate_config


@pytest.mark.parametrize(
    "target_urls, interval_seconds, timeout_seconds, slow_threshold_ms",
    [
        (["https://www.example.com"], 120, 5.0, 500),  # normal config
        (["https://www.example.com"], 120, 119, 500),  # timeout less than interval
        (["https://www.example.com"], 120, 5.0, 4999),  # threshold just under timeout
        (["https://www.example.com"], 120, 0.5, 100),  # smallest valid timeout
        (["https://www.example.com"], 120, 5.0, 1),  # smallest valid threshold
    ],
)
def test_validate_config_valid(
    target_urls, interval_seconds, timeout_seconds, slow_threshold_ms
):
    """validate_config should not raise for valid config values."""
    validate_config(target_urls, interval_seconds, timeout_seconds, slow_threshold_ms)


@pytest.mark.parametrize(
    "target_urls, interval_seconds, timeout_seconds, slow_threshold_ms, expected_message",
    [
        ([], 120, 5.0, 500, r"TARGET_URLS cannot be empty"),  # Empty target URLs
        (
            ["https://www.example.com"],
            0,
            5.0,
            500,
            r"INTERVAL_SECONDS must be a positive",
        ),  # Zero interval
        (
            ["https://www.example.com"],
            -10,
            5.0,
            500,
            r"INTERVAL_SECONDS must be a positive",
        ),  # Negative interval
        (
            ["https://www.example.com"],
            120,
            5.0,
            -100,
            r"SLOW_THRESHOLD_MS must be a positive",
        ),  # Negative slow threshold
        (
            ["https://www.example.com"],
            120,
            0,
            500,
            r"TIMEOUT_SECONDS must be a positive",
        ),  # Zero timeout
        (
            ["https://www.example.com"],
            120,
            -5.0,
            500,
            r"TIMEOUT_SECONDS must be a positive",
        ),  # Negative timeout
        (
            ["https://www.example.com"],
            120,
            5.0,
            0,
            r"SLOW_THRESHOLD_MS must be a positive",
        ),  # Zero slow threshold
        (
            ["https://www.example.com"],
            120,
            120,
            500,
            r"cannot be greater than or equal to INTERVAL_SECONDS",
        ),  # timeout equal to interval
        (
            ["https://www.example.com"],
            120,
            121,
            500,
            r"cannot be greater than or equal to INTERVAL_SECONDS",
        ),  # timeout greater than interval
        (
            ["https://www.example.com"],
            120,
            5.0,
            5000,
            r"cannot be greater than or equal to TIMEOUT_SECONDS",
        ),  # slow threshold equal to timeout
        (
            ["https://www.example.com"],
            120,
            5.0,
            5001,
            r"cannot be greater than or equal to TIMEOUT_SECONDS",
        ),  # slow threshold greater than timeout
    ],
)
def test_validate_config_invalid(
    target_urls, interval_seconds, timeout_seconds, slow_threshold_ms, expected_message
):
    """validate_config should raise ValueError for invalid config values."""
    with pytest.raises(ValueError, match=expected_message):
        validate_config(
            target_urls, interval_seconds, timeout_seconds, slow_threshold_ms
        )
