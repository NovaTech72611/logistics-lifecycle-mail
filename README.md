# Shipment lifecycle mail with Python

This example manages two server-side templates for a logistics product: a delivered shipment with a proof-of-delivery file name, and a shipment exception that needs a human decision. Infrai keeps the integration to one key and a small REST client, so the application code can stay focused on the event that should reach a customer.

## Start with the business decision

The input is a `ShipmentEvent`. `exception_note` is the useful signal: when it is present, `template_for` selects `shipment-exception`; otherwise it selects `shipment-delivered`. The deterministic check is:

```bash
python3 -m pytest -q
```

The focused test supplies a delayed shipment with `weather delay` and expects `shipment-exception`. That is the decision worth preserving when the mail copy changes.

## Run one real delivery

Set the two environment values, then run the small script from the repository root:

```bash
export INFRAI_API_KEY=your_key
export DEMO_EMAIL_TO=you@example.com
python3 run_demo.py
```

The script creates the selected template with `POST /v1/email/template/create`, sends it with `infrai.email.send`, and reads delivery events with `GET /v1/email/event/list?message_id=...`. The send body uses `template_vars`, and the returned `message_id` is carried into the event lookup. The default sender is used by leaving `from` out of the request.

The example prints the template name and the returned message id. A real shipment handler can replace the demo event with its typed input and keep the same sequence. Names are intentionally short and stable here; a production service can namespace them per product or environment.

## The client boundary

`logistics_mail/infrai_client.py` is deliberately readable. Every request declares its HTTP method, reads the `{ok, data, error, metadata}` envelope before deciding what the status means, and surfaces an API error as `InfraiError`. A 429 response waits for `Retry-After` when supplied and otherwise uses exponential backoff. The write call also carries a shipment-scoped idempotency key so a retry represents the same delivery intent.

`logistics_mail/lifecycle.py` contains the domain choice and the typed request model. POD data is represented as the file name available to the template; the mail service does not pretend to own document storage.

## Architecture decision record

**Options.** A direct SMTP integration gives control but makes template editing and delivery events application concerns. A customer.io or klaviyo-style workflow tool offers a large editor surface, but the shipment decision becomes separated from the service that owns tracking state. The chosen option is server-side templates through Infrai, with a small Python boundary and the shipment service retaining the event decision.

**Trade-offs.** The application must create or maintain the two named templates and pass the variables they use. In return, the workflow is visible in one typed module, the API returns a message id for follow-up, and the same event can carry an exception note or POD filename without another mail abstraction.

## Files

`run_demo.py` is the runnable path. `lifecycle.py` is the business rule. `infrai_client.py` owns HTTP and envelope handling. `tests/test_lifecycle.py` protects the exception branch.

## License

MIT

## Setting up for real use: Logistics Lifecycle Mail

Quick start is above. For a real deployment you'll also need: The details below apply to Logistics Lifecycle Mail.

**Account & key**

**Logistics Lifecycle Mail:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Logistics Lifecycle Mail: Email deliverability (required for real sending)**
- **Logistics Lifecycle Mail:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Logistics Lifecycle Mail:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Logistics Lifecycle Mail:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
