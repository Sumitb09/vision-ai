# API

OpenAPI is served at `/docs` and `/openapi.json`. All protected HTTP endpoints use
`Authorization: Bearer <access-token>`. Face login returns an access token; refresh
token helpers support rotation-aware refresh workflows. WebSocket endpoints accept a
JWT as `access_token` query parameter. Operational endpoints are `/health/live`,
`/health/ready`, and `/metrics`.
