from PySide6.QtWidgets import QApplication, QMessageBox


def ask_question(parent: QWidget | None, title: str, question: str) -> bool:
    """Return True if `question` is answered yes."""
    answer: QMessageBox.StandardButton = QMessageBox.question(parent, title, question)
    return answer == QMessageBox.StandardButton.Yes


def show_info(parent: QWidget | None, message: str) -> None:
    """Show information dialog with `message`."""
    QMessageBox.information(parent, QApplication.translate("StrikeChess", "Info"), message)


def show_warning(parent: QWidget | None, title: str, warning: str) -> None:
    """Show warning dialog with `title` and `warning`."""
    QMessageBox.warning(parent, title, warning)
