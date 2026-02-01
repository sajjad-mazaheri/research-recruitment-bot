import json, os

I18N = {}
base = os.path.join(os.path.dirname(__file__), "..", "i18n")
for lang in ["fa", "en"]:
    with open(os.path.join(base, f"{lang}.json"), "r", encoding="utf-8-sig") as f:
        I18N[lang] = json.load(f)

def _normalize_lang(lang: str) -> str:
    if not lang:
        return "fa"
    lang = lang.lower()
    if lang.startswith("fa"):
        return "fa"
    return "en"


def t(key: str, lang: str = "fa", **params) -> str:
    lang = _normalize_lang(lang)
    d = I18N.get(lang, {})
    msg = d.get(key)
    if msg is None:
        msg = I18N.get("en", {}).get(key, key)
    try:
        return msg.format(**params)
    except Exception:
        return msg
