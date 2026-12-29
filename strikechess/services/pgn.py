import re
from datetime import datetime

from chess.pgn import FileExporter, Game as PgnGame, read_game

from strikechess.services.game import GameRecord, Position


class InvalidGameError(ValueError):
    """PGN file has game that cannot be loaded."""


class NoGameError(ValueError):
    """PGN file has no game."""


class PgnReader:
    """Reading game from Portable Game Notation (PGN) file."""

    def read(self, file_path: str) -> GameRecord:
        """Read game from PGN file at `file_path`."""
        with open(file_path, encoding="utf-8", errors="replace") as game_file:
            pgn_game: PgnGame = read_game(game_file) or PgnGame()

        if not pgn_game.mainline_moves() and "FEN" not in pgn_game.headers:
            raise NoGameError

        if pgn_game.errors or not self._is_supported(pgn_game.board()):
            raise InvalidGameError

        result: str = pgn_game.headers.get("Result", "*")

        return GameRecord(
            fen=pgn_game.board().fen(),
            moves=tuple(pgn_game.mainline_moves()),
            result=result if result in ("0-1", "1-0", "1/2-1/2") else "*",
        )

    def _is_supported(self, board: Board) -> bool:
        """Return True if `board` is for standard chess and valid."""
        is_standard_chess: bool = board.uci_variant == "chess" and not board.chess960
        return is_standard_chess and Position.from_fen(board.fen()) is not None


class PgnWriter:
    """Writing game to Portable Game Notation (PGN) file."""

    def write(self, file_path: str, game_record: GameRecord) -> None:
        """Write `game_record` to PGN file at `file_path`."""
        headers: dict[str, str] = {
            "Event": "StrikeChess Game",
            "Site": "?",
            "Date": datetime.now().strftime("%Y.%m.%d"),
            "Round": "1",
            "White": game_record.white_name,
            "Black": game_record.black_name,
            "Result": game_record.result,
        }

        pgn_game: PgnGame = PgnGame(headers)
        pgn_game.setup(game_record.fen)
        pgn_game.add_line(game_record.moves)

        with open(file_path, encoding="utf-8", mode="w", newline="\n") as game_file:
            pgn_game.accept(FileExporter(game_file))

    def suggest_file_name(self, white_name: str, black_name: str) -> str:
        """Suggest PGN file name based on player names and timestamp."""
        timestamp: str = datetime.now().strftime("%Y.%m.%d %H-%M-%S")
        return self._sanitize(f"{white_name} versus {black_name} ({timestamp}).pgn")

    def _sanitize(self, name: str) -> str:
        """Replace unsafe characters in `name` with underscores."""
        return re.sub(r'[<>:"/\\|?*]', "_", name)
