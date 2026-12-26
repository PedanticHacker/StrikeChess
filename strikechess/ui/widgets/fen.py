from chess import Board
from PySide6.QtCore import Signal, Slot
from PySide6.QtWidgets import QLineEdit

from strikechess.utils import is_valid_position


class FenEditor(QLineEdit):
    """Editor for Forsyth-Edwards Notation (FEN)."""

    fen_validated: ClassVar[Signal] = Signal(str)

    def __init__(self, game: GameService) -> None:
        super().__init__()

        self._game: GameService = game

        self.setFixedHeight(24)
        self.setText(game.fen)

        self.returnPressed.connect(self.apply)
        self.textEdited.connect(self.validate)

    def show_fen(self) -> None:
        """Show FEN of current position."""
        self._hide_warning()
        self.setText(self._game.fen)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        """Paste FEN from clipboard on mouse double-click."""
        self.selectAll()
        self.paste()

    @Slot()
    def apply(self) -> None:
        """Send edited FEN if valid and different from current one."""
        position: Board | None = self._validated_position(self.text())

        if position is None:
            return

        if position.fen() != self._game.fen:
            self.fen_validated.emit(self.text())

    @Slot(str)
    def validate(self, fen: str) -> None:
        """Show or hide warning based on whether `fen` is valid."""
        if self._validated_position(fen) is None:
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

    def _validated_position(self, fen: str) -> Board | None:
        """Get position from `fen`, or None if `fen` is invalid."""
        try:
            position: Board = Board(fen)
        except (IndexError, ValueError):
            return None

        if not is_valid_position(position):
            return None

        return position
