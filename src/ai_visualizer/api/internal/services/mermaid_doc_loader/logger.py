"""Logger."""

from ..logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("mermaid_doc_loader")
