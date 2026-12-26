from chess import BB_SQUARES, STARTING_FEN, WHITE, Board, Move


class GameService:
    """Chess game logic and state."""

    def __init__(self) -> None:
        self._board: Board = Board()

        self.moves: list[str] = []
        self.positions: list[Board] = []

        self.identity: object = object()
        self.loaded_result: str | None = None
        self.move_index: int = -1
        self.player_with_expired_clock: Color | None = None

    @property
    def board(self) -> Board:
        """Current position as Board object."""
        return self._board

    @property
    def check(self) -> Square | None:
        """Square of king in check, if any."""
        if self._board.is_check():
            return self._board.king(self._board.turn)

        return None

    @property
    def fen(self) -> str:
        """Current position in FEN format."""
        return self._board.fen()

    @property
    def first_move_number(self) -> int:
        """Number of first move, taken from initial position."""
        return self._board.root().fullmove_number

    @property
    def last_move(self) -> Move | None:
        """Last move of current position, if any."""
        return self._board.move_stack[-1] if self._board.move_stack else None

    @property
    def latest_position(self) -> Board:
        """Latest position in game, unaffected by viewing history."""
        return self.positions[-1] if self.positions else self._board

    @property
    def move_stack(self) -> list[Move]:
        """Stack of moves in game, unaffected by viewing history."""
        return self.latest_position.move_stack

    @property
    def result(self) -> str:
        """Game result in PGN format, or * if game is not over."""
        if self.player_with_expired_clock is not None:
            opponent: Color = not self.player_with_expired_clock

            if self.latest_position.has_insufficient_material(opponent):
                return "1/2-1/2"

            return "1-0" if opponent == WHITE else "0-1"

        if self.is_over_by_rules():
            return self.latest_position.result(claim_draw=True)

        return self.loaded_result or "*"

    @property
    def root_fen(self) -> str:
        """Initial position in FEN format."""
        return self._board.root().fen()

    @property
    def turn(self) -> Color:
        """Color of player on current turn."""
        return self._board.turn

    def reset(self, fen: str = STARTING_FEN) -> None:
        """Reset game to start from position in `fen`."""
        self._board.set_fen(fen)

        self.identity = object()
        self.loaded_result = None
        self.move_index = -1
        self.player_with_expired_clock = None

        self.moves.clear()
        self.positions.clear()

        self._add_ellipsis_as_first_move()

    def load(self, moves: list[Move], fen: str, result: str) -> None:
        """Load game based on `moves`, `fen`, and `result`."""
        self.reset(fen)

        for move in moves:
            self.push(move)

        if result in ("1-0", "0-1", "1/2-1/2") and not self.is_over_by_rules():
            self.loaded_result = result

    def push(self, move: Move) -> None:
        """Push `move`, replacing any later moves."""
        self._delete_data_after_index()

        san_move: str = self._board.san_and_push(move)
        self.moves.append(san_move)

        position: Board = self._board.copy()
        self.positions.append(position)

        self.move_index = len(self.moves) - 1

    def end_by_clock(self, player_color: Color) -> None:
        """End game because clock of `player_color` expired."""
        self.player_with_expired_clock = player_color

    def find_legal_move(self, origin_square: Square, target_square: Square) -> Move:
        """Find legal move from `origin_square` to `target_square`."""
        return self._board.find_move(origin_square, target_square)

    def legal_target_squares(self, square: Square | None) -> list[Square]:
        """Get legal target squares for piece at `square`."""
        if square is None:
            return []

        square_mask: int = BB_SQUARES[square]
        moves: Iterator[Move] = self._board.generate_legal_moves(square_mask)
        return [move.to_square for move in moves]

    def set_position_after(self, move_index: int) -> None:
        """Set position after move at `move_index`, initial if -1."""
        if move_index == -1:
            self._board = self._board.root()
        else:
            self._board = self.positions[move_index].copy()

        self.move_index = move_index

    def board_copy(self) -> Board:
        """Get copy of current position, unaffected by game updates."""
        return self._board.copy()

    def piece_at(self, square: Square | None) -> Piece | None:
        """Get piece at `square`, if any."""
        return None if square is None else self._board.piece_at(square)

    def gives_check(self, move: Move) -> bool:
        """Return True if `move` puts opponent's king in check."""
        return self._board.gives_check(move)

    def is_capture(self, move: Move) -> bool:
        """Return True if `move` is capture."""
        return self._board.is_capture(move)

    def is_castling(self, move: Move) -> bool:
        """Return True if `move` is castling."""
        return self._board.is_castling(move)

    def is_in_progress(self) -> bool:
        """Return True if moves were played or position is custom."""
        return bool(self.moves) or self.fen != STARTING_FEN

    def is_legal(self, move: Move) -> bool:
        """Return True if `move` is legal."""
        return self._board.is_legal(move)

    def is_over_by_clock(self) -> bool:
        """Return True if game is over because clock expired."""
        return self.player_with_expired_clock is not None

    def is_over_by_result(self) -> bool:
        """Return True if game ended by rules, clock, or PGN result."""
        return self.result != "*"

    def is_over_by_rules(self) -> bool:
        """Return True if game is over by rules alone."""
        return _is_game_over(self.latest_position)

    def is_over_by_rules_after(self, move: Move) -> bool:
        """Return True if game is over by rules after `move`."""
        board: Board = self._board.copy()
        board.push(move)
        return _is_game_over(board)

    def is_viewing_history(self) -> bool:
        """Return True if current position is not latest one."""
        return self.move_index != len(self.moves) - 1

    def _delete_data_after_index(self) -> None:
        """Delete moves and positions after internal move index."""
        del self.moves[self.move_index + 1 :]
        del self.positions[self.move_index + 1 :]

    def _add_ellipsis_as_first_move(self) -> None:
        """Add ellipsis as White's missing move if Black starts."""
        if self._board.turn != WHITE:
            self.move_index = 0
            self.moves.append("...")
            self.positions.append(self._board.copy())


def _is_game_over(board: Board) -> bool:
    """Return True if game on `board` is over by rules."""
    return board.is_game_over() or board.is_repetition() or board.is_fifty_moves()
