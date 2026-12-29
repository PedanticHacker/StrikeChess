import json

from strikechess.paths import assets_path


class OpeningBook:
    """Opening names by position from openings.json file."""

    def __init__(self) -> None:
        with open(assets_path() / "openings.json", encoding="utf-8") as openings_file:
            self._opening_names: dict[str, str] = json.load(openings_file)

    def find_name(self, position: Position) -> str:
        """Find name of opening at `position` or last one before it."""
        position = position.copy()

        while True:
            position.ep_square = None
            opening_name: str | None = self._opening_names.get(position.epd())

            if opening_name is not None or not position.move_stack:
                return opening_name or ""

            position.pop()
