import time
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User

_last: dict[int, float] = {}
_COOLDOWN = 1.0  # секунд


class ThrottleMiddleware(BaseMiddleware):
    """Простейший rate-limit — игнорирует команды чаще 1 раза в секунду."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user: User | None = data.get("event_from_user")
        if tg_user:
            now = time.monotonic()
            if now - _last.get(tg_user.id, 0) < _COOLDOWN:
                return
            _last[tg_user.id] = now
        return await handler(event, data)
