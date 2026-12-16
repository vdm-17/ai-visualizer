"""Logger."""

from logging import DEBUG, getLogger

LOGGER = getLogger(".".join(__name__.split(".")[:-1]))

LOGGER.setLevel(DEBUG)
LOGGER.propagate = False
