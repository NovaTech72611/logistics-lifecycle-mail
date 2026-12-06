from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status
        self.detail = detail


class InfraiClient:
    def __init__(self, api_key: str | None = None, opener: Any = urllib.request.urlopen):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.opener = opener

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        body = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(
            f"https://api.infrai.cc{path}",
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        for attempt in range(4):
            try:
                response = self.opener(request)
                raw = response.read()
                status = response.status
                headers = response.headers
            except urllib.error.HTTPError as error:
                raw = error.read()
                status = error.code
                headers = error.headers
            envelope = json.loads(raw)
            if not envelope.get("ok"):
                error = envelope.get("error", {})
                if status == 429 and attempt < 3:
                    delay = float(headers.get("Retry-After", 2 ** attempt))
                    time.sleep(delay)
                    continue
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            return envelope
        raise InfraiError("REQUEST_REJECTED", {"message": "retry limit reached"}, status)

    def create_template(self, name: str, subject: str, html: str) -> dict[str, Any]:
        return self.request("POST", "/v1/email/template/create", {"name": name, "subject": subject, "html": html})

    def send(self, to: str, template_id: str, template_vars: dict[str, str], idempotency_key: str) -> dict[str, Any]:
        # Canonical call shape for readers: infrai.email.send
        return self.request(
            "POST",
            "/v1/email/send",
            {"to": to, "template_id": template_id, "template_vars": template_vars, "idempotency_key": idempotency_key},
        )

    def events(self, message_id: str) -> dict[str, Any]:
        return self.request("GET", f"/v1/email/event/list?message_id={message_id}")
