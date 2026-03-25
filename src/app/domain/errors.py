from dataclasses import dataclass


@dataclass
class AppError(Exception):
    code: str
    message: str
    status_code: int
    details: dict | None = None

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


def not_found(message: str) -> AppError:
    return AppError(code="not_found", message=message, status_code=404)

