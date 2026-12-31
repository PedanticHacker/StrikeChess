from strikechess.ui.actions.analysis import StartAnalysisAction, StopAnalysisAction
from strikechess.ui.actions.engines import LoadEngineAction, PlayMoveNowAction, UnloadEngineAction
from strikechess.ui.actions.games import LoadGameAction, NewGameAction, SaveGameAction
from strikechess.ui.actions.general import AboutAction, FlipBoardAction, QuitAction, SettingsAction


class ActionProvider:
    """Provider for actions of menu bar and tool bar."""

    def __init__(
        self,
        main_window: MainWindow,
        services: ServiceProvider,
        board_orientation: BoardOrientation,
        file_dialog: FileDialog,
        new_game_dialog: NewGameDialog,
        message_dialog: MessageDialog,
    ) -> None:
        self.about: AboutAction = AboutAction(message_dialog)
        self.flip_board: FlipBoardAction = FlipBoardAction(board_orientation)
        self.load_engine: LoadEngineAction = LoadEngineAction(
            services.loaded_engine,
            services.engine_loader,
            services.position_analyzer,
            file_dialog,
            message_dialog,
        )
        self.load_game: LoadGameAction = LoadGameAction(
            services.current_game,
            file_dialog,
            new_game_dialog,
            message_dialog,
        )
        self.new_game: NewGameAction = NewGameAction(
            services.current_game,
            board_orientation,
            new_game_dialog,
        )
        self.play_move_now: PlayMoveNowAction = PlayMoveNowAction(
            services.current_game,
            services.loaded_engine,
            services.move_calculator,
            services.engine_player,
        )
        self.quit: QuitAction = QuitAction(main_window)
        self.save_game: SaveGameAction = SaveGameAction(
            services.current_game,
            services.player_names,
            file_dialog,
            message_dialog,
        )
        self.settings: SettingsAction = SettingsAction(
            main_window,
            services.current_game,
            services.loaded_engine,
            services.move_calculator,
            services.position_analyzer,
            services.settings,
        )
        self.start_analysis: StartAnalysisAction = StartAnalysisAction(
            services.current_game,
            services.loaded_engine,
            services.move_calculator,
            services.position_analyzer,
        )
        self.stop_analysis: StopAnalysisAction = StopAnalysisAction(services.position_analyzer)
        self.unload_engine: UnloadEngineAction = UnloadEngineAction(
            services.loaded_engine,
            message_dialog,
        )
