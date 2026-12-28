"""I18N."""

import gettext
import os
from collections.abc import Callable

import aiofiles.os
import aiofiles.ospath
from langcodes import standardize_tag, tag_is_valid

from ai_visualizer.definitions import DEFAULT_LOCALE, LOCALE_DOMAIN

from .definitions import EnvVariable
from .errors import ApplicationError
from .logger import LOGGER as PARENT_LOGGER
from .settings import Settings, SettingsError

LOGGER = PARENT_LOGGER.getChild("i18n")


class I18NError(ApplicationError):
    """I18N error."""


type Tranlator = Callable[[str], str]


async def load_available_langs() -> list[str]:
    """Loads available langs."""

    LOGGER.info("Loading available languages")

    default_lang = standardize_tag(DEFAULT_LOCALE)
    available_langs: list[str] = [default_lang]

    locale_domain = gettext.textdomain()
    locale_dir = os.getenv(EnvVariable.LOCALE_DIR)

    for entry in await aiofiles.os.scandir(locale_dir):
        if not await aiofiles.ospath.isdir(entry):
            continue
        if not tag_is_valid(entry.name):
            continue

        lang = standardize_tag(entry.name)

        if lang != default_lang and gettext.find(
            locale_domain,
            localedir=locale_dir,
            languages=[lang],
        ):
            available_langs.append(lang)

    LOGGER.info("Available languages loaded successfully")

    return available_langs


async def load_locale_lang() -> str:
    """Loads locale lang."""

    LOGGER.info("Loading locale language")

    try:
        lang = (await Settings.load()).interface.lang
    except SettingsError as e:
        raise I18NError from e

    if not tag_is_valid(lang):
        raise I18NError

    lang = standardize_tag(lang)

    LOGGER.info("Locale language loaded successfully")

    return lang


async def configure_locale() -> None:
    """Configures locale."""

    LOGGER.info("Configures locale")

    locale_dir = os.getenv(EnvVariable.LOCALE_DIR)

    gettext.bindtextdomain(LOCALE_DOMAIN, locale_dir)
    gettext.textdomain(LOCALE_DOMAIN)

    os.environ["LANGUAGE"] = await load_locale_lang()

    LOGGER.info("Locale configured successfully")


async def load_translator() -> Tranlator:
    """Loads translator."""

    LOGGER.info("Loading translator")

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

    LOGGER.info("Translator loaded successfully")

    return translator
