# Input validation

`api/validation/` runs before endpoint code on every `/api` route and answers 400.

- `request_rules.py` lists, per route, the accepted keys and the check for each. **A new route or field must be added there.**
- `field_rules.py` holds the reusable checks.
- `request_validator.py` refuses unknown keys, repeated keys, `NaN` and `Infinity`, non-object bodies and unexpected query strings.

The Pydantic request models in the routers and the services check values again, so a direct service call is also safe.

Outside this layer: bodies over 4096 bytes are refused with 413 before they are parsed. Model names must match a fixed pattern. Saved market files are validated when read (see [artifacts](artifacts.md)).
