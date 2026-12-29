from functools import partial

from PySide6.QtCore import QLibraryInfo, QTimer, QTranslator, Signal
from PySide6.QtWidgets import QApplication

from strikechess import __version__
from strikechess.paths import assets_path
from strikechess.ui.icons import create_svg_icon

SplashScreenDurationInMilliseconds: Final[int] = 3000


class App(QApplication):
    """StrikeChess app with signal for its finished launch."""

    launched: ClassVar[Signal] = Signal()

    def __init__(self) -> None:
        super().__init__()

        self.setApplicationDisplayName("StrikeChess")
        self.setApplicationName("StrikeChess")
        self.setApplicationVersion(__version__)
        self.setDesktopFileName("StrikeChess")
        self.setStyle("fusion")
        self.setWindowIcon(create_svg_icon("logo"))

    def install_translators(self, language_code: str) -> None:
        """Install translators for `language_code`."""
        if language_code == "en":
            return

        app_translations_directory: Path = assets_path() / "translations"
        qt_translations_directory: str = QLibraryInfo.path(
            QLibraryInfo.LibraryPath.TranslationsPath
        )

        app_translator: QTranslator = QTranslator(self)
        qt_translator: QTranslator = QTranslator(self)

        if app_translator.load(f"strikechess_{language_code}", str(app_translations_directory)):
            self.installTranslator(app_translator)

        if qt_translator.load(f"qtbase_{language_code}", qt_translations_directory):
            self.installTranslator(qt_translator)

    def launch(self, splash_screen: SplashScreen, main_window: MainWindow) -> None:
        """Launch app with `splash_screen`, then show `main_window`."""
        launch_timer: QTimer = QTimer(self)
        launch_timer.setInterval(SplashScreenDurationInMilliseconds)
        launch_timer.setSingleShot(True)
        launch_timer.timeout.connect(main_window.showMaximized)
        launch_timer.timeout.connect(partial(splash_screen.finish, main_window))
        launch_timer.timeout.connect(self.launched)
        launch_timer.start()
