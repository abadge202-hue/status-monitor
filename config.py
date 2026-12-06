INTERVAL_SECONDS = 120
SLOW_THRESHOLD_MS = 500
TIMEOUT_SECONDS = 5.0
TARGET_URLS = [
    "https://www.google.com",
    "https://www.github.com",
    "https://www.riotgames.com",
]


def validate_config(target_urls: list[str], interval_seconds: float) -> None:
    """Check config values at startup; raise ValueError if any are invalid."""
    if not target_urls:
        raise ValueError("TARGET_URLS cannot be empty")
    if interval_seconds <= 0:
        raise ValueError(
            f"INTERVAL_SECONDS must be a positive number, got {interval_seconds}"
        )
