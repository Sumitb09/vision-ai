# Computer Use Agent

Computer Use is exposed through authenticated endpoints under `/api/v1/computer`.
`POST /execute` accepts a goal, optional explicit actions, and `confirmed`; the
planner observes unknown goals before further interaction. `POST /click`, `/type`,
and `/screenshot` provide focused controls, while `GET /state` returns cursor and
active-task state. `POST /stream` emits SSE planning, action, and completion events.

Desktop automation uses a lazy PyAutoGUI adapter and only activates when an action is
requested. Browser automation uses a lazy Playwright Chromium session supporting page
navigation and form filling. The server must be granted host accessibility/screen
recording permission before desktop actions can work.

All actions pass `ComputerPermissionPolicy`. Deletes and sensitive goals such as
payments, email sending, shutdown, formatting, and system settings require explicit
confirmation. File deletion remains disabled unless `ALLOW_DESTRUCTIVE_ACTIONS=true`.
File operations are confined to the computer workspace. Every action is recorded with
a timestamp, arguments, outcome, and optional screenshot for audit and replay.
