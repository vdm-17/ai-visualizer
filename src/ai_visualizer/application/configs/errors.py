"""Errors."""

from ..errors import ApplicationError


class ConfigError(ApplicationError):
    """Config error."""


class ConfigSavingError(ConfigError):
    """Error: unable to save config."""


class ConfigLoadingError(ConfigError):
    """Error: unable to load config."""


class ConfigGenerationError(ConfigError):
    """Error: unable to generate config."""
