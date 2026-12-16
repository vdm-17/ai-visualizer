"""Interactive."""

from gettext import gettext as _
from pathlib import Path

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)


async def input_output_dir(
    default: Path | None,
    interaction_manager: type[AsyncInteractionManagerBase],
) -> Path:
    """Inputs output directory path."""

    return await interaction_manager.input(
        _("Enter output directory path"),
        default=default,
        validator=Path,
    )
