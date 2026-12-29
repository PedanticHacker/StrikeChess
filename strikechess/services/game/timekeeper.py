from chess import BLACK, WHITE, Color
from chess.engine import Limit
from PySide6.QtCore import QElapsedTimer, QObject, Qt, QTimer, Signal, Slot

CountdownIntervalInMilliseconds: Final[int] = 30
NanosecondsPerSecond: Final[int] = 1_000_000_000


class Countdown(QObject):
    """Countdown of player's remaining time."""

    expired: ClassVar[Signal] = Signal(Color)
    time_changed: ClassVar[Signal] = Signal()

    def __init__(self, player_color: Color) -> None:
        super().__init__()

        self.player_color: Color = player_color
        self.time: float = 0.0

        self._timer: QTimer = QTimer(self)
        self._timer.setInterval(CountdownIntervalInMilliseconds)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.timeout.connect(self.update_time)

        self._elapsed_timer: QElapsedTimer = QElapsedTimer()

    def reset(self, time: float) -> None:
        """Reset remaining time to `time`, stopping countdown."""
        self._timer.stop()
        self.time = time
        self.time_changed.emit()

    def start(self) -> None:
        """Start countdown unless already active."""
        if self._timer.isActive():
            return

        self._timer.start()
        self._elapsed_timer.start()

    def stop(self) -> None:
        """Stop countdown at remaining time and report if it expires."""
        if not self._timer.isActive():
            return

        self._timer.stop()
        self.update_time()

    def add(self, increment: float) -> None:
        """Add `increment` to remaining time."""
        self.time += increment
        self.time_changed.emit()

    @Slot()
    def update_time(self) -> None:
        """Update remaining time and report if it expires."""
        elapsed_time: float = self._elapsed_timer.nsecsElapsed() / NanosecondsPerSecond
        self._elapsed_timer.start()
        self.time -= elapsed_time

        if self.time <= 0.0:
            self.time = 0.0
            self._timer.stop()
            self.expired.emit(self.player_color)

        self.time_changed.emit()


class Timekeeper(QObject):
    """Timekeeper that starts and stops countdowns of both players."""

    def __init__(self, game: Game, settings: SettingsService) -> None:
        super().__init__()

        self._game: Game = game
        self._settings: SettingsService = settings

        self.countdowns: dict[Color, Countdown] = {
            BLACK: Countdown(BLACK),
            WHITE: Countdown(WHITE),
        }

        for countdown in self.countdowns.values():
            countdown.expired.connect(self._game.end_by_clock)

        self._game.position_changed.connect(self.stop)
        self._game.started.connect(self.reset)
        self._game.turn_started.connect(self.start)

        self._settings.clock_changed.connect(self.apply_time_control)

        self.reset()

    @Slot()
    def apply_time_control(self) -> None:
        """Apply changed time control unless game is in progress."""
        if not self._game.is_in_progress():
            self.reset()

    @Slot()
    def reset(self) -> None:
        """Reset both countdowns to current time control."""
        self._time_control: ClockSettings = self._settings.clock

        for countdown in self.countdowns.values():
            countdown.reset(self._time_control.time + self._time_control.increment)

    @Slot()
    def start(self) -> None:
        """Start countdown of player on turn after first move."""
        if self._game.position.move_stack and self._game.is_awaiting_move():
            self.countdowns[self._game.position.turn].start()

    @Slot()
    def stop(self) -> None:
        """Stop both countdowns."""
        for countdown in self.countdowns.values():
            countdown.stop()

    def end_turn(self) -> None:
        """Stop countdown of player on turn and add increment to it."""
        countdown: Countdown = self.countdowns[self._game.position.turn]
        countdown.stop()

        if self._game.position.move_stack and not self._game.is_over_by_result():
            countdown.add(self._time_control.increment)

    def limit(self) -> Limit:
        """Get limit for engine based on both countdowns."""
        return Limit(
            black_clock=self.countdowns[BLACK].time,
            black_inc=self._time_control.increment,
            white_clock=self.countdowns[WHITE].time,
            white_inc=self._time_control.increment,
        )
