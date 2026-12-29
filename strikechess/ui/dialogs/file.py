from pathlib import Path

from PySide6.QtWidgets import QFileDialog


class FileManager:
    """File manager of operating system for selecting files."""

    def __init__(self, parent: QWidget) -> None:
        self._parent: QWidget = parent

    def select_to_open(self, caption: str, file_filter: str) -> str | None:
        """Show file manager to open file and return selected path."""
        file_path, _ = QFileDialog.getOpenFileName(
            parent=self._parent,
            caption=caption,
            dir=str(Path.home()),
            filter=file_filter,
        )
        return file_path or None

    def select_to_save(
        self,
        caption: str,
        file_filter: str,
        suggested_name: str,
    ) -> str | None:
        """Show file manager to save file and return selected path."""
        file_path, _ = QFileDialog.getSaveFileName(
            parent=self._parent,
            caption=caption,
            dir=str(Path.home() / suggested_name),
            filter=file_filter,
        )
        return file_path or None
