from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from app.bot.i18n import t
from app.bot.states import Enroll
from app.core.db import SessionLocal
from app.models.participant import Participant

router = Router()

@router.message(lambda m: m.text in [t("menu.cta_language", lang="fa"), t("menu.cta_language", lang="en")])
async def change_language(message: types.Message, state: FSMContext):
    # simple inline options
    kb = types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text=t("lang.fa", lang="fa"))],
                  [types.KeyboardButton(text=t("lang.en", lang="en"))]],
        resize_keyboard=True
    )
    await state.set_state(Enroll.SelectLanguage)
    await message.answer(t("lang.select", lang="fa"), reply_markup=kb)

@router.message(Enroll.SelectLanguage)
async def set_language(message: types.Message, state: FSMContext):
    val = message.text
    lang = "fa" if "فارسی" in val or "🇮🇷" in val else "en"
    with SessionLocal() as db:
        p = db.query(Participant).filter_by(telegram_id=message.from_user.id).first()
        if p:
            p.ui_lang = lang
            db.add(p); db.commit()
    # Back to main menu
    from app.bot.keyboards import main_menu
    await state.clear()
    await message.answer(t("menu.start_title", lang=lang), reply_markup=main_menu(lang, t))
