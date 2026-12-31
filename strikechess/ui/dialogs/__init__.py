__all__: list[str] = [
    "EngineFailureWarning",
    "FileDialog",
    "MessageDialog",
    "NewGameDialog",
    "PromotionDialog",
    "SettingsDialog",
]

from strikechess.ui.dialogs.file import FileDialog
from strikechess.ui.dialogs.message import EngineFailureWarning, MessageDialog, NewGameDialog
from strikechess.ui.dialogs.promotion import PromotionDialog
from strikechess.ui.dialogs.settings import SettingsDialog
