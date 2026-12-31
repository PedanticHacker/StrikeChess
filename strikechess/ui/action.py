from PySide6.QtCore import Slot
from PySide6.QtGui import QAction


class Action(QAction):
    """Action for menu item and tool bar button."""

    def __init__(self, icon: QIcon, shortcut: str = "") -> None:
        super().__init__()

        self.setIcon(icon)
        self.setShortcut(shortcut)

        self.triggered.connect(self.execute)

    def execute(self) -> None:
        """Execute action."""
        raise NotImplementedError

    def is_available(self) -> bool:
        """Return True if action can be executed."""
        return True

    @Slot()
    def update_availability(self) -> None:
        """Update whether action is enabled."""
        self.setEnabled(self.is_available())

    def _track_availability(self, *signals: Signal) -> None:
        """Track availability, updating it on each of `signals`."""
        for signal in signals:
            signal.connect(self.update_availability)

        self.update_availability()
