import time
from datetime import datetime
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


def run_round(
    target_urls: list[str], timeout_seconds: float
) -> list[tuple[str, CheckResult, float | None]]:
    """Run a round of checks on all target URLs and return the results."""
    results = []
    for url in target_urls:
        result, response_time = check_target(url, timeout_seconds)
        results.append((url, result, response_time))
    return results


def run_loop(
    target_urls: list[str],
    timeout_seconds: float,
    interval_seconds: float,
    max_rounds: int | None = None,
) -> None:
    """Run a loop of checks on all target URLs until max_rounds is reached. If max_rounds is None, run forever."""
    if max_rounds is not None and max_rounds < 1:
        raise ValueError(f"max_rounds must be at least 1, got {max_rounds}")
    rounds_completed = 0
    while True:
        print(format_round_header(datetime.now()))
        results = run_round(target_urls, timeout_seconds)
        for url, result, response_time in results:
            print(format_result(url, result, response_time))
        rounds_completed += 1
        if max_rounds is not None and rounds_completed >= max_rounds:
            break
        time.sleep(interval_seconds)


def format_result(url: str, result: CheckResult, response_time: float | None) -> str:
    """Format a single check result as a string."""
    time_text = "N/A" if response_time is None else f"{response_time:.0f} ms"
    return f"{url}: {result.value} (Response Time: {time_text})"


def format_round_header(now: datetime) -> str:
    """Format the header for a round of checks."""
    return f"--- Started at {now.strftime('%Y-%m-%d %H:%M:%S')} ---"


if __name__ == "__main__":
    validate_config(TARGET_URLS, INTERVAL_SECONDS, TIMEOUT_SECONDS, SLOW_THRESHOLD_MS)
    try:
        run_loop(TARGET_URLS, TIMEOUT_SECONDS, INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("Monitor stopped by user.")
