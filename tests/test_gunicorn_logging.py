import json
import logging
from pathlib import Path
from runpy import run_path

import pytest

GUNICORN_CONFIG = Path(__file__).resolve().parents[1] / "gunicorn.conf.py"


def _access_log_record(args: dict[str, str]) -> logging.LogRecord:
    return logging.LogRecord(
        "gunicorn.access",
        logging.INFO,
        "",
        0,
        "",
        (args,),
        None,
    )


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/healthz", False),
        ("/healthz/", False),
        ("/readiness", False),
        ("/readiness/", False),
        ("/api", True),
    ],
)
def test_gunicorn_access_log_filter(path: str, expected: bool):
    log_config = run_path(str(GUNICORN_CONFIG))["logconfig_dict"]
    filter_config = log_config["filters"]["health_checks"]
    access_log_filter = filter_config["()"](
        ignored_paths=filter_config["ignored_paths"],
        match_trailing_slash=filter_config["match_trailing_slash"],
    )

    assert access_log_filter.filter(_access_log_record({"U": path})) is expected


def test_gunicorn_access_log_uses_forwarded_request_header():
    log_config = run_path(str(GUNICORN_CONFIG))["logconfig_dict"]
    formatter = log_config["formatters"]["json_access"]["()"]()

    # Gunicorn access-log atoms: https://gunicorn.org/reference/settings/#access_log_format
    record = _access_log_record(
        {
            "t": "[16/Dec/2026:14:00:00 +0000]",
            "U": "/api",
            "q": "",
            "h": "10.0.0.5",
            "{x-forwarded-for}i": "203.0.113.8",
            "{x-forwarded-for}o": "-",
            "{x-request-id}o": "request-id",
            "u": "-",
            "B": "10",
            "L": "0.01",
            "s": "200",
            "{http_host}e": "example.test",
            "H": "HTTP/1.1",
            "m": "GET",
            "{content_length}e": "-",
            "{http_referer}e": "-",
            "a": "test-agent",
        }
    )

    assert json.loads(formatter.format(record))["x_forwarded_for"] == "203.0.113.8"
