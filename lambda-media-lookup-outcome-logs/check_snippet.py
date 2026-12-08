import io
import json
from contextlib import redirect_stdout
from types import SimpleNamespace

from lambda_function import lambda_handler


cases = [
    (
        {
            "status": 200,
            "data": {
                "title": "Fixture title",
                "videos": [
                    {
                        "url": "https://assets.example.invalid/video?token=fictional",
                        "headers": {"X-Fixture-Header": "fixture-value"},
                    }
                ],
            },
        },
        "lookup_ok",
        200,
    ),
    ({"status": 200, "data": {"videos": [], "images": []}}, "empty_result", 200),
    ({"status": 429, "msg": "wait"}, "lookup_failed", 429),
    ({"status": 200, "data": {"audios": "malformed"}}, "invalid_envelope", 200),
    ({"status": "200", "data": {}}, "invalid_envelope", None),
    (None, "invalid_envelope", None),
]

for event, outcome, status in cases:
    stdout = io.StringIO()
    with redirect_stdout(stdout):
        result = lambda_handler(event, SimpleNamespace(aws_request_id="test-invocation"))
    assert result == {"outcome": outcome}
    assert json.loads(stdout.getvalue()) == {
        "event": "media_lookup",
        "request_id": "test-invocation",
        "outcome": outcome,
        "upstream_status": status,
    }

print(f"{len(cases)} synthetic Lambda events passed.")
