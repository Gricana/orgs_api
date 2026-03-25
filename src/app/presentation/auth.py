from fastapi import Security
from fastapi.security import APIKeyHeader

from app.config import settings
from app.domain.errors import AppError


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_api_key(api_key: str | None = Security(api_key_header)) -> None:
    if not api_key or api_key != settings.API_KEY:
        raise AppError(
            code="unauthorized",
            message="Invalid or missing X-API-Key",
            status_code=401,
        )

