# Security

## Rate limits

| Limit | Default | Answer |
| --- | --- | --- |
| POST requests per caller per minute | 30 | 429 `RATE_LIMITED` |
| Other requests per caller per minute | 120 | 429 `RATE_LIMITED` |
| Runs working at once, all callers | 4 | 429 `SERVER_BUSY` |

Counts are in memory: they reset on restart and are per process. Run one worker, or the limits multiply.

## Behind a proxy

By default the caller is the connection's address and `X-Forwarded-For` is ignored. Behind a proxy set `APP_TRUSTED_PROXY_IPS` to the proxy's address, else everyone shares one limit. (Uvicorn also trusts a proxy on `127.0.0.1` by itself.)

## Other protections

- Strict input validation and a 4096 byte body limit.
- CORS limited to `APP_CORS_ORIGINS`; `*` is refused.
- `nosniff`, `DENY` framing, `no-referrer` and `no-store` headers.
- API documentation pages are off unless `APP_API_DOCS_ENABLED=true`.
- Errors never expose internals.
- News feeds are size limited, document types are refused and only Google News links are kept.

## Known limits

- There is no authentication: anyone who can reach the server can use it.
- There is no TLS. Traffic is readable on the network unless a proxy or load balancer adds HTTPS.
- CORS protects browser users; it does not stop scripts. The rate limits do that work.
- The limits slow down abuse from one address, not a distributed attack.
