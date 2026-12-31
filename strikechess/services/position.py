from chess import BB_SQUARES, Board

MaximumFullmoveNumber: Final[int] = 100_000
MaximumHalfmoveClock: Final[int] = 32767


class Position(Board):
    """Position for showing, playing, and analyzing."""

    @classmethod
    def from_fen(cls, fen: str) -> Self | None:
        """Create position from `fen`, or None if `fen` is invalid."""
        try:
            position: Self = cls(fen)
        except (IndexError, ValueError):
            return None

        return position if position._is_supported() else None

    @property
    def checked_king_square(self) -> Square | None:
        """Square of king in check, if any."""
        return self.king(self.turn) if self.is_check() else None

    @property
    def last_move(self) -> Move | None:
        """Move that led to position, if any."""
        return self.move_stack[-1] if self.move_stack else None

    def is_game_over_by_rules(self) -> bool:
        """Return True if position or past moves end game by rules."""
        return self.is_game_over() or self.is_repetition() or self.is_fifty_moves()

    def legal_target_squares(self, origin_square: Square) -> list[Square]:
        """Get legal target squares for piece at `origin_square`."""
        moves: Iterator[Move] = self.generate_legal_moves(BB_SQUARES[origin_square])
        return [move.to_square for move in moves]

    def _is_supported(self) -> bool:
        """Return True if position is valid and engines support it."""
        return (
            self.is_valid()
            and self.fullmove_number <= MaximumFullmoveNumber
            and self.halfmove_clock <= MaximumHalfmoveClock
        )
