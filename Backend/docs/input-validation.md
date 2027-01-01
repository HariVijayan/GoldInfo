# Input validation

## 1. Layers of checking

```mermaid
flowchart LR
    A["Size<br/>4096 bytes"] --> B["Shape<br/>request_validator.py"] --> C["Per field<br/>request_rules.py"] --> D["Router models<br/>(Pydantic)"] --> E["Service checks"]
```

The later layers repeat some checks on purpose, so a service stays safe when called directly.

## 2. What is refused

| Case | Result |
| --- | --- |
| Body over 4096 bytes | 413 |
| Not JSON, or not an object | 400 |
| `NaN`, `Infinity`, or the same key twice | 400 |
| Unknown key | 400 |
| Query string on a route that takes none | 400 |
| Missing required field, or null where not allowed | 400 |
| Wrong type (text where a number is expected, `true` as a number) | 400 |
| Out of range, or not in the allowed list | 400 |
| Trend: both a period and dates, or neither; start not before end | 400 |

An empty body is accepted by forecast and both savings runs, which have a default for everything.

## 3. Files

| File | Holds |
| --- | --- |
| `request_rules.py` | For each route: keys, their checks, required or nullable, cross-field checks |
| `field_rules.py` | Reusable checks: `one_of`, `number`, `whole_number`, `boolean`, `iso_date`, `text_matching` |
| `request_validator.py` | Parsing and applying the rules |

**A new route or field must be added to `request_rules.py`**, or it is refused. Ranges for every field are listed in [APIs](api.md#2-request-fields).

## 4. Other input that is checked

| Input | Check |
| --- | --- |
| Model name | Fixed pattern, at most 100 characters, and it must be installed |
| Retail charge | Finite number from 0 to 100 |
| News feed | Size limit, no document type, links must be Google News |
| Saved price files | Checksum, columns, dates in order, positive finite numbers |
| Settings | Invalid values fall back to defaults with a warning |
