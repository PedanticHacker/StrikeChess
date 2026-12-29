import sys
from functools import partial

from PySide6.QtCore import QLibraryInfo, QLockFile, QTimer, QTranslator
from PySide6.QtWidgets import QApplication, QMessageBox

from strikechess import __version__
from strikechess.paths import assets_path, user_path
from strikechess.services import ServiceProvider, SettingsService, SettingsStorage
from strikechess.ui import MainWindow, SplashScreen
from strikechess.ui.icons import create_svg_icon
from strikechess.ui.themes import Themes

SplashScreenDurationInMilliseconds: Final[int] = 3000


def _create_app() -> QApplication:
    """Create QApplication with its name, version, icon, and style."""
    app: QApplication = QApplication()
    app.setApplicationDisplayName("StrikeChess")
    app.setApplicationName("StrikeChess")
    app.setApplicationVersion(__version__)
    app.setDesktopFileName("StrikeChess")
    app.setStyle("fusion")
    app.setWindowIcon(create_svg_icon("logo"))
    return app


def _install_translators(app: QApplication, language_code: str) -> None:
    """Install translators in `app` for `language_code`."""
    if language_code == "en":
        return

    app_translations_directory: Path = assets_path() / "translations"
    qt_translations_directory: str = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)

    app_translator: QTranslator = QTranslator(app)
    qt_translator: QTranslator = QTranslator(app)

    if app_translator.load(f"strikechess_{language_code}", str(app_translations_directory)):
        QApplication.installTranslator(app_translator)

    if qt_translator.load(f"qtbase_{language_code}", qt_translations_directory):
        QApplication.installTranslator(qt_translator)


def _show_duplicate_launch_warning(settings: SettingsService) -> None:
    """Show warning that StrikeChess has already been launched."""
    message_box: QMessageBox = QMessageBox(
        QMessageBox.Icon.Warning,
        QApplication.translate("StrikeChess", "App Error"),
        QApplication.translate("StrikeChess", "StrikeChess has already been launched!"),
    )

    message_box.setStyleSheet(Themes[settings.ui.theme].style_sheet())
    message_box.exec()


def _switch(splash_screen: SplashScreen, main_window: MainWindow) -> None:
    """Switch from `splash_screen` to `main_window`."""
    main_window.showMaximized()
    splash_screen.finish(main_window)


def main() -> None:
    """Launch app with splash screen, or warn if already launched."""
    app: QApplication = _create_app()

    settings: SettingsService = SettingsService(SettingsStorage())
    _install_translators(app, settings.ui.language)

    lock_file: QLockFile = QLockFile(str(user_path() / "StrikeChess.lock"))

    if not lock_file.tryLock(1):
        _show_duplicate_launch_warning(settings)
        sys.exit()

    splash_screen: SplashScreen = SplashScreen().show_raised()
    services: ServiceProvider = ServiceProvider(settings)
    main_window: MainWindow = MainWindow(services)

    app.aboutToQuit.connect(services.engine.unload)

    QTimer.singleShot(
        SplashScreenDurationInMilliseconds,
        partial(_switch, splash_screen, main_window),
    )
    QTimer.singleShot(SplashScreenDurationInMilliseconds, services.engine_player.request_move)

    app.exec()


if __name__ == "__main__":
    main()
