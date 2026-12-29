from pathlib import Path


def assets_path() -> Path:
    """Get path to app assets directory."""
    return Path(__file__).parent / "assets"


def user_path() -> Path:
    """Get path to user's app directory, ensuring it exists."""
    user_directory: Path = Path.home() / ".StrikeChess"
    user_directory.mkdir(exist_ok=True)
    return user_directory
