from logistics_mail.lifecycle import ShipmentEvent, template_for


def test_exception_event_chooses_attention_template():
    event = ShipmentEvent(
        shipment_id="SHP-9",
        recipient="ops@example.com",
        event="delayed",
        tracking_number="TRK-9",
        exception_note="weather delay",
    )

    name, subject, html = template_for(event)

    assert name == "shipment-exception"
    assert subject == "Shipment exception"
    assert "exception_note" in html
