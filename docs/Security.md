# Security

Use secret-manager injected environment variables in staging and production; never
commit `.env` files. The application applies CORS, request-size limits, security
headers, JWT signing-key rotation, per-user/per-IP SlowAPI limits, scoped file
storage, and permission-gated agent/computer tools. Destructive computer actions
remain disabled unless explicitly enabled by `ALLOW_DESTRUCTIVE_ACTIONS`.
