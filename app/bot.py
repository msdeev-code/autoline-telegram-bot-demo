from aiogram import Bot, Dispatcher, Router
from aiogram.fsm.storage.redis import RedisStorage

from app.config import config

bot = Bot(token=config.bot_token)

storage = RedisStorage.from_url(config.redis_url)

dp = Dispatcher(storage=storage)
