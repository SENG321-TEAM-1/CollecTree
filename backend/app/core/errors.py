"""RFC 7807 error responses (the `Problem` schema in api/openapi.yaml).

Services raise `ProblemError`; the handlers below turn it, FastAPI's HTTP errors and validation
errors into `application/problem+json` responses with `title`, `status`, `code` and `detail`.
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

PROBLEM_MEDIA_TYPE = "application/problem+json"

# Default title and code for each status, used when an error does not name its own.
_DEFAULTS: dict[int, tuple[str, str]] = {
    400: ("Invalid input", "VALIDATION_ERROR"),
    401: ("Unauthorized", "UNAUTHORIZED"),
    403: ("Forbidden", "FORBIDDEN"),
    404: ("Not found", "NOT_FOUND"),
    405: ("Method not allowed", "METHOD_NOT_ALLOWED"),
    409: ("Conflict", "CONFLICT"),
    500: ("Internal server error", "INTERNAL_ERROR"),
    503: ("Service unavailable", "SERVICE_UNAVAILABLE"),
}


class ProblemError(Exception):
    """An error that is returned to the client as a `Problem`."""

    def __init__(
        self,
        status: int,
        code: str | None = None,
        detail: str | None = None,
        title: str | None = None,
    ) -> None:
        default_title, default_code = _DEFAULTS.get(status, ("Error", "ERROR"))
        self.status = status
        self.code = code or default_code
        self.title = title or default_title
        self.detail = detail
        super().__init__(detail or self.title)


def problem_response(error: ProblemError, headers: dict[str, str] | None = None) -> JSONResponse:
    body: dict[str, object] = {"title": error.title, "status": error.status, "code": error.code}
    if error.detail:
        body["detail"] = error.detail
    return JSONResponse(
        body, status_code=error.status, media_type=PROBLEM_MEDIA_TYPE, headers=headers
    )


def _describe_validation_error(error: RequestValidationError) -> str:
    parts = []
    for item in error.errors():
        location = ".".join(str(p) for p in item.get("loc", ()) if p != "body")
        message = item.get("msg", "is invalid")
        parts.append(f"{location}: {message}" if location else message)
    return "; ".join(parts)


async def _handle_problem(_: Request, exc: ProblemError) -> JSONResponse:
    return problem_response(exc)


async def _handle_http(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, str) else None
    error = ProblemError(exc.status_code, detail=detail)
    return problem_response(error, headers=getattr(exc, "headers", None))


async def _handle_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
    # The API contract uses 400 (not FastAPI's default 422) for invalid input.
    return problem_response(ProblemError(400, detail=_describe_validation_error(exc)))


async def _handle_unexpected(_: Request, __: Exception) -> JSONResponse:
    return problem_response(ProblemError(500))


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ProblemError, _handle_problem)
    app.add_exception_handler(StarletteHTTPException, _handle_http)
    app.add_exception_handler(RequestValidationError, _handle_validation)
    app.add_exception_handler(Exception, _handle_unexpected)
