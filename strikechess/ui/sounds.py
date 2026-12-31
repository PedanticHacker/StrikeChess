from enum import StrEnum

from PySide6.QtCore import QObject, QUrl, Slot
from PySide6.QtMultimedia import QSoundEffect

from strikechess.paths import assets_path


class SoundEffectName(StrEnum):
    """Sound effect names for game events."""

    Capture = "capture"
    Castling = "castling"
    Check = "check"
    GameOver = "game-over"
    Move = "move"
    Promotion = "promotion"


SoundEffectNamesBySanSymbol: Final[dict[str, SoundEffectName]] = {
    "+": SoundEffectName.Check,
    "=": SoundEffectName.Promotion,
    "O-O": SoundEffectName.Castling,
    "x": SoundEffectName.Capture,
}


class SoundEffectPlayer(QObject):
    """Player of sound effects for game events."""

    def __init__(self, game: CurrentGame, game_timer: GameTimer) -> None:
        super().__init__()

        self._game: CurrentGame = game

        self._sound_effects: dict[SoundEffectName, QSoundEffect] = self._preload_sound_effects()

        self._game.move_pushed.connect(self.play)

        for countdown in game_timer.countdowns.values():
            countdown.expired.connect(self.play_game_over)

    @Slot(str)
    def play(self, san_move: str) -> None:
        """Play sound effect for `san_move`."""
        self._sound_effects[self._sound_effect_name(san_move)].play()

    @Slot()
    def play_game_over(self) -> None:
        """Play game-over sound effect."""
        self._sound_effects[SoundEffectName.GameOver].play()

    def _preload_sound_effects(self) -> dict[SoundEffectName, QSoundEffect]:
        """Preload sound effects from WAV files."""
        sound_effects: dict[SoundEffectName, QSoundEffect] = {}

        for name in SoundEffectName:
            file_path: Path = assets_path() / "audio" / f"{name}.wav"
            file_url: QUrl = QUrl.fromLocalFile(file_path)
            sound_effect: QSoundEffect = QSoundEffect()
            sound_effect.setSource(file_url)
            sound_effects[name] = sound_effect

        return sound_effects

    def _sound_effect_name(self, san_move: str) -> SoundEffectName:
        """Get sound effect name based on `san_move`."""
        if self._game.is_over_by_rules():
            return SoundEffectName.GameOver

        for san_symbol, sound_effect_name in SoundEffectNamesBySanSymbol.items():
            if san_symbol in san_move:
                return sound_effect_name

        return SoundEffectName.Move
