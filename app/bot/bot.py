import asyncio
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.bot import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from app.core.config import settings

from app.core.db import Base, engine
Base.metadata.create_all(bind=engine)

# Initialize project settings if not exists
from app.models.project_settings import ProjectSettings
from app.core.db import SessionLocal
with SessionLocal() as db:
    ps = db.get(ProjectSettings, 1)
    if not ps:
        ps = ProjectSettings(
            id=1,
            project_link=settings.PROJECT_LINK,
            enrollment_open=settings.ENROLLMENT_OPEN,
            min_age=settings.MIN_AGE,
            max_age=settings.MAX_AGE,
            max_file_size_mb=settings.MAX_FILE_MB,
            allowed_payment_methods=",".join(settings.ALLOWED_PAYMENT_METHODS)
        )
        db.add(ps)
        db.commit()

from app.bot.handlers.start import router as start_router
from app.bot.handlers.lang import router as lang_router
from app.bot.handlers.enroll import router as enroll_router
from app.bot.handlers.requirements import router as req_router

async def main():
    bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(start_router)
    dp.include_router(lang_router)
    dp.include_router(enroll_router)
    dp.include_router(req_router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
