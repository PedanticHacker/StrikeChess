from chess import WHITE
from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import QLabel

LabelBordersInPixels: Final[int] = 2


class NameLabel(QLabel):
    """Label showing player's name, shortened if too wide."""

    def __init__(self, player_color: Color, player_names: PlayerNames) -> None:
        super().__init__()

        self._player_color: Color = player_color
        self._player_names: PlayerNames = player_names

        self.setFixedHeight(24)
        self.setFixedWidth(200)

        self._player_names.changed.connect(self.show_name)

        self.show_name()

    @Slot()
    def show_name(self) -> None:
        """Show player's name, or color if name is missing."""
        color_name: str = self.tr("White") if self._player_color == WHITE else self.tr("Black")
        self.setText(self._shorten(self._player_names.name(self._player_color) or color_name))

    def _shorten(self, name: str) -> str:
        """Shorten `name` with ellipsis if too wide."""
        available_width_in_pixels: int = self.width() - LabelBordersInPixels
        font_metrics: QFontMetrics = self.fontMetrics()
        return font_metrics.elidedText(
            name,
            Qt.TextElideMode.ElideRight,
            available_width_in_pixels,
        )
