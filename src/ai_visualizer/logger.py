"""Logger."""

from logging import DEBUG, getLogger

LOGGER_NAME = ".".join(__name__.split(".")[:-1])
LOGGER = getLogger(LOGGER_NAME)
LOGGER.setLevel(DEBUG)
LOGGER.propagate = False
