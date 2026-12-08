import json


def classify_response(response: object) -> tuple[str, int | None]:
    if not isinstance(response, dict):
        return "invalid_envelope", None
    status = response.get("status")
    if type(status) is not int or not 100 <= status <= 599:
        return "invalid_envelope", None
    if status != 200:
        return "lookup_failed", status

    data = response.get("data")
    if not isinstance(data, dict):
        return "invalid_envelope", status

    media = [data.get(name, []) for name in ("images", "videos", "audios")]
    if any(not isinstance(items, list) for items in media):
        return "invalid_envelope", status
    return ("lookup_ok" if any(media) else "empty_result"), status


def lambda_handler(event, context):
    outcome, upstream_status = classify_response(event)
    entry = {
        "event": "media_lookup",
        "request_id": context.aws_request_id,
        "outcome": outcome,
        "upstream_status": upstream_status,
    }
    print(json.dumps(entry))
    return {"outcome": outcome}
