import sys
from functools import partial

from PySide6.QtCore import QLockFile, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from strikechess import __version__
from strikechess.services import SettingsService
from strikechess.ui import MainWindow, SplashScreen
from strikechess.utils import create_svg_icon, install_translators, theme_style_sheet, user_path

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


def _show_duplicate_launch_warning(settings: SettingsService) -> None:
    """Show warning that StrikeChess has already been launched."""
    message_box: QMessageBox = QMessageBox(
        QMessageBox.Icon.Warning,
        QApplication.translate("StrikeChess", "App Error"),
        QApplication.translate("StrikeChess", "StrikeChess has already been launched!"),
    )

    message_box.setStyleSheet(theme_style_sheet(settings.value("ui", "theme")))
    message_box.exec()


def _switch(splash_screen: SplashScreen, main_window: MainWindow) -> None:
    """Switch from `splash_screen` to `main_window`."""
    main_window.showMaximized()
    splash_screen.finish(main_window)


def main() -> None:
    """Launch app with splash screen, or warn if already launched."""
    app: QApplication = _create_app()

    settings: SettingsService = SettingsService()
    install_translators(settings.value("ui", "language"))

    lock_file: QLockFile = QLockFile(str(user_path() / "StrikeChess.lock"))

    if not lock_file.tryLock(1):
        _show_duplicate_launch_warning(settings)
        sys.exit()

    splash_screen: SplashScreen = SplashScreen().show_raised()
    main_window: MainWindow = MainWindow(settings)

    QTimer.singleShot(
        SplashScreenDurationInMilliseconds,
        partial(_switch, splash_screen, main_window),
    )

    app.exec()


if __name__ == "__main__":
    main()
