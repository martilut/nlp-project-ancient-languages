"""Keep one prediction set per fresh fit."""

from pathlib import Path


def require_fresh(name, root=Path(".")):
    for suffix in (".json", "-cf.json", "-loss.json", "-adapter"):
        if (root / (name + suffix)).exists():
            raise FileExistsError(
                f"Existing artifacts for {name}. Archive and restart in a fresh directory."
            )
