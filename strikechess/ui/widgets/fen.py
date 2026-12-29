from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QLineEdit

from strikechess.services.game import Position


class FenEditor(QLineEdit):
    """Editor for Forsyth-Edwards Notation (FEN)."""

    fen_validated: ClassVar[Signal] = Signal(str)

    def __init__(self, game: Game) -> None:
        super().__init__()

        self._game: Game = game

        self.setFixedHeight(24)
        self.setText(self._game.position.fen())

        self.returnPressed.connect(self.apply)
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
    def apply(self) -> None:
        """Send edited FEN if valid and different from current one."""
        position: Position | None = Position.from_fen(self.text())

        if position is not None and position.fen() != self._game.position.fen():
            self.fen_validated.emit(self.text())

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
    """Starting game from validated FEN, unless declined."""

    declined: ClassVar[Signal] = Signal()

    def __init__(self, game: Game, game_loss_prompt: GameLossPrompt) -> None:
        super().__init__()

        self._game: Game = game
        self._game_loss_prompt: GameLossPrompt = game_loss_prompt

    @Slot(str)
    def apply(self, fen: str) -> None:
        """Apply position from `fen`, prompt if game is in progress."""
        if self._game_loss_prompt.is_accepted(
            self.tr("Apply FEN"),
            self.tr("You will lose the current game.\nApply the FEN anyway?"),
        ):
            self._game.reset(fen)
        else:
            self.declined.emit()
