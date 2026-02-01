from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import KeyboardButton

def _norm_lang(lang: str) -> str:
    if not lang:
        return "fa"
    lang = lang.lower()
    if lang.startswith("fa"):
        return "fa"
    return "en"


def main_menu(lang: str, t):
    lang = _norm_lang(lang)
    kb = ReplyKeyboardBuilder()
    kb.button(text=t("menu.cta_join", lang=lang))
    kb.button(text=t("menu.cta_requirements", lang=lang))
    kb.button(text=t("menu.cta_language", lang=lang))
    kb.adjust(2,1)
    return kb.as_markup(resize_keyboard=True)

def yes_no(lang: str, t):
    lang = _norm_lang(lang)
    kb = ReplyKeyboardBuilder()
    kb.button(text=t("join.btn.yes", lang=lang))
    kb.button(text=t("join.btn.no", lang=lang))
    kb.adjust(2)
    return kb.as_markup(resize_keyboard=True)

def finish_help(lang: str, t):
    lang = _norm_lang(lang)
    kb = ReplyKeyboardBuilder()
    kb.button(text=t("done.cta", lang=lang))
    kb.button(text=t("help.cta", lang=lang))
    kb.adjust(2)
    return kb.as_markup(resize_keyboard=True)
