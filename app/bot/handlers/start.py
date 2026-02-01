from aiogram import Router, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from app.bot.i18n import t
from app.bot.keyboards import main_menu
from app.bot.states import Enroll
from app.core.db import SessionLocal
from app.models.participant import Participant
from sqlalchemy.orm import Session

router = Router()

@router.message(CommandStart())
async def start_cmd(message: types.Message, state: FSMContext):
    # Guess language from Telegram, default fa/en
    lang_code = (message.from_user.language_code or "en").split("-")[0]
    lang = "fa" if lang_code in ["fa","ps","ckb"] else "en"
    # Upsert participant
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        if not p:
            p = Participant(
                telegram_id=message.from_user.id,
                telegram_username=message.from_user.username,
                first_name=message.from_user.first_name,
                last_name=message.from_user.last_name,
                ui_lang=lang
            )
            db.add(p); db.commit()
        else:
            lang = p.ui_lang or lang
    await message.answer(t("menu.start_title", lang=lang), reply_markup=main_menu(lang, t))
