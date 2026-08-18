from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User
from sqlalchemy import select

from app.db.engine import SessionMaker
from app.db.models import Language, User as DbUser
from app.i18n.loader import gettext


class I18nMiddleware(BaseMiddleware):
    """Инжектирует в хендлер db_user и локализатор t(key, **kwargs)."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user: User | None = data.get("event_from_user")
        if tg_user is None or tg_user.is_bot:
            return await handler(event, data)

        async with SessionMaker() as session:
            db_user = (
                await session.execute(
                    select(DbUser).where(DbUser.telegram_id == tg_user.id)
                )
            ).scalar_one_or_none()
            if db_user is None:
                db_user = DbUser(telegram_id=tg_user.id, full_name=tg_user.full_name)
                session.add(db_user)
                await session.commit()

        data["db_user"] = db_user
        data["t"] = lambda key, **kw: gettext(key, db_user.language, **kw)
        return await handler(event, data)
