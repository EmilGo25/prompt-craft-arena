"""One-line JSON error logging to stderr, which is what the host collects."""

from __future__ import annotations

import asyncio
import json
import re
import sys
import traceback

# OpenAI echoes (partially masked) keys back in some error messages.
_API_KEY = re.compile(r"sk-[A-Za-z0-9_\-*]+")


def _redact(text: str) -> str:
    return _API_KEY.sub("[redacted]", text)


def log_error(exc: BaseException, context: str, *, level: str = "error") -> None:
    record = {
        "level": level,
        "errorType": type(exc).__name__,
        "message": _redact(f"{context}: {exc}"),
        "stack": _redact("".join(traceback.format_exception(exc))),
    }
    print(json.dumps(record), file=sys.stderr, flush=True)


def log_task_failure(task: asyncio.Task, context: str, *, level: str = "error") -> None:
    """Report a background task's crash as soon as it happens.

    asyncio only reports it when the task is garbage-collected, which never
    happens while something still holds a reference to it.
    """

    def _done(t: asyncio.Task) -> None:
        if not t.cancelled() and (exc := t.exception()) is not None:
            log_error(exc, context, level=level)

    task.add_done_callback(_done)
