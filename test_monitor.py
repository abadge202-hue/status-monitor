from datetime import datetime

import pytest
import requests

import monitor
from monitor import CheckResult, check_target


class FakeResponse:
    ok = True


class FakeErrorResponse:
    ok = False


def test_check_target_up(monkeypatch):
    def fake_get(url, timeout):
        return FakeResponse()

    monkeypatch.setattr(requests, "get", fake_get)

    result, response_time = check_target("https://example.com", 5)

    assert result == CheckResult.UP
    assert response_time is not None


def test_check_target_timeout(monkeypatch):
    def fake_get(url, timeout):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(requests, "get", fake_get)

    result, response_time = check_target("https://example.com", 5)

    assert result == CheckResult.TIMEOUT
    assert response_time is None


def test_check_target_down_connection_error(monkeypatch):
    def fake_get(url, timeout):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(requests, "get", fake_get)

    result, response_time = check_target("https://example.com", 5)

    assert result == CheckResult.DOWN
    assert response_time is None


def test_check_target_down_with_non_ok_response(monkeypatch):
    class FakeErrorResponse:
        ok = False

    def fake_get(url, timeout):
        return FakeErrorResponse()

    monkeypatch.setattr(requests, "get", fake_get)

    result, response_time = check_target("https://example.com", 5)

    assert result == CheckResult.DOWN
    assert response_time is not None


def test_run_round_with_mixed_results(monkeypatch):
    def fake_check_target(url, timeout_seconds):
        if url == "https://up.example.com":
            return CheckResult.UP, 142.3
        return CheckResult.TIMEOUT, None

    monkeypatch.setattr(monitor, "check_target", fake_check_target)

    target_urls = ["https://up.example.com", "https://slow.example.com"]
    results = monitor.run_round(target_urls, 5.0)

    assert results == [
        ("https://up.example.com", CheckResult.UP, 142.3),
        ("https://slow.example.com", CheckResult.TIMEOUT, None),
    ]


def test_run_loop_two_rounds_sleeps_once(monkeypatch):
    sleep_calls = []
    rounds = []

    def fake_run_round(target_urls, timeout_seconds):
        rounds.append(target_urls)
        return [
            ("https://up.example.com", CheckResult.UP, 142.3),
            ("https://slow.example.com", CheckResult.TIMEOUT, None),
        ]

    monkeypatch.setattr(monitor, "run_round", fake_run_round)

    def fake_sleep(seconds):
        sleep_calls.append(seconds)

    monkeypatch.setattr(monitor.time, "sleep", fake_sleep)

    target_urls = ["https://up.example.com", "https://slow.example.com"]
    monitor.run_loop(target_urls, 5.0, 120, max_rounds=2)

    assert rounds == [target_urls, target_urls]
    assert sleep_calls == [120]


def test_run_loop_one_round_no_sleep(monkeypatch):
    sleep_calls = []
    rounds = []

    def fake_run_round(target_urls, timeout_seconds):
        rounds.append(target_urls)
        return [
            ("https://up.example.com", CheckResult.UP, 142.3),
            ("https://slow.example.com", CheckResult.TIMEOUT, None),
        ]

    monkeypatch.setattr(monitor, "run_round", fake_run_round)

    def fake_sleep(seconds):
        sleep_calls.append(seconds)

    monkeypatch.setattr(monitor.time, "sleep", fake_sleep)

    target_urls = ["https://up.example.com", "https://slow.example.com"]
    monitor.run_loop(target_urls, 5.0, 120, max_rounds=1)

    assert rounds == [target_urls]
    assert sleep_calls == []


@pytest.mark.parametrize("max_rounds", [0, -1])
def test_run_loop_rejects_invalid_max_rounds(monkeypatch, max_rounds):
    monkeypatch.setattr(monitor, "run_round", lambda target_urls, timeout_seconds: [])
    monkeypatch.setattr(monitor.time, "sleep", lambda seconds: None)

    with pytest.raises(ValueError, match="max_rounds"):
        monitor.run_loop(["https://example.com"], 5.0, 120, max_rounds=max_rounds)


@pytest.mark.parametrize(
    "url, result, response_time, expected",
    [
        (
            "https://example.com",
            CheckResult.UP,
            142.3,
            "https://example.com: up (Response Time: 142 ms)",
        ),
        (
            "https://example.com",
            CheckResult.DOWN,
            200.0,
            "https://example.com: down (Response Time: 200 ms)",
        ),
        (
            "https://example.com",
            CheckResult.TIMEOUT,
            None,
            "https://example.com: timeout (Response Time: N/A)",
        ),
        (
            "https://example.com",
            CheckResult.UP,
            0.0,
            "https://example.com: up (Response Time: 0 ms)",
        ),
        (
            "https://example.com",
            CheckResult.UP,
            143.6,
            "https://example.com: up (Response Time: 144 ms)",
        ),
        (
            "https://example.com",
            CheckResult.UP,
            200.5,
            "https://example.com: up (Response Time: 200 ms)",
        ),
        (
            "https://example.com",
            CheckResult.UP,
            201.5,
            "https://example.com: up (Response Time: 202 ms)",
        ),
    ],
)
def test_format_result(url, result, response_time, expected):
    assert monitor.format_result(url, result, response_time) == expected


@pytest.mark.parametrize(
    "now, expected",
    [
        (datetime(2026, 1, 5, 9, 5, 3), "--- Started at 2026-01-05 09:05:03 ---"),
        (datetime(2026, 12, 11, 16, 21, 0), "--- Started at 2026-12-11 16:21:00 ---"),
        (datetime(2026, 1, 1, 0, 0, 0), "--- Started at 2026-01-01 00:00:00 ---"),
    ],
)
def test_format_round_header(now, expected):
    assert monitor.format_round_header(now) == expected
