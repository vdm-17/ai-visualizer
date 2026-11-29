"""I18N."""

import gettext
import os
from collections.abc import Callable

import langcodes

from ai_visualizer.definitions import LOCALE_DOMAIN

from .config import Config, ConfigError
from .definitions import DEFAULT_LOCALE, EnvVariable
from .errors import ApplicationError


class I18NError(ApplicationError):
    """I18N error."""


type Tranlator = Callable[[str], str]


def get_available_langs() -> list[str]:
    """Returns all available langs."""

    default_lang = langcodes.standardize_tag(DEFAULT_LOCALE)
    available_langs: list[str] = [default_lang]

    locale_domain = gettext.textdomain()
    locale_dir = os.getenv(EnvVariable.LOCALE_DIR)

    for entry in os.scandir(locale_dir):
        if not entry.is_dir():
            continue
        if not langcodes.tag_is_valid(entry.name):
            continue

        lang = langcodes.standardize_tag(entry.name)

        if lang != default_lang and gettext.find(
            locale_domain,
            localedir=locale_dir,
            languages=[lang],
        ):
            available_langs.append(lang)

    return available_langs


def load_locale_lang() -> str:
    """Loads locale lang."""

    try:
        lang = Config.load().interface.lang
    except ConfigError as e:
        raise I18NError from e

    if not langcodes.tag_is_valid(lang):
        raise I18NError

    return langcodes.standardize_tag(lang)


def configure_global_locale() -> None:
    """Configures global locale."""

    locale_dir = os.getenv(EnvVariable.LOCALE_DIR)

    gettext.bindtextdomain(LOCALE_DOMAIN, locale_dir)
    gettext.textdomain(LOCALE_DOMAIN)

    os.environ["LANGUAGE"] = load_locale_lang()


def get_translator() -> Tranlator:
    """Returns translator."""

    locale_lang = load_locale_lang()
    locale_domain = gettext.textdomain()

    try:
        trans = gettext.translation(
            locale_domain,
            languages=[locale_lang],
            fallback=True,
        )
        return trans.gettext
    except FileNotFoundError:
        return gettext.gettext
