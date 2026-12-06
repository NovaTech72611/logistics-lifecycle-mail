import os

from logistics_mail.infrai_client import InfraiClient
from logistics_mail.lifecycle import ShipmentEvent, send_lifecycle_mail, template_for


def main() -> None:
    recipient = os.environ["DEMO_EMAIL_TO"]
    client = InfraiClient()
    event = ShipmentEvent(
        shipment_id="SHP-2048",
        recipient=recipient,
        event="delivered",
        tracking_number="TRK-2048",
        pod_file_name="pod-SHP-2048.pdf",
    )
    name, subject, html = template_for(event)
    created = client.create_template(name, subject, html)
    template_id = created["data"]["template_id"]
    sent = send_lifecycle_mail(client, event, template_id)
    message_id = sent["data"]["message_id"]
    print({"template": name, "message_id": message_id})
    print(client.events(message_id)["data"])


if __name__ == "__main__":
    main()
