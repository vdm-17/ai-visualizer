"""Logger."""

from logging import getLogger

LOGGER_NAME = ".".join(__name__.split(".")[:-1])
LOGGER = getLogger(LOGGER_NAME)
LOGGER.propagate = False
