import re

from PySide6.QtCore import Slot
from PySide6.QtWidgets import QLabel

from strikechess.services.engine import Analysis


class VariationLabel(QLabel):
    """Label showing variation that engine suggests."""

    def __init__(self, position_analyzer: PositionAnalyzer) -> None:
        super().__init__()

        self.setFixedWidth(200)

        position_analyzer.position_analyzed.connect(self.show_variation)
        position_analyzer.started.connect(self.show)
        position_analyzer.stopped.connect(self.clear)
        position_analyzer.stopped.connect(self.hide)

        self.hide()

    @Slot(Analysis)
    def show_variation(self, analysis: Analysis) -> None:
        """Show variation of `analysis`, one line for each move."""
        self.setText(re.sub(r"\s(?=\d+\.)", "\n", analysis.variation))
