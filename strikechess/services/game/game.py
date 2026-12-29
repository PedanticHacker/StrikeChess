from dataclasses import dataclass

from chess import STARTING_FEN, Color
from PySide6.QtCore import QObject, Signal, Slot

from strikechess.services.game.arbiter import Arbiter
from strikechess.services.game.history import MoveHistory


@dataclass(frozen=True)
class GameRecord:
    """Game as it is written in PGN file."""

    black_name: str = "?"
    fen: str = STARTING_FEN
    moves: tuple[Move, ...] = ()
    result: str = "*"
    white_name: str = "?"


class Game(QObject):
    """Chess game with signals for changes in it."""

    ended: ClassVar[Signal] = Signal()
    move_awaited: ClassVar[Signal] = Signal()
    move_pushed: ClassVar[Signal] = Signal(str)
    moves_changed: ClassVar[Signal] = Signal()
    position_changed: ClassVar[Signal] = Signal()
    started: ClassVar[Signal] = Signal()

    def __init__(self) -> None:
        super().__init__()

        self._arbiter: Arbiter = Arbiter()

        self.history: MoveHistory = MoveHistory.from_fen(STARTING_FEN)
        self.identity: object = object()

    @property
    def position(self) -> Position:
        """Current position, not latest one if viewing history."""
        return self.history.current_position

    @property
    def record(self) -> GameRecord:
        """Record of game without player names."""
        return GameRecord(
            fen=self.history.positions[0].fen(),
            moves=tuple(self.history.latest_position.move_stack),
            result=self.result,
        )

    @property
    def result(self) -> str:
        """Result in PGN format, or * if game is not over."""
        return self._arbiter.result(self.history.latest_position)

    def reset(self, fen: str = STARTING_FEN) -> None:
        """Reset game to start from position in `fen`."""
        self.load(GameRecord(fen=fen))

    def load(self, record: GameRecord) -> None:
        """Load game from `record`."""
        self._arbiter = Arbiter(record.result)

        self.history = MoveHistory.from_fen(record.fen)
        self.identity = object()

        for move in record.moves:
            self.history.push(move)

        self.moves_changed.emit()
        self.started.emit()
        self._send_position()

    def push(self, move: Move) -> None:
        """Push `move`, replacing any later moves."""
        self.history.push(move)

        self.move_pushed.emit(self.history.moves[-1])
        self.moves_changed.emit()
        self._send_position()

    @Slot(Color)
    def end_by_clock(self, player_color: Color) -> None:
        """End game because clock of `player_color` expired."""
        self._arbiter.player_with_expired_clock = player_color
        self.ended.emit()

    @Slot(int)
    def set_position_after(self, move_index: int) -> None:
        """Set position after move at `move_index`, initial if -1."""
        if move_index == self.history.index:
            return

        self.history.index = move_index
        self.position_changed.emit()

        if self.is_awaiting_move():
            self.move_awaited.emit()

    def is_awaiting_move(self) -> bool:
        """Return True if player on turn can continue game."""
        return not self.is_viewing_history() and not self.is_over_by_result()

    def is_in_progress(self) -> bool:
        """Return True if moves were played or position is custom."""
        return bool(self.history.moves) or self.position.fen() != STARTING_FEN

    def is_over_by_clock(self) -> bool:
        """Return True if game is over because clock expired."""
        return self._arbiter.player_with_expired_clock is not None

    def is_over_by_result(self) -> bool:
        """Return True if game ended by rules, clock, or PGN result."""
        return self.result != "*"

    def is_over_by_rules(self) -> bool:
        """Return True if game is over by rules alone."""
        return self.history.latest_position.is_over()

    def is_viewing_history(self) -> bool:
        """Return True if current position is not latest one."""
        return self.history.index != len(self.history.moves) - 1

    def _send_position(self) -> None:
        """Send signals for new position and awaited move or end."""
        self.position_changed.emit()

        if self.is_over_by_result():
            self.ended.emit()
        else:
            self.move_awaited.emit()
