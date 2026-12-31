import re
from datetime import datetime

from chess.pgn import FileExporter, Game as PgnGame, read_game

from strikechess.services.game import GameNotation
from strikechess.services.position import Position


class InvalidGameError(ValueError):
    """Error for PGN file with invalid game."""


class NoGameError(ValueError):
    """Error for PGN file without game."""


class PgnReader:
    """Reader for games in Portable Game Notation (PGN) files."""

    def read(self, file_path: str) -> GameNotation:
        """Read game from PGN file at `file_path`."""
        with open(file_path, encoding="utf-8", errors="replace") as game_file:
            pgn_game: PgnGame = read_game(game_file) or PgnGame()

        if not pgn_game.mainline_moves() and "FEN" not in pgn_game.headers:
            raise NoGameError

        if pgn_game.errors or not self._is_supported(pgn_game.board()):
            raise InvalidGameError

        result: str = pgn_game.headers.get("Result", "*")

        return GameNotation(
            fen=pgn_game.board().fen(),
            moves=tuple(pgn_game.mainline_moves()),
            result=result if result in ("0-1", "1-0", "1/2-1/2") else "*",
        )

    def _is_supported(self, board: Board) -> bool:
        """Return True if `board` uses standard rules and is valid."""
        is_standard_chess: bool = board.uci_variant == "chess" and not board.chess960
        return is_standard_chess and Position.from_fen(board.fen()) is not None


class PgnWriter:
    """Writer for games in Portable Game Notation (PGN) files."""

    def write(self, file_path: str, game_notation: GameNotation) -> None:
        """Write `game_notation` to PGN file at `file_path`."""
        headers: dict[str, str] = {
            "Event": "StrikeChess Game",
            "Site": "?",
            "Date": datetime.now().strftime("%Y.%m.%d"),
            "Round": "1",
            "White": game_notation.white_name,
            "Black": game_notation.black_name,
            "Result": game_notation.result,
        }

        pgn_game: PgnGame = PgnGame(headers)
        pgn_game.setup(game_notation.fen)
        pgn_game.add_line(game_notation.moves)

        with open(file_path, encoding="utf-8", mode="w", newline="\n") as game_file:
            pgn_game.accept(FileExporter(game_file))

    def suggest_file_name(self, white_name: str, black_name: str) -> str:
        """Suggest PGN file name based on player names and timestamp."""
        timestamp: str = datetime.now().strftime("%Y.%m.%d %H-%M-%S")
        return self._sanitize(f"{white_name} versus {black_name} ({timestamp}).pgn")

    def _sanitize(self, name: str) -> str:
        """Replace unsafe characters in `name` with underscores."""
        return re.sub(r'[<>:"/\\|?*]', "_", name)
