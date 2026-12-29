from strikechess.ui.actions.analysis import StartAnalysisAction, StopAnalysisAction
from strikechess.ui.actions.engines import LoadEngineAction, PlayMoveNowAction, UnloadEngineAction
from strikechess.ui.actions.games import LoadGameAction, NewGameAction, SaveGameAction
from strikechess.ui.actions.general import AboutAction, FlipAction, QuitAction, SettingsAction


class ActionCollection:
    """Actions that menu bar and tool bar show."""

    def __init__(
        self,
        main_window: MainWindow,
        services: ServiceProvider,
        board_orientation: BoardOrientation,
        file_manager: FileManager,
        game_loss_prompt: GameLossPrompt,
        message_dialog: MessageDialog,
    ) -> None:
        self.about: AboutAction = AboutAction(message_dialog)
        self.flip: FlipAction = FlipAction(board_orientation)
        self.load_engine: LoadEngineAction = LoadEngineAction(
            services.engine,
            services.engine_loader,
            services.position_analyzer,
            file_manager,
            message_dialog,
        )
        self.load_game: LoadGameAction = LoadGameAction(
            services.game,
            file_manager,
            game_loss_prompt,
            message_dialog,
        )
        self.new_game: NewGameAction = NewGameAction(
            services.game,
            board_orientation,
            game_loss_prompt,
        )
        self.play_move_now: PlayMoveNowAction = PlayMoveNowAction(
            services.game,
            services.engine,
            services.move_calculator,
            services.engine_player,
        )
        self.quit: QuitAction = QuitAction(main_window)
        self.save_game: SaveGameAction = SaveGameAction(
            services.game,
            services.player_names,
            file_manager,
            message_dialog,
        )
        self.settings: SettingsAction = SettingsAction(
            main_window,
            services.game,
            services.engine,
            services.move_calculator,
            services.position_analyzer,
            services.settings,
        )
        self.start_analysis: StartAnalysisAction = StartAnalysisAction(
            services.game,
            services.engine,
            services.move_calculator,
            services.position_analyzer,
        )
        self.stop_analysis: StopAnalysisAction = StopAnalysisAction(services.position_analyzer)
        self.unload_engine: UnloadEngineAction = UnloadEngineAction(
            services.engine,
            message_dialog,
        )
