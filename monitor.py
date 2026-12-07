import time
from enum import Enum

import requests

from config import (
    INTERVAL_SECONDS,
    SLOW_THRESHOLD_MS,
    TARGET_URLS,
    TIMEOUT_SECONDS,
    validate_config,
)


class CheckResult(Enum):
    UP = "up"
    DOWN = "down"
    TIMEOUT = "timeout"


def check_target(url: str, timeout: float) -> tuple[CheckResult, float | None]:
    """Check one URL; return (result, response time in ms, or None if it failed)."""
    start_time = time.perf_counter()
    try:
        response = requests.get(url, timeout=timeout)
        response_time = round((time.perf_counter() - start_time) * 1000, 1)
        if response.ok:
            return CheckResult.UP, response_time
        else:
            return CheckResult.DOWN, response_time
    except requests.exceptions.Timeout:
        return CheckResult.TIMEOUT, None
    except requests.exceptions.RequestException:
        return CheckResult.DOWN, None


if __name__ == "__main__":
    validate_config(TARGET_URLS, INTERVAL_SECONDS, TIMEOUT_SECONDS, SLOW_THRESHOLD_MS)
    for url in TARGET_URLS:
        result, response_time = check_target(url, TIMEOUT_SECONDS)
        print(f"{url}: {result.value} (Response Time: {response_time} ms)")
