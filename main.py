import sys

from PySide6.QtCore import QLockFile
from PySide6.QtWidgets import QApplication, QMessageBox

from strikechess.app import AppManager
from strikechess.paths import user_path
from strikechess.services import ServiceProvider, SettingsManager, SettingsStorage
from strikechess.ui import MainWindow, SplashScreen
from strikechess.ui.themes import Themes


def _show_duplicate_launch_warning(settings: SettingsManager) -> None:
    """Show warning that StrikeChess has already been launched."""
    message_box: QMessageBox = QMessageBox(
        QMessageBox.Icon.Warning,
        QApplication.translate("StrikeChess", "App Error"),
        QApplication.translate("StrikeChess", "StrikeChess has already been launched!"),
    )

    message_box.setStyleSheet(Themes[settings.ui.theme].style_sheet())
    message_box.exec()


def main() -> None:
    """Launch app with splash screen, or warn if already launched."""
    app: AppManager = AppManager()

    settings: SettingsManager = SettingsManager(SettingsStorage())
    app.install_translators(settings.ui.language)

    lock_file: QLockFile = QLockFile(str(user_path() / "StrikeChess.lock"))

    if not lock_file.tryLock(1):
        _show_duplicate_launch_warning(settings)
        sys.exit()

    splash_screen: SplashScreen = SplashScreen().show_raised()
    services: ServiceProvider = ServiceProvider(app, settings)
    main_window: MainWindow = MainWindow(services)

    app.launch(splash_screen, main_window)
    app.exec()


if __name__ == "__main__":
    main()
