# Vision Streaming WebSocket Protocol

Connect to `ws://<host>/api/v1/vision/stream?access_token=<jwt>`. A bearer token
in the `Authorization` header is also accepted. The server verifies the JWT before
accepting the socket.

Client events are JSON objects. Send a JPEG frame as base64:

```json
{"event":"frame","frame_id":"f-42","image":"data:image/jpeg;base64,..."}
```

Send `{"event":"heartbeat"}` periodically; the server responds with a heartbeat
event. Server events are `connect`, `result`, `heartbeat`, `error`, and disconnect
is represented by the socket close lifecycle. Result data includes `faces`, tracked
`objects`, `gestures`, and a structured `scene` summary.

Frames are rate limited to `MAX_FPS`; bounded queues discard oldest pending frames
under load. On a temporary network failure, reconnect with the same valid JWT and
resume sending frames. Clients must tolerate dropped frame ids and treat each result
as an independent current-state update.
