from dataclasses import replace
from pathlib import Path

from chess import BLACK, WHITE

from strikechess.services.pgn import InvalidGameError, NoGameError, PgnReader, PgnWriter
from strikechess.ui.action import Action
from strikechess.ui.icons import create_svg_icon


class LoadGameAction(Action):
    """Action for loading game from PGN file."""

    def __init__(
        self,
        game: CurrentGame,
        file_manager: FileManager,
        new_game_dialog: NewGameDialog,
        message_dialog: MessageDialog,
    ) -> None:
        super().__init__(create_svg_icon("load-from-pgn"), "Ctrl+O")

        self._file_manager: FileManager = file_manager
        self._game: CurrentGame = game
        self._message_dialog: MessageDialog = message_dialog
        self._new_game_dialog: NewGameDialog = new_game_dialog

        self._pgn_reader: PgnReader = PgnReader()

        self.setStatusTip(
            self.tr("Loads a game from a PGN file, prompts if a game is in progress.")
        )
        self.setText(self.tr("Load from PGN file..."))

    def execute(self) -> None:
        """Load game from PGN file, prompt unless game is empty."""
        if not self._new_game_dialog.is_accepted(
            self.tr("Load Game"),
            self.tr("The current game will be discarded.\nLoad a game from a PGN file anyway?"),
        ):
            return

        file_path: str | None = self._file_manager.select_to_open(
            self.tr("Load Game"),
            self.tr("PGN file (*.pgn)"),
        )

        if file_path is None:
            return

        try:
            game_notation: GameNotation = self._pgn_reader.read(file_path)

        except InvalidGameError:
            self._message_dialog.warn(
                self.tr("Load Error"),
                self.tr(
                    "Cannot load the game.\n\n"
                    "The PGN content might be invalid.\n"
                    "Check whether your PGN file is corrupted or incomplete."
                ),
            )

        except NoGameError:
            self._message_dialog.warn(
                self.tr("Load Error"),
                self.tr(
                    "Cannot load the game.\n\n"
                    "No valid PGN game was found.\n"
                    "Try selecting a different PGN file."
                ),
            )

        except OSError:
            self._message_dialog.warn(
                self.tr("File Error"),
                self.tr(
                    "Cannot read the PGN file.\n\n"
                    "The file might be locked or corrupted.\n"
                    "Check the file permissions and try again."
                ),
            )

        else:
            self._game.load(game_notation)


class NewGameAction(Action):
    """Action for starting new game."""

    def __init__(
        self,
        game: CurrentGame,
        board_orientation: BoardOrientation,
        new_game_dialog: NewGameDialog,
    ) -> None:
        super().__init__(create_svg_icon("new-game"), "Ctrl+N")

        self._board_orientation: BoardOrientation = board_orientation
        self._game: CurrentGame = game
        self._new_game_dialog: NewGameDialog = new_game_dialog

        self.setStatusTip(self.tr("Starts a new game, prompts if a game is in progress."))
        self.setText(self.tr("New game"))

    def execute(self) -> None:
        """Start new game, prompt unless current game is empty."""
        if self._new_game_dialog.is_accepted(
            self.tr("New Game"),
            self.tr("The current game will be discarded.\nStart a new game anyway?"),
        ):
            self._game.reset()
            self._board_orientation.orient_for_human()


class SaveGameAction(Action):
    """Action for saving game as PGN file."""

    def __init__(
        self,
        game: CurrentGame,
        player_names: PlayerNames,
        file_manager: FileManager,
        message_dialog: MessageDialog,
    ) -> None:
        super().__init__(create_svg_icon("save-as-pgn"), "Ctrl+S")

        self._file_manager: FileManager = file_manager
        self._game: CurrentGame = game
        self._message_dialog: MessageDialog = message_dialog
        self._player_names: PlayerNames = player_names

        self._pgn_writer: PgnWriter = PgnWriter()

        self.setStatusTip(self.tr("Saves the current game as a PGN file."))
        self.setText(self.tr("Save as PGN file..."))

        self._track_availability(self._game.position_changed)

    def execute(self) -> None:
        """Save current game as PGN file."""
        file_path: str | None = self._select_file_path()

        if file_path is None:
            return

        game_notation: GameNotation = replace(
            self._game.notation,
            black_name=self._player_names.name(BLACK) or "?",
            white_name=self._player_names.name(WHITE) or "?",
        )

        try:
            self._pgn_writer.write(file_path, game_notation)
        except OSError:
            self._message_dialog.warn(
                self.tr("Save Error"),
                self.tr(
                    "Cannot save the game as a PGN file.\n\n"
                    "The folder might be read-only or the disk might be full.\n"
                    "Try saving to a different folder."
                ),
            )
            return

        self._message_dialog.inform(
            self.tr("Info"),
            self.tr("The game has been saved as a PGN file."),
        )

    def is_available(self) -> bool:
        """Return True if game is not empty."""
        return not self._game.is_empty()

    def _select_file_path(self) -> str | None:
        """Get path to selected PGN file, None if canceled."""
        file_path: str | None = self._file_manager.select_to_save(
            self.tr("Save Game"),
            self.tr("PGN file (*.pgn)"),
            self._pgn_writer.suggest_file_name(
                self._player_names.name(WHITE) or "NN",
                self._player_names.name(BLACK) or "NN",
            ),
        )

        if file_path is None or file_path.lower().endswith(".pgn"):
            return file_path

        file_path += ".pgn"

        if Path(file_path).exists() and not self._message_dialog.ask(
            self.tr("Save Game"),
            self.tr("A PGN file with this name already exists.\nReplace it anyway?"),
        ):
            return None

        return file_path
