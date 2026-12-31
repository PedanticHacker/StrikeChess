from chess import svg
from PySide6.QtCore import QPointF, QSize, Qt, Slot
from PySide6.QtGui import QColor, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtSvgWidgets import QSvgWidget

from strikechess.ui.board.geometry import BoardGeometry
from strikechess.ui.board.image import BoardImage
from strikechess.ui.themes import create_color_property


class SvgBoard(QSvgWidget):
    """Scalable Vector Graphics (SVG) board for dragging pieces."""

    coord: ClassVar[Property] = create_color_property("_coord")
    margin: ClassVar[Property] = create_color_property("_margin")
    square_dark: ClassVar[Property] = create_color_property("_square_dark")
    square_light: ClassVar[Property] = create_color_property("_square_light")

    def __init__(
        self,
        game: CurrentGame,
        board_orientation: BoardOrientation,
        move_arrow: MoveArrow,
        piece_dragger: PieceDragger,
    ) -> None:
        super().__init__()

        self._board_orientation: BoardOrientation = board_orientation
        self._game: CurrentGame = game
        self._move_arrow: MoveArrow = move_arrow
        self._piece_dragger: PieceDragger = piece_dragger

        self._board_image: BoardImage | None = None
        self._cursor_point: QPointF = QPointF()

        self._coord: QColor = QColor()
        self._margin: QColor = QColor()
        self._square_dark: QColor = QColor()
        self._square_light: QColor = QColor()

        self._board_orientation.changed.connect(self.update)
        self._move_arrow.changed.connect(self.update)
        self._piece_dragger.changed.connect(self.update_dragging)

        self.setMinimumSize(300, 300)
        self.setMouseTracking(True)

    def sizeHint(self) -> QSize:
        """Get preferred size, as wide as it is tall."""
        return QSize(self.height(), self.height())

    @Slot()
    def update_dragging(self) -> None:
        """Update cursor and any dragged piece."""
        self._update_cursor()
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Drag piece if draggable."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._cursor_point = self._point_from(event)
            self._piece_dragger.start_at(self._cursor_point, self._board_geometry())

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """Update cursor and move any dragged piece with it."""
        self._cursor_point = self._point_from(event)

        if self._piece_dragger.is_dragging():
            self._piece_dragger.move_to(self._cursor_point)
        else:
            self._update_cursor()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """Drop piece if legal move, else slide it back."""
        if event.button() == Qt.MouseButton.LeftButton and self._piece_dragger.is_dragging():
            self._cursor_point = self._point_from(event)
            self._piece_dragger.drop_at(self._cursor_point, self._board_geometry())

    def paintEvent(self, event: QPaintEvent) -> None:
        """Render board and any dragged piece."""
        board_image: BoardImage = self._current_board_image()

        if board_image != self._board_image:
            self._board_image = board_image
            self.load(board_image.svg_data())
            self.renderer().setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)

        super().paintEvent(event)

        if self._piece_dragger.dragged_piece is not None:
            self._render_piece(self._piece_dragger.dragged_piece.piece, self._piece_dragger.point)

    def resizeEvent(self, event: QResizeEvent) -> None:
        """Notify layout of new size hint."""
        self.updateGeometry()

    def _board_geometry(self) -> BoardGeometry:
        """Get geometry of board at its current size."""
        return BoardGeometry(
            self.width(),
            self.height(),
            self._board_orientation.is_white_at_bottom,
        )

    def _color_names(self) -> dict[str, str]:
        """Get color names for SVG rendering."""
        return {
            "coord": self._coord.name(),
            "margin": self._margin.name(),
            "square dark": self._square_dark.name(),
            "square light": self._square_light.name(),
        }

    def _current_board_image(self) -> BoardImage:
        """Get image of board as it should look now."""
        position: Position = self._game.position

        if self._piece_dragger.dragged_piece is not None:
            position = position.copy()
            position.remove_piece_at(self._piece_dragger.dragged_piece.origin_square)

        return BoardImage(
            arrows=self._move_arrow.squares,
            checked_king_square=self._game.position.checked_king_square,
            colors=self._color_names(),
            is_white_at_bottom=self._board_orientation.is_white_at_bottom,
            position=position,
            target_squares=self._piece_dragger.target_squares,
        )

    def _point_from(self, event: QMouseEvent) -> QPointF:
        """Get point of `event` relative to top-left board corner."""
        return event.position() - self._board_geometry().board_offset

    def _render_piece(self, piece: Piece, point: QPointF) -> None:
        """Render `piece` centered at `point`."""
        board_geometry: BoardGeometry = self._board_geometry()
        renderer: QSvgRenderer = QSvgRenderer(svg.piece(piece).encode())

        painter: QPainter = QPainter(self)
        painter.translate(board_geometry.board_offset)
        renderer.render(painter, board_geometry.piece_area_at(point))
        painter.end()

    def _update_cursor(self) -> None:
        """Update cursor based on dragging and piece under it."""
        if self._piece_dragger.is_dragging():
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        elif self._piece_dragger.draggable_piece_at(self._cursor_point, self._board_geometry()):
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        else:
            self.unsetCursor()
