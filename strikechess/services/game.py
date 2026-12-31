from dataclasses import dataclass

from chess import STARTING_FEN, Color
from PySide6.QtCore import QObject, Signal, Slot

from strikechess.services.arbiter import Arbiter
from strikechess.services.history import MoveHistory


@dataclass(frozen=True)
class GameNotation:
    """Game notation for PGN file."""

    black_name: str = "?"
    fen: str = STARTING_FEN
    moves: tuple[Move, ...] = ()
    result: str = "*"
    white_name: str = "?"


class CurrentGame(QObject):
    """Current game for playing and browsing moves."""

    ended: ClassVar[Signal] = Signal()
    move_pushed: ClassVar[Signal] = Signal(str)
    move_requested: ClassVar[Signal] = Signal()
    moves_changed: ClassVar[Signal] = Signal()
    position_changed: ClassVar[Signal] = Signal()
    started: ClassVar[Signal] = Signal()

    def __init__(self) -> None:
        super().__init__()

        self._arbiter: Arbiter = Arbiter()

        self.history: MoveHistory = MoveHistory.from_fen(STARTING_FEN)
        self.identity: object = object()

    @property
    def notation(self) -> GameNotation:
        """Notation of game without player names."""
        return GameNotation(
            fen=self.history.positions[0].fen(),
            moves=tuple(self.history.latest_position.move_stack),
            result=self.result,
        )

    @property
    def position(self) -> Position:
        """Current position, not latest if viewing history."""
        return self.history.current_position

    @property
    def result(self) -> str:
        """Result in PGN format, or * if game is not over."""
        return self._arbiter.result(self.history.latest_position)

    def reset(self, fen: str = STARTING_FEN) -> None:
        """Reset game to start from position in `fen`."""
        self.load(GameNotation(fen=fen))

    def load(self, notation: GameNotation) -> None:
        """Load game from `notation`."""
        self._arbiter = Arbiter(pgn_result=notation.result)

        self.history = MoveHistory.from_fen(notation.fen)
        self.identity = object()

        for move in notation.moves:
            self.history.push(move)

        self.moves_changed.emit()
        self.started.emit()
        self._send_position()

    def push(self, move: Move) -> None:
        """Push `move`, replacing any later moves."""
        self.history.push(move)

        self.move_pushed.emit(self.history.san_moves[-1])
        self.moves_changed.emit()
        self._send_position()

    @Slot(Color)
    def end_by_clock(self, player_color: Color) -> None:
        """End game because clock of `player_color` expired."""
        self._arbiter.color_with_expired_clock = player_color
        self.ended.emit()

    @Slot(int)
    def go_to_move(self, move_index: int) -> None:
        """Go to move at `move_index`, or to initial position if -1."""
        if move_index == self.history.current_move_index:
            return

        self.history.current_move_index = move_index
        self.position_changed.emit()

        if self.can_continue():
            self.move_requested.emit()

    def can_continue(self) -> bool:
        """Return True if ongoing game is at its latest position."""
        return not self.is_viewing_history() and not self.is_over()

    def is_empty(self) -> bool:
        """Return True if game has no moves and no custom position."""
        return not self.history.san_moves and self.position.fen() == STARTING_FEN

    def is_over(self) -> bool:
        """Return True if game ended by rules, clock, or PGN result."""
        return self.result != "*"

    def is_over_by_clock(self) -> bool:
        """Return True if game is over because clock expired."""
        return self._arbiter.color_with_expired_clock is not None

    def is_over_by_rules(self) -> bool:
        """Return True if game is over by rules alone."""
        return self.history.latest_position.is_game_over_by_rules()

    def is_viewing_history(self) -> bool:
        """Return True if current position is not latest."""
        return self.history.current_move_index != len(self.history.san_moves) - 1

    def _send_position(self) -> None:
        """Send position, then request move or report end of game."""
        self.position_changed.emit()

        if self.is_over():
            self.ended.emit()
        else:
            self.move_requested.emit()
