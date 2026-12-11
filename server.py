#!/usr/bin/env python3
"""Static development server with a small local Phosphor feedback archive."""

import base64
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FEEDBACK_ROOT = Path(os.environ.get("PHOSPHOR_FEEDBACK_DIR", str(ROOT / "feedback"))).resolve()
INDEX_PATH = FEEDBACK_ROOT / "feedback.jsonl"
MAX_BODY_BYTES = 24 * 1024 * 1024
DATA_URL_RE = re.compile(r"^data:image/png;base64,([A-Za-z0-9+/=\r\n]+)$")


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def atomic_write(path, data, binary=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = "wb" if binary else "w"
    kwargs = {} if binary else {"encoding": "utf-8"}
    with tempfile.NamedTemporaryFile(mode, dir=str(path.parent), delete=False, **kwargs) as handle:
        handle.write(data)
        temp_path = Path(handle.name)
    os.replace(temp_path, path)


def load_records():
    records = []
    if not INDEX_PATH.exists():
        return records
    for line in INDEX_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records


def write_records(records):
    body = "".join(canonical(record) + "\n" for record in records)
    atomic_write(INDEX_PATH, body)


def summary(records=None):
    records = load_records() if records is None else records
    kept = sum(record.get("vote") == "keep" for record in records)
    passed = sum(record.get("vote") == "pass" for record in records)
    return {"kept": kept, "passed": passed, "total": len(records)}


class PhosphorHandler(SimpleHTTPRequestHandler):
    server_version = "PhosphorLocal/1.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, payload, status=HTTPStatus.OK):
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/feedback/summary":
            self.send_json(summary())
            return
        super().do_GET()

    def do_POST(self):
        if self.path != "/api/feedback":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json({"error": "Invalid content length."}, HTTPStatus.BAD_REQUEST)
            return
        if length <= 0 or length > MAX_BODY_BYTES:
            self.send_json({"error": "Feedback payload is empty or too large."}, HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
            return

        try:
            payload = json.loads(self.rfile.read(length))
            vote = payload["vote"]
            settings = payload["settings"]
            image_data = payload["image"]
            context = payload.get("context", {})
        except (json.JSONDecodeError, KeyError, TypeError):
            self.send_json({"error": "Invalid feedback payload."}, HTTPStatus.BAD_REQUEST)
            return

        if vote not in {"keep", "pass"} or not isinstance(settings, dict) or not isinstance(context, dict):
            self.send_json({"error": "Invalid vote or settings."}, HTTPStatus.BAD_REQUEST)
            return
        match = DATA_URL_RE.match(image_data) if isinstance(image_data, str) else None
        if not match:
            self.send_json({"error": "Expected a PNG data URL."}, HTTPStatus.BAD_REQUEST)
            return
        try:
            png_bytes = base64.b64decode(match.group(1), validate=True)
        except ValueError:
            self.send_json({"error": "PNG data is malformed."}, HTTPStatus.BAD_REQUEST)
            return
        if not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            self.send_json({"error": "Image is not a PNG."}, HTTPStatus.BAD_REQUEST)
            return

        signature = hashlib.sha256(canonical(settings).encode("utf-8")).hexdigest()
        record_dir = FEEDBACK_ROOT / signature
        records = load_records()
        existing = next((record for record in records if record.get("id") == signature), None)
        now = utc_now()
        created_at = existing.get("createdAt", now) if existing else now
        record = {
            "id": signature,
            "vote": vote,
            "createdAt": created_at,
            "updatedAt": now,
            "image": f"{signature}/current.png",
            "metadata": f"{signature}/metadata.json",
            "settings": settings,
            "context": context,
        }
        if existing:
            records[records.index(existing)] = record
        else:
            records.append(record)

        atomic_write(record_dir / "current.png", png_bytes, binary=True)
        atomic_write(record_dir / "metadata.json", json.dumps(record, indent=2, ensure_ascii=False) + "\n")
        write_records(records)
        self.send_json({"record": record, "updated": bool(existing), "summary": summary(records)})


def main():
    port = int(os.environ.get("PORT", "8978"))
    server = ThreadingHTTPServer(("", port), PhosphorHandler)
    print(f"Phosphor available at http://localhost:{port}")
    print(f"Feedback archive: {FEEDBACK_ROOT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
