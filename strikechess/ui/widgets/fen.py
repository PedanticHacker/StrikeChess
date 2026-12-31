from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QLineEdit

from strikechess.services.position import Position


class FenEditor(QLineEdit):
    """Editor for Forsyth-Edwards Notation (FEN)."""

    fen_entered: ClassVar[Signal] = Signal(str)

    def __init__(self, game: CurrentGame) -> None:
        super().__init__()

        self._game: CurrentGame = game

        self.setFixedHeight(24)
        self.setText(self._game.position.fen())

        self.returnPressed.connect(self.send_fen)
        self.textEdited.connect(self.validate)

        self._game.position_changed.connect(self.show_fen)

    @Slot()
    def show_fen(self) -> None:
        """Show FEN of current position."""
        self._hide_warning()
        self.setText(self._game.position.fen())

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        """Paste FEN from clipboard on mouse double-click."""
        self.selectAll()
        self.paste()

    @Slot()
    def send_fen(self) -> None:
        """Send edited FEN if valid and different from current one."""
        position: Position | None = Position.from_fen(self.text())

        if position is not None and position.fen() != self._game.position.fen():
            self.fen_entered.emit(self.text())

    @Slot(str)
    def validate(self, fen: str) -> None:
        """Show or hide warning based on whether `fen` is valid."""
        if Position.from_fen(fen) is None:
            self._show_warning()
        else:
            self._hide_warning()

    def _show_warning(self) -> None:
        """Show red background color to indicate invalid FEN."""
        self.setProperty("invalid", True)
        self.style().polish(self)

    def _hide_warning(self) -> None:
        """Hide red background color to indicate valid FEN."""
        self.setProperty("invalid", False)
        self.style().polish(self)


class FenApplier(QObject):
    """Applier for FEN that user has entered."""

    declined: ClassVar[Signal] = Signal()

    def __init__(self, game: CurrentGame, new_game_dialog: NewGameDialog) -> None:
        super().__init__()

        self._game: CurrentGame = game
        self._new_game_dialog: NewGameDialog = new_game_dialog

    @Slot(str)
    def apply(self, fen: str) -> None:
        """Apply position from `fen`, prompt unless game is empty."""
        if self._new_game_dialog.is_accepted(
            self.tr("Apply FEN"),
            self.tr("The current game will be discarded.\nApply the FEN anyway?"),
        ):
            self._game.reset(fen)
        else:
            self.declined.emit()
