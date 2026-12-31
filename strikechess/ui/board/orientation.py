from PySide6.QtCore import QObject, Signal, Slot


class BoardOrientation(QObject):
    """Orientation for board and board-related widgets."""

    changed: ClassVar[Signal] = Signal(bool)

    def __init__(self, settings: SettingsManager) -> None:
        super().__init__()

        self._settings: SettingsManager = settings

        self.is_white_at_bottom: bool = not self._settings.engine.is_white

        self._settings.colors_swapped.connect(self.orient_for_human)

    def flip(self) -> None:
        """Flip orientation of board and board-related widgets."""
        self._orient(not self.is_white_at_bottom)

    @Slot()
    def orient_for_human(self) -> None:
        """Place human at bottom and engine at top."""
        self._orient(not self._settings.engine.is_white)

    def _orient(self, is_white_at_bottom: bool) -> None:
        """Set orientation based on `is_white_at_bottom`."""
        self.is_white_at_bottom = is_white_at_bottom
        self.changed.emit(is_white_at_bottom)
