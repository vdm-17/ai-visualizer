"""Core."""

from pathlib import Path

import aiofiles
from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from interaction_models.settings import MessageType

from ai_visualizer.api.internal.utils import prepare_output_path
from ai_visualizer.settings import OutputFormat

from .errors import SavingError
from .interactive import input_output_dir


async def save_rendered_visualization(
    title: str,
    data: str | bytes,
    output_dir: Path | None,
    output_format: OutputFormat,
    *,
    interaction_manager: type[AsyncInteractionManagerBase],
    show_progress: bool,
    interactive: bool,
) -> Path:
    """Saves rendered visualization."""

    if interactive:
        output_dir = await input_output_dir(output_dir, interaction_manager)
    elif output_dir is None:
        raise SavingError(
            "Interactive mode is disabled.Output directory must be specified."
        )

    output_path = await prepare_output_path(
        output_dir=Path(output_dir),
        output_format=output_format,
        output_title=title,
    )

    try:
        if isinstance(data, str):
            async with aiofiles.open(
                output_path,
                "w",
                encoding="utf-8",
            ) as f:
                await f.write(data)
        else:
            async with aiofiles.open(output_path, "wb") as f:
                await f.write(data)
    except OSError as e:
        raise SavingError from e

    if show_progress:
        await interaction_manager.print(
            f'"{title}" visualization successfully saved '
            f"at {output_path.resolve()}",
            MessageType.SUCCESS,
        )

    return output_dir
