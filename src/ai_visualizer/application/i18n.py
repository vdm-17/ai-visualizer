"""I18N."""

import gettext
import os
from collections.abc import Callable

import aiofiles.os
import langcodes

from ai_visualizer.definitions import DEFAULT_LOCALE, LOCALE_DOMAIN

from .config import Config, ConfigError
from .definitions import EnvVariable
from .errors import ApplicationError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("i18n")


class I18NError(ApplicationError):
    """I18N error."""


class AvailableLangsLoadingError(I18NError):
    """Error: unable to load available languages."""


type Tranlator = Callable[[str], str]


async def load_available_langs() -> list[str]:
    """Loads available languages."""

    LOGGER.debug("Loading available languages")

    default_lang = langcodes.standardize_tag(DEFAULT_LOCALE)
    available_langs: list[str] = [default_lang]

    locale_domain = gettext.textdomain()
    locale_dir = os.getenv(EnvVariable.LOCALE_DIR)

    try:
        locale_dir_entires = await aiofiles.os.scandir(locale_dir)
    except OSError as e:
        raise AvailableLangsLoadingError from e

    for entry in locale_dir_entires:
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

    LOGGER.debug("Available languages loaded successfully")

    return available_langs


async def load_locale_lang() -> str:
    """Loads locale language."""

    LOGGER.debug("Loading locale language")

    try:
        lang = (await Config.load()).interface.lang
    except ConfigError as e:
        raise I18NError from e

    if not langcodes.tag_is_valid(lang):
        raise I18NError

    lang = langcodes.standardize_tag(lang)

    LOGGER.debug("Locale language loaded successfully")

    return lang


async def configure_locale() -> None:
    """Configures global locale."""

    LOGGER.debug("Configuring locale")

    locale_dir = os.getenv(EnvVariable.LOCALE_DIR)

    gettext.bindtextdomain(LOCALE_DOMAIN, locale_dir)
    gettext.textdomain(LOCALE_DOMAIN)

    os.environ["LANGUAGE"] = await load_locale_lang()

    LOGGER.debug("Locale configures successfully")


async def load_translator() -> Tranlator:
    """Returns translator."""

    LOGGER.debug("Loading translator")

    locale_lang = await load_locale_lang()
    locale_domain = gettext.textdomain()

    try:
        translator = gettext.translation(
            locale_domain,
            languages=[locale_lang],
            fallback=True,
        ).gettext
    except FileNotFoundError:
        translator = gettext.gettext

    LOGGER.debug("Translator loaded successfully")

    return translator
