import re
from datetime import datetime

from chess.pgn import FileExporter, Game as PgnGame, read_game
from PySide6.QtWidgets import QApplication

from strikechess.utils import is_valid_position


class PgnService:
    """Portable Game Notation (PGN) file loading and saving."""

    def load_game(self, file_path: str, game: GameService) -> None:
        """Load game from PGN file at `file_path` into `game`."""
        with open(file_path, encoding="utf-8", errors="replace") as game_file:
            pgn_game: PgnGame = read_game(game_file) or PgnGame()

        if not pgn_game.mainline_moves() and "FEN" not in pgn_game.headers:
            raise ValueError(
                QApplication.translate(
                    "PgnService",
                    "Cannot load the game.\n\n"
                    "No valid PGN game was found.\n"
                    "Try selecting a different PGN file.",
                )
            )

        if pgn_game.errors or not is_valid_position(pgn_game.board()):
            raise ValueError(
                QApplication.translate(
                    "PgnService",
                    "Cannot load the game.\n\n"
                    "The PGN content might be invalid.\n"
                    "Check whether your PGN file is corrupted or incomplete.",
                )
            )

        game.load(
            fen=pgn_game.board().fen(),
            moves=list(pgn_game.mainline_moves()),
            result=pgn_game.headers.get("Result", "*"),
        )

    def save_game(
        self,
        file_path: str,
        game: GameService,
        white_name: str,
        black_name: str,
    ) -> None:
        """Save `game` to PGN file at `file_path` with player names."""
        headers: dict[str, str] = {
            "Event": "StrikeChess Game",
            "Site": "?",
            "Date": datetime.now().strftime("%Y.%m.%d"),
            "Round": "1",
            "White": white_name,
            "Black": black_name,
            "Result": game.result,
        }

        pgn_game: PgnGame = PgnGame(headers)
        pgn_game.setup(game.root_fen)
        pgn_game.add_line(game.move_stack)

        with open(file_path, encoding="utf-8", mode="w", newline="\n") as game_file:
            pgn_game.accept(FileExporter(game_file))

    def suggest_file_name(self, white_name: str, black_name: str) -> str:
        """Suggest PGN file name based on player names and timestamp."""
        timestamp: str = datetime.now().strftime("%Y.%m.%d %H-%M-%S")
        return self._sanitize(f"{white_name} versus {black_name} ({timestamp}).pgn")

    def _sanitize(self, name: str) -> str:
        """Replace unsafe characters in `name` with underscores."""
        return re.sub(r'[<>:"/\\|?*]', "_", name)
