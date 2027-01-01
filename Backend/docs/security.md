# Security

## 1. Rate limits

| Limit | Default | Answer |
| --- | --- | --- |
| POST requests per caller per minute | 30 | 429 `RATE_LIMITED` with `Retry-After` |
| Other requests per caller per minute | 120 | the same |
| Runs working at once, all callers | 4 | 429 `SERVER_BUSY` |

Sliding one-minute windows, held in memory: they reset on restart and are per process. Run one worker, or the limits multiply. At most 10,000 callers are remembered.

## 2. Knowing who is calling

The caller is the address of the connection. Headers such as `X-Forwarded-For` are not used by the app, because anyone can write them.

## 3. Other protections

| Area | Protection |
| --- | --- |
| Input | Strict validation, 4096 byte bodies |
| Browser | Only the web addresses in `APP_CORS_ORIGINS`; `*` is refused |
| Headers | `nosniff`, framing denied, `no-referrer`, `no-store` |
| Errors | No internal details reach the caller |
| API pages | `/docs`, `/redoc`, `/openapi.json` off by default |
| News feed | Size limit, XML document types refused, only Google News links |
| Files | Fixed paths, no symbolic links, checksums |
| Secrets | None are needed or stored |

## 4. Known gaps

| Gap | Meaning |
| --- | --- |
| No login | Anyone who can reach the server can use it |
| No TLS | Traffic is plain HTTP |
| Limits are per address | They slow one noisy caller, not many |
| Any caller can choose any installed model | Install only models you accept |
