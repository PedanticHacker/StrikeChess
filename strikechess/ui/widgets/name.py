from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

LabelBordersInPixels: Final[int] = 2


class NameLabel(QLabel):
    """Label showing player's name, shortened if too wide."""

    def __init__(self) -> None:
        super().__init__()

        self.setFixedHeight(24)
        self.setFixedWidth(200)

    def show_name(self, name: str) -> None:
        """Show `name`, shortened with ellipsis if too wide."""
        available_width_in_pixels: int = self.width() - LabelBordersInPixels
        font_metrics: QFontMetrics = self.fontMetrics()
        self.setText(
            font_metrics.elidedText(
                name,
                Qt.TextElideMode.ElideRight,
                available_width_in_pixels,
            )
        )
