from dataclasses import dataclass, field

from chess import BLACK

from strikechess.services.position import Position


@dataclass
class MoveHistory:
    """Moves and positions for browsing game."""

    positions: list[Position]
    current_move_index: int = -1
    san_moves: list[str] = field(default_factory=list)

    @classmethod
    def from_fen(cls, fen: str) -> Self:
        """Create history from `fen`, with ellipsis if Black starts."""
        position: Position = Position(fen)
        history: Self = cls([position])

        if position.turn == BLACK:
            history._add("...", position)

        return history

    @property
    def current_position(self) -> Position:
        """Position after current move, initial if its index is -1."""
        return self.positions[self.current_move_index + 1]

    @property
    def first_move_number(self) -> int:
        """Number of first move, taken from initial position."""
        return self.positions[0].fullmove_number

    @property
    def latest_position(self) -> Position:
        """Position after last move, even if current move is earlier."""
        return self.positions[-1]

    def push(self, move: Move) -> None:
        """Push `move` after current move, replacing any later moves."""
        position: Position = self.current_position.copy()
        san_move: str = position.san_and_push(move)
        self._add(san_move, position)

    def _add(self, san_move: str, position: Position) -> None:
        """Add `san_move` and `position` after it at next index."""
        self.current_move_index += 1
        self.san_moves[self.current_move_index :] = [san_move]
        self.positions[self.current_move_index + 1 :] = [position]
