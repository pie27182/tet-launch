#!/usr/bin/env python3
"""Lays a season over a copy of your game, in a new folder beside it.

A season is a folder of pictures, sounds and the like. Each takes the place of the game's file of
the same name; Tet4.exe stays as it is. seasons/ of tet-art says what can be in one, and has one.
"""
import argparse
import shutil
import sys
from pathlib import Path

from .client import LaunchError, check_game

KINDS = ".png", ".gif", ".bmp", ".jpg", ".hsv", ".hso", ".xml", ".tmd", ".ini"      # no programs


def files_in(folder: Path) -> dict[str, Path]:
    """By their names in the game, in small letters. Notes (.md) are not for it."""
    return {path.relative_to(folder).as_posix().lower(): path for path in folder.rglob("*")
            if path.is_file() and path.suffix != ".md"}


def make_copy(game: Path, season: Path) -> Path:
    game, season = check_game(str(game)), season.expanduser().resolve()
    old, new = files_in(game), files_in(season)
    wrong = [name for name in new if name not in old or not name.endswith(KINDS)]
    if wrong or not new:
        raise LaunchError(f"{season} is not a season: it " + (
            f"has {wrong[0]}, which the game does not have, or must not get from one."
            if wrong else "has no files."))
    copy = game.with_name(f"{game.name}-{season.name}")
    shutil.copytree(game, copy, dirs_exist_ok=True, copy_function=shutil.copyfile)
    for name, file in new.items():
        shutil.copyfile(file, copy / old[name].relative_to(game))
    return copy


def main() -> int:
    parser = argparse.ArgumentParser(description="Lays a season over a copy of the game.")
    parser.add_argument("game", metavar="GAME_FOLDER", type=Path,
                        help="the folder of the original Hangame Tetris 1.3.4")
    parser.add_argument("season", metavar="SEASON_FOLDER", type=Path)
    options = parser.parse_args()
    try:
        print(f"The copy with the season is in {make_copy(options.game, options.season)}.")
        return 0
    except (LaunchError, OSError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
