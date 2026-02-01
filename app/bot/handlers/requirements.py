from aiogram import Router, types
from app.bot.i18n import t
from app.core.db import SessionLocal
import os

router = Router()

def load_page(lang: str) -> str:
    base = os.path.join(os.path.dirname(__file__), "..", "..", "i18n", "pages", lang, "requirements.md")
    with open(base, "r", encoding="utf-8") as f:
        return f.read()

@router.message(lambda m: m.text in [t("menu.cta_requirements", lang="fa"), t("menu.cta_requirements", lang="en")])
async def send_requirements(message: types.Message):
    # Telegram doesn't render MD headings perfectly; send as plain text
    lang = "fa" if (message.from_user.language_code or "").startswith("fa") else "en"
    text = load_page(lang)
    await message.answer(text)
