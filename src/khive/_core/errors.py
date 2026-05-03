from __future__ import annotations

import httpx


class KhiveError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class APIConnectionError(KhiveError):
    pass


class APITimeoutError(APIConnectionError):
    pass


class APIStatusError(KhiveError):
    status_code: int
    response: httpx.Response

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        response: httpx.Response,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response = response

    @property
    def request_id(self) -> str | None:
        return self.response.headers.get("x-request-id")

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(message={self.message!r}, status_code={self.status_code})"
        )


class BadRequestError(APIStatusError):
    pass


class AuthenticationError(APIStatusError):
    pass


class PermissionDeniedError(APIStatusError):
    pass


class NotFoundError(APIStatusError):
    pass


class ConflictError(APIStatusError):
    pass


class UnprocessableEntityError(APIStatusError):
    pass


class RateLimitError(APIStatusError):
    @property
    def retry_after(self) -> float | None:
        val = self.response.headers.get("Retry-After")
        if val is None:
            return None
        try:
            return float(val)
        except ValueError:
            return None


class InternalServerError(APIStatusError):
    pass
