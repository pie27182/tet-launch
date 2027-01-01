"""A season over a copy of the game (launch/season.py), with small files of our own."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from launch import client, season

GAME = {"Tet4.exe": "the game", "Tet4/Images/BACK.png": "blue", "Tet4/Sounds/bgm.hso": "a song"}


class SeasonTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve()
        self.game = self.make("game", GAME)
        patch = mock.patch.object(client, "ORIGINAL", hashlib.sha256(b"the game").hexdigest())
        patch.start()
        self.addCleanup(patch.stop)

    def make(self, name: str, files: dict[str, str]) -> Path:
        for file, text in files.items():
            path = self.folder / name / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        return self.folder / name

    def files(self, folder: Path) -> dict[str, str]:
        return {path.relative_to(folder).as_posix(): path.read_text()
                for path in folder.rglob("*") if path.is_file()}

    def test_it_takes_the_place_of_the_games_files(self):
        winter = self.make("winter", {"tet4/images/back.PNG": "white", "README.md": "Snow."})
        copy = season.make_copy(self.game, winter)
        self.assertEqual(copy, self.folder / "game-winter")
        self.assertEqual(self.files(copy), {**GAME, "Tet4/Images/BACK.png": "white"})
        self.assertEqual(self.files(self.game), GAME)

    def test_again_without_one_of_them(self):
        winter = self.make("winter", {"Tet4/Images/BACK.png": "white", "Tet4/Sounds/bgm.hso": "bells"})
        season.make_copy(self.game, winter)
        (winter / "Tet4/Sounds/bgm.hso").unlink()
        self.assertEqual(self.files(season.make_copy(self.game, winter)),
                         {**GAME, "Tet4/Images/BACK.png": "white"})

    def test_what_is_not_a_season(self):
        for number, files in enumerate((
                {"Tet4/Images/other.png": "no such picture"}, {"Tet4.exe": "another program"},
                {"README.md": "nothing else"})):
            with self.assertRaisesRegex(client.LaunchError, "is not a season"):
                season.make_copy(self.game, self.make(f"wrong{number}", files))
        self.assertFalse(list(self.folder.glob("game-*")))


if __name__ == "__main__":
    unittest.main()
