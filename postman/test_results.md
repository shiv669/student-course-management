# Postman Collection Runner results

- Run date and time: 2026-12-11 01:56:46 (Asia/Kolkata, as reported)
- Environment: `env`
- Iterations: 1
- Duration: 10.228 seconds
- Average response time: 181 ms
- Assertions: 42 passed, 0 failed, 0 skipped

The run verified the student lifecycle, permissions, authentication,
invalid-input handling, failed-update rollback, restricted deletion,
normal deletion, deleted-account rejection and course retention.

The run also included `POST /api/courses` from the separate
`Course Management - manual` folder. It returned `201 Created` and
created a persistent course. Do not rerun that request unless another
course is intended.

The Runner displayed `GET /`, but its response body was not persisted.
The result counts above are from the Runner summary supplied for this
run. No screenshot or exported Runner JSON was supplied.
