import asyncio
import logging

from aiogram import Router

from app.bot import bot, dp
from app.config import config
from app.handlers.start import router as start_router
from app.handlers.language import router as language_router
from app.handlers.booking_fsm import router as booking_router
from app.handlers.my_bookings import router as my_bookings_router
from app.handlers.reviews import router as reviews_router
from app.handlers.prices import router as prices_router
from app.handlers.admin import router as admin_router
from app.handlers.common import router as common_router
from app.middlewares.i18n import I18nMiddleware
from app.middlewares.throttle import ThrottleMiddleware

logging.basicConfig(level=config.log_level, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

dp.include_router(start_router)
dp.include_router(language_router)
dp.include_router(booking_router)
dp.include_router(my_bookings_router)
dp.include_router(reviews_router)
dp.include_router(prices_router)
dp.include_router(admin_router)
dp.include_router(common_router)  # catch-all в конце

dp.message.middleware(I18nMiddleware())
dp.callback_query.middleware(I18nMiddleware())
dp.message.middleware(ThrottleMiddleware())
dp.callback_query.middleware(ThrottleMiddleware())


async def main() -> None:
    logger.info("Starting AutoLine bot...")

    from app.db.engine import engine
    from app.db.base import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    from app.scheduler.notifications import scheduler
    scheduler.start()
    logger.info("Scheduler started")

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        scheduler.shutdown()
        await bot.session.close()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
