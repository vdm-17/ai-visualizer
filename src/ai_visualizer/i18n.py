"""I18N."""

_ROOT_PACKAGE = ".".join(__name__.split(".")[:-1])
LOCALE_DOMAIN = _ROOT_PACKAGE

LOCALIZABLE_PACKAGES = tuple(
    [f"{_ROOT_PACKAGE}.{package}" for package in ("api", "application", "cli")]
)
DEFAULT_LOCALE = "en"
