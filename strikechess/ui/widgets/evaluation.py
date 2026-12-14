from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtWidgets import QProgressBar

MaximumFillValue: Final[int] = 1000
MiddleFillValue: Final[int] = MaximumFillValue // 2


class EvaluationBar(QProgressBar):
    """Vertical bar with animatable chunk showing evaluation score."""

    def __init__(self) -> None:
        super().__init__()

        self._animation: QPropertyAnimation = QPropertyAnimation(self, b"value")
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.valueChanged.connect(self.update)

        self.setFixedWidth(50)
        self.setRange(0, MaximumFillValue)
        self.setOrientation(Qt.Orientation.Vertical)

        size_policy: QSizePolicy = self.sizePolicy()
        size_policy.setRetainSizeWhenHidden(True)
        self.setSizePolicy(size_policy)

    def invert_fill(self, is_white_at_bottom: bool) -> None:
        """Set chunk direction based on `is_white_at_bottom`."""
        self.setInvertedAppearance(is_white_at_bottom)

    def reset_appearance(self) -> None:
        """Rewind chunk and clear evaluation text."""
        self._animation.stop()
        self.reset()

    def animate(self, evaluation: Score) -> None:
        """Show `evaluation` as text and as animated chunk."""
        if evaluation.is_mate():
            moves_to_mate: int = evaluation.mate() or 0
            evaluation_text: str = f"#{moves_to_mate:+}"
            animation_value: int = 0 if moves_to_mate > 0 else MaximumFillValue
        else:
            evaluation_score: int = evaluation.score() or 0
            evaluation_text = (
                f"{evaluation_score / 100:+.2f}" if evaluation_score else "0.00"
            )
            animation_value = max(
                0, min(MaximumFillValue, MiddleFillValue - evaluation_score)
            )

        self.setFormat(evaluation_text)
        self._animation.setEndValue(animation_value)
        self._animation.start()
