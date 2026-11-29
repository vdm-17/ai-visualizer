"""Install mermaid documentation."""

import os
import shutil
import tempfile

import requests

from ai_visualizer.api.internal.mermaid_doc import SOURCES_DIR
from ai_visualizer.api.internal.settings import MermaidDiagramType

GENERAL_SYNTAX_URL = "https://raw.githubusercontent.com/mermaid-js/mermaid/mermaid%4012.3.0/docs/intro/syntax-reference.md"
DIAGRAM_SYNTAX_BASE_URL = "https://raw.githubusercontent.com/mermaid-js/mermaid/mermaid%4012.3.0/docs/syntax"


def _install_general_syntax_doc() -> None:
    """Installs general syntax documentation."""

    target_path = SOURCES_DIR / "general.md"

    response = requests.get(GENERAL_SYNTAX_URL, timeout=(5, 15))
    response.raise_for_status()

    with tempfile.NamedTemporaryFile(
        dir=SOURCES_DIR,
        delete=False,
        suffix=".tmp",
    ) as tmp_file:
        tmp_file.write(response.content)
        tmp_file.flush()
        os.fsync(tmp_file.fileno())
        temp_path = tmp_file.name

    shutil.move(temp_path, target_path)


def _install_diagram_syntax_doc() -> None:
    """Installs diagram syntax documentation."""

    target_dir = SOURCES_DIR / "diagram"

    for diagram_type in MermaidDiagramType:
        target_filename = f"{diagram_type}.md"

        target_url = f"{DIAGRAM_SYNTAX_BASE_URL}/{target_filename}"
        target_path = target_dir / target_filename

        response = requests.get(target_url, timeout=(5, 15))
        response.raise_for_status()

        with tempfile.NamedTemporaryFile(
            dir=target_dir, delete=False, suffix=".tmp"
        ) as tmp_file:
            tmp_file.write(response.content)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
            temp_path = tmp_file.name

        shutil.move(temp_path, target_path)


def install_mermaid_doc() -> None:
    """Installs mermaid documentation."""

    _install_general_syntax_doc()
    _install_diagram_syntax_doc()


if __name__ == "__main__":
    install_mermaid_doc()
