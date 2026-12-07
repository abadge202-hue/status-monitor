INTERVAL_SECONDS = 120
SLOW_THRESHOLD_MS = 500
TIMEOUT_SECONDS = 5.0
TARGET_URLS = [
    "https://www.google.com",
    "https://www.github.com",
    "https://www.riotgames.com",
]


def validate_config(
    target_urls: list[str],
    interval_seconds: float,
    timeout_seconds: float,
    slow_threshold_ms: float,
) -> None:
    """Check config values at startup; raise ValueError if any are invalid."""
    if not target_urls:
        raise ValueError("TARGET_URLS cannot be empty")
    if interval_seconds <= 0:
        raise ValueError(
            f"INTERVAL_SECONDS must be a positive number, got {interval_seconds}"
        )
    if timeout_seconds <= 0:
        raise ValueError(
            f"TIMEOUT_SECONDS must be a positive number, got {timeout_seconds}"
        )
    if slow_threshold_ms <= 0:
        raise ValueError(
            f"SLOW_THRESHOLD_MS must be a positive number, got {slow_threshold_ms}"
        )
    if timeout_seconds >= interval_seconds:
        raise ValueError(
            f"TIMEOUT_SECONDS ({timeout_seconds}) cannot be greater than or equal to INTERVAL_SECONDS ({interval_seconds})"
        )
    if slow_threshold_ms >= timeout_seconds * 1000:
        raise ValueError(
            f"SLOW_THRESHOLD_MS ({slow_threshold_ms}) cannot be greater than or equal to TIMEOUT_SECONDS ({timeout_seconds})"
        )
