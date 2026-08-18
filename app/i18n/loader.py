import json
from pathlib import Path
from typing import Any

from app.db.models import Language

_DIR = Path(__file__).parent

_TRANSLATIONS: dict[str, dict[str, str]] = {
    lang.value: json.loads((_DIR / f"{lang.value}.json").read_text(encoding="utf-8"))
    for lang in Language
}


def gettext(key: str, lang: Language | str, **kwargs: Any) -> str:
    """Вернуть строку на языке пользователя; падает KeyError, если строка потеряна."""
    lang_value = lang.value if isinstance(lang, Language) else lang
    text = _TRANSLATIONS[lang_value][key]
    return text.format(**kwargs) if kwargs else text
