import re
from datetime import datetime
from io import StringIO

from chess.pgn import Game as PgnGame, read_game
from PySide6.QtWidgets import QApplication

from strikechess.utils import is_valid_position


class PgnService:
    """Portable Game Notation (PGN) parsing and exporting."""

    def parse_game(self, pgn_text: str) -> tuple[list[Move], str, str]:
        """Parse `pgn_text` into moves, FEN, and result."""
        pgn_data: StringIO = StringIO(pgn_text)
        pgn_game: PgnGame = read_game(pgn_data) or PgnGame()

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

        fen: str = pgn_game.board().fen()
        result: str = pgn_game.headers.get("Result", "*")
        moves: list[Move] = list(pgn_game.mainline_moves())
        return moves, fen, result

    def create_game(
        self,
        game: GameService,
        human_name: str,
        engine_name: str,
        is_engine_white: bool,
    ) -> PgnGame:
        """Create PGN game from `game`."""
        headers: dict[str, str] = {
            "Event": "StrikeChess Game",
            "Site": "?",
            "Date": datetime.now().strftime("%Y.%m.%d"),
            "Round": "1",
            "White": engine_name if is_engine_white else human_name,
            "Black": human_name if is_engine_white else engine_name,
            "Result": game.result("pgn"),
        }

        pgn_game: PgnGame = PgnGame(headers)
        pgn_game.setup(game.root_fen)
        pgn_game.add_line(game.move_stack)
        return pgn_game

    def suggest_file_name(
        self,
        human_name: str,
        engine_name: str,
        is_engine_white: bool,
    ) -> str:
        """Suggest PGN file name based on player names and timestamp."""
        timestamp: str = datetime.now().strftime("%Y.%m.%d %H-%M-%S")
        black: str = self._sanitize(human_name if is_engine_white else engine_name)
        white: str = self._sanitize(engine_name if is_engine_white else human_name)
        return f"{white} versus {black} ({timestamp}).pgn"

    def _sanitize(self, name: str) -> str:
        """Replace unsafe characters in `name` with underscores."""
        return re.sub(r'[<>:"/\\|?*]', "_", name)
