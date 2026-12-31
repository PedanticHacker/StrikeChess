from dataclasses import dataclass

from PySide6.QtCore import QEasingCurve, QObject, QPointF, QVariantAnimation, Signal, Slot

AnimationDurationInMilliseconds: Final[int] = 350


@dataclass(frozen=True)
class DraggedPiece:
    """Piece and origin square for drag-and-drop gesture."""

    origin_square: Square
    piece: Piece


class PieceDragger(QObject):
    """Dragger for piece until it is dropped or slid back."""

    changed: ClassVar[Signal] = Signal()

    def __init__(self, game: CurrentGame, human_player: HumanPlayer) -> None:
        super().__init__()

        self._game: CurrentGame = game
        self._human_player: HumanPlayer = human_player

        self.dragged_piece: DraggedPiece | None = None
        self.is_sliding_back: bool = False
        self.point: QPointF = QPointF()

        self._animation: QVariantAnimation = QVariantAnimation(self)
        self._animation.setDuration(AnimationDurationInMilliseconds)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.finished.connect(self.stop)
        self._animation.valueChanged.connect(self.move_to)

        self._game.ended.connect(self.stop)
        self._game.position_changed.connect(self.stop_if_piece_is_gone)

    @property
    def target_squares(self) -> list[Square]:
        """Legal target squares for piece while it is dragged."""
        if self.is_dragging():
            return self._game.position.legal_target_squares(self.dragged_piece.origin_square)

        return []

    def is_dragging(self) -> bool:
        """Return True if piece is dragged and not sliding back."""
        return self.dragged_piece is not None and not self.is_sliding_back

    def draggable_piece_at(
        self,
        point: QPointF,
        board_geometry: BoardGeometry,
    ) -> DraggedPiece | None:
        """Get piece at `point` in `board_geometry` if draggable."""
        square: Square | None = board_geometry.square_at(point)
        piece: Piece | None = None if square is None else self._game.position.piece_at(square)

        if piece is None or not self._human_player.can_move(piece):
            return None

        return DraggedPiece(square, piece)

    def start_at(self, point: QPointF, board_geometry: BoardGeometry) -> None:
        """Start dragging piece at `point` in `board_geometry`."""
        if self.dragged_piece is None:
            self.dragged_piece = self.draggable_piece_at(point, board_geometry)
            self.move_to(point)

    @Slot(QPointF)
    def move_to(self, point: QPointF) -> None:
        """Move dragged piece to `point`."""
        self.point = point
        self.changed.emit()

    def drop_at(self, point: QPointF, board_geometry: BoardGeometry) -> None:
        """Drop piece at `point` in `board_geometry` if legal."""
        origin_square: Square = self.dragged_piece.origin_square
        target_square: Square | None = board_geometry.square_at(point)

        if target_square in self.target_squares:
            self._human_player.play(self._game.position.find_move(origin_square, target_square))
            self.stop()
        else:
            self._slide_back(point, board_geometry.square_center(origin_square))

    @Slot()
    def stop(self) -> None:
        """Stop dragging piece."""
        self.dragged_piece = None
        self.is_sliding_back = False
        self.changed.emit()

    @Slot()
    def stop_if_piece_is_gone(self) -> None:
        """Stop dragging if piece is no longer on its square."""
        if not self.is_dragging():
            return

        piece: Piece | None = self._game.position.piece_at(self.dragged_piece.origin_square)

        if piece != self.dragged_piece.piece:
            self.stop()

    def _slide_back(self, point: QPointF, origin_point: QPointF) -> None:
        """Slide piece back from `point` to `origin_point`."""
        self.is_sliding_back = True

        self._animation.setStartValue(point)
        self._animation.setEndValue(origin_point)
        self._animation.start()
