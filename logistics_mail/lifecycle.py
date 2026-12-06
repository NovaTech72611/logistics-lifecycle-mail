from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    recipient: str
    event: str
    tracking_number: str
    pod_file_name: str | None = None
    exception_note: str | None = None


TEMPLATES = {
    "delivered": ("shipment-delivered", "Shipment delivered", "Your shipment {{tracking_number}} was delivered."),
    "exception": ("shipment-exception", "Shipment exception", "Shipment {{tracking_number}} needs attention: {{exception_note}}"),
}


def template_for(event: ShipmentEvent) -> tuple[str, str, str]:
    if event.exception_note:
        return TEMPLATES["exception"]
    return TEMPLATES["delivered"]


def send_lifecycle_mail(client: InfraiClient, event: ShipmentEvent, template_id: str) -> dict[str, Any]:
    name, _, _ = template_for(event)
    if not template_id:
        raise ValueError(f"template id required for {name}")
    variables = {"tracking_number": event.tracking_number, "shipment_id": event.shipment_id}
    if event.pod_file_name:
        variables["pod_file_name"] = event.pod_file_name
    if event.exception_note:
        variables["exception_note"] = event.exception_note
    return client.send(event.recipient, template_id, variables, f"shipment:{event.shipment_id}:{event.event}")
