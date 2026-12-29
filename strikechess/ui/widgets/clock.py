from enum import StrEnum

from chess import WHITE
from PySide6.QtCore import QSize, Slot
from PySide6.QtWidgets import QLCDNumber

TenthsThresholdInSeconds: Final[float] = 10.0


class ClockStyleSheet(StrEnum):
    """Qt Style Sheets (QSS) for clock widgets."""

    Black = "color: white; background-color: black;"
    White = "color: black; background-color: white;"


class ChessClock(QLCDNumber):
    """Player's clock showing time of countdown."""

    def __init__(self, countdown: Countdown) -> None:
        super().__init__()

        self._countdown: Countdown = countdown

        self.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.setStyleSheet(
            ClockStyleSheet.White if countdown.player_color == WHITE else ClockStyleSheet.Black
        )

        self._countdown.time_changed.connect(self.show_time)

        self.show_time()

    def sizeHint(self) -> QSize:
        """Get preferred clock size."""
        return QSize(200, 50)

    @Slot()
    def show_time(self) -> None:
        """Show time of countdown."""
        time_as_text: str = self._format(self._countdown.time)
        self.setDigitCount(len(time_as_text))
        self.display(time_as_text)

    def _format(self, time: float) -> str:
        """Format `time` as hh:mm:ss, mm:ss, or mm:ss.s."""
        time_in_tenths_of_second: int = int(time * 10)
        time_in_seconds, tenths_of_second = divmod(time_in_tenths_of_second, 10)
        hours, remaining_time = divmod(time_in_seconds, 3600)
        minutes, seconds = divmod(remaining_time, 60)

        if time < TenthsThresholdInSeconds:
            return f"{minutes:02}:{seconds:02}.{tenths_of_second}"

        return f"{hours:02}:{minutes:02}:{seconds:02}" if hours else f"{minutes:02}:{seconds:02}"
