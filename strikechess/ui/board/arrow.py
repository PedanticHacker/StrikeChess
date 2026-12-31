from PySide6.QtCore import QObject, Signal, Slot

from strikechess.services.engine import Analysis


class MoveArrow(QObject):
    """Arrow for last move, or for analyzed move during analysis."""

    changed: ClassVar[Signal] = Signal()

    def __init__(self, game: CurrentGame, position_analyzer: PositionAnalyzer) -> None:
        super().__init__()

        self._game: CurrentGame = game

        self.squares: list[tuple[Square, Square]] = []

        self._game.position_changed.connect(self.point_to_last_move)

        position_analyzer.position_analyzed.connect(self.point_to_analyzed_move)
        position_analyzer.stopped.connect(self.point_to_last_move)

    @Slot(Analysis)
    def point_to_analyzed_move(self, analysis: Analysis) -> None:
        """Point arrow to move of `analysis`."""
        self._point_to(analysis.move)

    @Slot()
    def point_to_last_move(self) -> None:
        """Point arrow to last move of current position, if any."""
        self._point_to(self._game.position.last_move)

    def _point_to(self, move: Move | None) -> None:
        """Point arrow to `move`, or clear it if there is none."""
        self.squares = [(move.from_square, move.to_square)] if move else []
        self.changed.emit()
