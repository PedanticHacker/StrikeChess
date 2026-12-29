from dataclasses import dataclass

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, Slot
from PySide6.QtWidgets import QProgressBar

from strikechess.services.engine import Analysis

MaximumFillValue: Final[int] = 1000
MiddleFillValue: Final[int] = MaximumFillValue // 2


@dataclass(frozen=True)
class Evaluation:
    """Evaluation score as text and as fill value of bar."""

    fill_value: int
    text: str

    @classmethod
    def from_score(cls, score: Score) -> Self:
        """Create evaluation from `score` of engine."""
        if score.is_mate():
            moves_to_mate: int = score.mate() or 0
            return cls(0 if moves_to_mate > 0 else MaximumFillValue, f"#{moves_to_mate:+}")

        centipawns: int = score.score() or 0
        return cls(
            fill_value=max(0, min(MaximumFillValue, MiddleFillValue - centipawns)),
            text=f"{centipawns / 100:+.2f}" if centipawns else "0.00",
        )


class EvaluationBar(QProgressBar):
    """Vertical bar with animatable chunk showing evaluation score."""

    def __init__(
        self,
        board_orientation: BoardOrientation,
        position_analyzer: PositionAnalyzer,
    ) -> None:
        super().__init__()

        self._animation: QPropertyAnimation = QPropertyAnimation(self, b"value")
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.valueChanged.connect(self.update)

        self.setFixedWidth(50)
        self.setOrientation(Qt.Orientation.Vertical)
        self.setRange(0, MaximumFillValue)

        size_policy: QSizePolicy = self.sizePolicy()
        size_policy.setRetainSizeWhenHidden(True)
        self.setSizePolicy(size_policy)

        board_orientation.changed.connect(self.invert_fill)

        position_analyzer.position_analyzed.connect(self.show_evaluation)
        position_analyzer.started.connect(self.show)
        position_analyzer.stopped.connect(self.hide)
        position_analyzer.stopped.connect(self.reset_appearance)

        self.hide()
        self.invert_fill(board_orientation.is_white_at_bottom)

    @Slot(bool)
    def invert_fill(self, is_white_at_bottom: bool) -> None:
        """Set chunk direction based on `is_white_at_bottom`."""
        self.setInvertedAppearance(is_white_at_bottom)

    @Slot()
    def reset_appearance(self) -> None:
        """Rewind chunk and clear evaluation text."""
        self._animation.stop()
        self.reset()

    @Slot(Analysis)
    def show_evaluation(self, analysis: Analysis) -> None:
        """Show evaluation of `analysis` as text and animated chunk."""
        evaluation: Evaluation = Evaluation.from_score(analysis.score)
        self.setFormat(evaluation.text)
        self._animation.setEndValue(evaluation.fill_value)
        self._animation.start()
