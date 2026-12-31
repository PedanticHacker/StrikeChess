from dataclasses import dataclass

from chess import svg

svg.XX = "<circle id='xx' r='4.5' cx='22.5' cy='22.5' stroke='#303030' fill='#e5e5e5'/>"


@dataclass(frozen=True)
class BoardImage:
    """Image for board, without piece being dragged."""

    arrows: list[tuple[Square, Square]]
    checked_king_square: Square | None
    colors: dict[str, str]
    is_white_at_bottom: bool
    position: Position
    target_squares: list[Square]

    def svg_data(self) -> bytes:
        """Convert image to SVG data as bytes."""
        svg_board: str = svg.board(
            arrows=self.arrows,
            board=self.position,
            check=self.checked_king_square,
            colors=self.colors,
            orientation=self.is_white_at_bottom,
            squares=self.target_squares,
        )
        return svg_board.encode()
