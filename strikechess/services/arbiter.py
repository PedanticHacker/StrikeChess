from dataclasses import dataclass

from chess import WHITE


@dataclass
class Arbiter:
    """Arbiter for getting result of current game."""

    color_with_expired_clock: Color | None = None
    pgn_result: str = "*"

    def result(self, latest_position: Position) -> str:
        """Get result in PGN format based on `latest_position`."""
        if self.color_with_expired_clock is not None:
            return self._result_by_clock(latest_position)

        if latest_position.is_game_over_by_rules():
            return latest_position.result(claim_draw=True)

        return self.pgn_result

    def _result_by_clock(self, latest_position: Position) -> str:
        """Get result by clock based on `latest_position`."""
        opponent_color: Color = not self.color_with_expired_clock

        if latest_position.has_insufficient_material(opponent_color):
            return "1/2-1/2"

        return "1-0" if opponent_color == WHITE else "0-1"
