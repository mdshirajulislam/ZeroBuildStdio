"""Shared test helpers for mocking HTTP request handlers in ZeroBuildStdio."""

import io
import json
from unittest.mock import MagicMock


def make_mock_handler(body=None, path="/"):
    """Create a lightweight mock mimicking http.server.BaseHTTPRequestHandler.

    Args:
        body: Optional dict/list to serialize as the JSON request body.
        path: Request URL path string.

    Returns:
        A MagicMock configured with headers, rfile, wfile, and response capture helpers.
    """
    handler = MagicMock()
    handler.path = path
    handler.wfile = io.BytesIO()
    handler.sent_status = None
    handler.sent_headers = {}

    if body is not None:
        raw_bytes = json.dumps(body).encode("utf-8")
        handler.headers = {"Content-Length": str(len(raw_bytes))}
        handler.rfile = io.BytesIO(raw_bytes)
    else:
        handler.headers = {"Content-Length": "0"}
        handler.rfile = io.BytesIO(b"")

    def capture_status(code, message=None):
        handler.sent_status = code

    def capture_header(key, value):
        handler.sent_headers[key] = value

    handler.send_response.side_effect = capture_status
    handler.send_header.side_effect = capture_header
    return handler


def get_json_response(handler):
    """Extract (status_code, parsed_json_dict) from a mocked handler."""
    raw = handler.wfile.getvalue().decode("utf-8")
    return handler.sent_status, json.loads(raw)
