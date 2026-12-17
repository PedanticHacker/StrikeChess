import re
from functools import partial

from chess import Move
from chess.engine import Score
from PySide6.QtCore import QObject, QThreadPool, Signal, Slot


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

        self._engine.move_analyzed.connect(self.show_move_arrow)
        self._engine.score_analyzed.connect(self.animate_evaluation)
        self._engine.variation_analyzed.connect(self.show_variation)

    def start(self) -> None:
        """Start analyzing current position."""
        self._engine_analysis_label.show()
        self._evaluation_bar.show()

        self._request_analysis()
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

    @Slot(Score)
    def animate_evaluation(self, score: Score) -> None:
        """Show position evaluation based on `score`."""
        if not self._engine.is_analyzing:
            return

        self._evaluation_bar.animate(score)

    @Slot(Move)
    def show_move_arrow(self, move: Move) -> None:
        """Show `move` as arrow on board."""
        if not self._engine.is_analyzing:
            return

        self._board.set_arrow(move)

    @Slot(str)
    def show_variation(self, variation: str) -> None:
        """Show `variation`, starting each move number on new line."""
        if not self._engine.is_analyzing:
            return

        formatted_variation: str = re.sub(r"\s(?=\d+\.)", "\n", variation)
        self._engine_analysis_label.setText(formatted_variation)

    def _request_analysis(self) -> None:
        """Request engine to analyze current position."""
        self._engine.is_analyzing = True
        self._notifications_label.setText(self.tr("Analyzing..."))

        QThreadPool.globalInstance().start(
            partial(
                self._engine.start_analysis,
                self._game.board_copy(),
                self._game.identity,
            )
        )
