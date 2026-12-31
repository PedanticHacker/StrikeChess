from PySide6.QtCore import QObject, Slot
from PySide6.QtWidgets import QMessageBox

No: Final[QMessageBox.StandardButton] = QMessageBox.StandardButton.No
Yes: Final[QMessageBox.StandardButton] = QMessageBox.StandardButton.Yes


class MessageDialog:
    """Dialog for asking, informing, and warning."""

    def __init__(self, parent: QWidget) -> None:
        self._parent: QWidget = parent

    def ask(self, title: str, question: str) -> bool:
        """Ask `question` in dialog with `title`, return True if yes."""
        return QMessageBox.question(self._parent, title, question, defaultButton=No) == Yes

    def inform(self, title: str, message: str) -> None:
        """Inform by showing `message` in dialog with `title`."""
        QMessageBox.information(self._parent, title, message)

    def show_about(self, title: str, message: str) -> None:
        """Show `message` about app in dialog with `title`."""
        QMessageBox.about(self._parent, title, message)

    def warn(self, title: str, warning: str) -> None:
        """Warn by showing `warning` in dialog with `title`."""
        QMessageBox.warning(self._parent, title, warning)


class EngineFailureWarning(QObject):
    """Warning for failed engine, replaced by Stockfish or not."""

    def __init__(self, engine_recovery: EngineRecovery, message_dialog: MessageDialog) -> None:
        super().__init__()

        self._message_dialog: MessageDialog = message_dialog

        engine_recovery.failed.connect(self.show_failed_recovery)
        engine_recovery.succeeded.connect(self.show_successful_recovery)

    @Slot()
    def show_failed_recovery(self) -> None:
        """Show warning that no engine is loaded anymore."""
        self._message_dialog.warn(
            self.tr("Engine Error"),
            self.tr(
                "Cannot communicate with the UCI engine.\n\n"
                "The engine might have crashed.\n"
                "Relaunch StrikeChess or load an engine."
            ),
        )

    @Slot()
    def show_successful_recovery(self) -> None:
        """Show warning that Stockfish replaced failed engine."""
        self._message_dialog.warn(
            self.tr("Engine Error"),
            self.tr(
                "Cannot communicate with the UCI engine.\n\n"
                "The engine might have crashed.\n"
                "Stockfish has been loaded."
            ),
        )


class NewGameDialog:
    """Dialog for asking whether to start new game."""

    def __init__(self, game: CurrentGame, message_dialog: MessageDialog) -> None:
        self._game: CurrentGame = game
        self._message_dialog: MessageDialog = message_dialog

    def ask(self, title: str, question: str) -> bool:
        """Ask `question` with `title`, or say yes if game is empty."""
        return self._game.is_empty() or self._message_dialog.ask(title, question)
