from functools import partial

from chess import BISHOP, COLOR_NAMES, KNIGHT, QUEEN, ROOK, piece_name
from PySide6.QtCore import QSize
from PySide6.QtWidgets import QDialog, QHBoxLayout, QPushButton

from strikechess.ui.icons import create_svg_icon


class PieceButton(QPushButton):
    """Button with piece icon in 50 by 50 pixels."""

    def __init__(self, piece_type: PieceType, player_color: Color) -> None:
        super().__init__()

        self.setIcon(create_svg_icon(f"{COLOR_NAMES[player_color]}-{piece_name(piece_type)}"))
        self.setIconSize(QSize(50, 50))


class PromotionDialog(QDialog):
    """Dialog with buttons for selecting promotion piece type."""

    def __init__(self, parent: QWidget | None, player_color: Color) -> None:
        super().__init__(parent)

        self.piece_type: PieceType | None = None

        self._create_buttons(player_color)

        self.setWindowTitle(self.tr("Promotion"))

    @classmethod
    def get_piece_type(cls, parent: QWidget | None, player_color: Color) -> PieceType | None:
        """Show dialog for `player_color` and get selected type."""
        promotion_dialog: Self = cls(parent, player_color)
        promotion_dialog.exec()
        promotion_dialog.deleteLater()
        return promotion_dialog.piece_type

    def select_piece_type(self, piece_type: PieceType) -> None:
        """Set promotion piece type to `piece_type` and close dialog."""
        self.piece_type = piece_type
        self.accept()

    def _create_buttons(self, player_color: Color) -> None:
        """Create buttons for `player_color` in horizontal layout."""
        horizontal_layout: QHBoxLayout = QHBoxLayout()

        for piece_type in (QUEEN, ROOK, BISHOP, KNIGHT):
            button: PieceButton = PieceButton(piece_type, player_color)
            button.clicked.connect(partial(self.select_piece_type, piece_type))
            horizontal_layout.addWidget(button)

        self.setLayout(horizontal_layout)
