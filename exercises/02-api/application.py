import json
from email.message import Message
from http import HTTPStatus
from typing import BinaryIO

from workflow import build_items


MAX_BODY_BYTES = 4096
Response = tuple[HTTPStatus, dict[str, str], bytes]


def _json_response(status: HTTPStatus, data: object) -> Response:
    body = json.dumps(data).encode("utf-8")
    headers = {"Content-Type": "application/json", "Content-Length": str(len(body))}
    return status, headers, body


def dispatch(path: str, headers: Message, stream: BinaryIO) -> Response:
    if path != "/api/run":
        return _json_response(HTTPStatus.NOT_FOUND, {"error": "Unknown route"})

    if headers.get_content_type() != "application/json":
        return _json_response(
            HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Expected application/json"}
        )

    try:
        length = int(headers.get("Content-Length", "0"))
    except ValueError:
        return _json_response(HTTPStatus.BAD_REQUEST, {"error": "Invalid body length"})

    if length > MAX_BODY_BYTES:
        return _json_response(
            HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Request body too large"}
        )

    if length <= 0:
        return _json_response(HTTPStatus.BAD_REQUEST, {"error": "Expected a request body"})

    body = stream.read(length)
    if len(body) != length:
        return _json_response(HTTPStatus.BAD_REQUEST, {"error": "Incomplete request body"})

    try:
        document = json.loads(body)
    except (ValueError, RecursionError):
        return _json_response(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON"})

    if not isinstance(document, dict) or document.get("action") != "preview":
        return _json_response(HTTPStatus.BAD_REQUEST, {"error": "Unsupported request"})

    return _json_response(HTTPStatus.OK, {"items": build_items()})
