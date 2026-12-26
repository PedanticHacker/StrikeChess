import re

from chess import Move
from chess.engine import Score
from PySide6.QtCore import QObject, Signal, Slot


class EngineAnalysis(QObject):
    """Engine analysis of current position."""

    started: ClassVar[Signal] = Signal()
    stopped: ClassVar[Signal] = Signal()

    def __init__(
        self,
        game: GameService,
        engine: EngineService,
        board: SvgBoard,
        evaluation_bar: EvaluationBar,
        notifications_label: QLabel,
        engine_analysis_label: QLabel,
    ) -> None:
        super().__init__()

        self._board: SvgBoard = board
        self._engine: EngineService = engine
        self._engine_analysis_label: QLabel = engine_analysis_label
        self._evaluation_bar: EvaluationBar = evaluation_bar
        self._game: GameService = game
        self._notifications_label: QLabel = notifications_label

        self._engine_analysis_label.hide()
        self._evaluation_bar.hide()

        self._engine.position_analyzed.connect(self.show)

    def start(self) -> None:
        """Start analyzing current position."""
        self._engine_analysis_label.show()
        self._evaluation_bar.show()
        self._notifications_label.setText(self.tr("Analyzing..."))

        self._engine.start_analysis(self._game.board_copy(), self._game.identity)

        self.started.emit()

    def stop(self) -> None:
        """Stop analyzing current position."""
        if not self._engine.is_analyzing:
            return

        self._engine.stop_analysis()

        self._engine_analysis_label.hide()
        self._evaluation_bar.hide()

        self._board.set_last_move_arrow()
        self._engine_analysis_label.clear()
        self._evaluation_bar.reset_appearance()

        self.stopped.emit()

    @Slot(Move, Score, str)
    def show(self, move: Move, score: Score, variation: str) -> None:
        """Show analyzed `move`, `score`, and `variation`."""
        if not self._engine.is_analyzing:
            return

        self._board.set_arrow(move)
        self._evaluation_bar.animate(score)

        formatted_variation: str = re.sub(r"\s(?=\d+\.)", "\n", variation)
        self._engine_analysis_label.setText(formatted_variation)
