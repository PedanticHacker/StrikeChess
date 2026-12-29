from dataclasses import dataclass

from chess import RANK_8, square, square_file, square_rank, square_rotate_180
from PySide6.QtCore import QPointF, QRectF

BoardMarginInSvgUnits: Final[int] = 15
BoardSizeInSvgUnits: Final[int] = 390
SquaresPerRow: Final[int] = 8


@dataclass(frozen=True)
class BoardGeometry:
    """Sizes and points on board that is centered in its widget."""

    widget_width: int
    widget_height: int
    is_white_at_bottom: bool

    @property
    def board_size(self) -> int:
        """Board size in pixels."""
        return min(self.widget_width, self.widget_height)

    @property
    def board_offset(self) -> QPointF:
        """Offset to board, centering it in widget."""
        horizontal_space: int = self.widget_width - self.board_size
        vertical_space: int = self.widget_height - self.board_size
        return QPointF(horizontal_space, vertical_space) / 2

    @property
    def board_margin(self) -> float:
        """Board margin based on board size."""
        return self.board_size * BoardMarginInSvgUnits / BoardSizeInSvgUnits

    @property
    def square_size(self) -> float:
        """Square size based on board size."""
        return (self.board_size - 2 * self.board_margin) / SquaresPerRow

    def square_at(self, point: QPointF) -> Square | None:
        """Get square at `point` on board, if any."""
        column: int = int((point.x() - self.board_margin) // self.square_size)
        row: int = int((point.y() - self.board_margin) // self.square_size)

        if not (0 <= column < SquaresPerRow and 0 <= row < SquaresPerRow):
            return None

        square_at_point: Square = square(column, RANK_8 - row)
        return square_at_point if self.is_white_at_bottom else square_rotate_180(square_at_point)

    def square_center(self, square: Square) -> QPointF:
        """Get center point of `square` on board."""
        if not self.is_white_at_bottom:
            square = square_rotate_180(square)

        center_offset: float = self.board_margin + self.square_size / 2

        x: float = center_offset + self.square_size * square_file(square)
        y: float = center_offset + self.square_size * (RANK_8 - square_rank(square))
        return QPointF(x, y)

    def piece_area_at(self, point: QPointF) -> QRectF:
        """Get area of piece that is centered at `point` on board."""
        piece_area: QRectF = QRectF(0, 0, self.square_size, self.square_size)
        piece_area.moveCenter(point)
        return piece_area
