"""The launcher (launch/client.py): the game's folder, the keys, the login."""
import asyncio
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from launch import client

from .support import PASSWORD, PlacesTest


class LauncherTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.game = Path(folder.name).resolve() / "game"
        self.game.mkdir()
        (self.game / "Tet4.exe").write_bytes(b"the game")
        for name, value in (("FOLDER", self.game.parent / "data"),
                            ("ORIGINAL", hashlib.sha256(b"the game").hexdigest())):
            patch = mock.patch.object(client, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def test_the_folder_of_the_game(self):
        self.assertEqual(client.check_game(str(self.game)), self.game)
        with self.assertRaisesRegex(client.LaunchError, "There is no Tet4.exe in"):
            client.check_game(str(self.game.parent))
        (self.game / "Tet4.exe").write_bytes(b"another version")
        with self.assertRaisesRegex(client.LaunchError, "is not the one of Hangame Tetris 1.3.4"):
            client.check_game(str(self.game))
        (self.game / "Tet4.exe").write_bytes(bytes(0x440) + b".english")
        self.assertEqual(client.check_game(str(self.game)), self.game)

    def test_the_start_string(self):
        head, fields = client.start_string("tet4.example.org", "alice", "T" * 32, "tet4").split(";")
        self.assertEqual(head, "metp://tet4.example.org:15000//go/go")
        for field in fields.split("&"):
            length, value = field.partition(":")[2].split("=")
            self.assertEqual(int(length), len(value))
        self.assertIn("&k3e:5=alice&k300e:32=" + "T" * 32 + "&", fields)

    def controls(self, **changes) -> dict:
        return client.check_controls({**client.DEFAULT_CONTROLS, **changes})

    def table(self, controls: dict) -> bytes:
        """The game's action for every scan code."""
        client.write_controls(self.game, controls)
        data = (self.game / "controls.runtime.bin").read_bytes()
        self.assertEqual((len(data), data[:8]), (276, b"HTC2\1\0\0\0"))
        self.assertEqual([int.from_bytes(data[at:at + 4], "little") for at in (8, 12, 272)],
                         [controls[name] for name in client.SPEEDS])
        return data[16:272]

    def test_the_default_keys(self):
        table = self.table(self.controls())
        self.assertEqual(
            {name: table[code] for name, code in client.KEYS.items() if table[code] != 0xFF},
            {"Left": 1, "Right": 2, "Down": 4, "Space": 5, "Up": 7, "X": 7, "Z": 8,
             "LControl": 8, "RControl": 8, "LShift": 6, "RShift": 6, "C": 6,
             "End": 0, "PageUp": 0, "Home": 0, "PageDown": 0, "Insert": 0})     # not ours

    def test_other_keys(self):
        keys = client.DEFAULT_CONTROLS["keys"]
        table = self.table(self.controls(das_ms="107", arr_ms=0, keys={
            **keys, "use_item": ["F"], "left": ["Left", "Q"]}))
        self.assertEqual([table[client.KEYS[key]] for key in ("F", "Grave", "V", "Q", "1")],
                         [15, 0, 0, 1, 0xFF])       # Q was the game's own for item target 1
        for changes, message in (
                (dict(das_ms="1001"), "DAS must be"), (dict(soft_drop_arr_ms="x"), "SDF must be"),
                (dict(keys={**keys, "hold": []}), "Set a key for: Hold"),
                (dict(keys={**keys, "use_item": ["Space"]}), "two actions"),
                (dict(keys={**keys, "use_item": ["F13"]}), "cannot be used")):
            with self.subTest(changes), self.assertRaisesRegex(client.LaunchError, message):
                self.controls(**changes)
        self.assertEqual([client.key_name(sym, 0) for sym in (
            "a", "Shift_R", "Prior", "KP_7", "KP_Home", "grave", "F13", "Escape")],
            ["A", "RShift", "PageUp", "NumPad7", "NumPad7", "Grave", None, None])

    def test_where_the_keys_come_from(self):
        self.assertEqual(client.load_controls(self.game), client.DEFAULT_CONTROLS)
        (self.game / "controls.json").write_text('{"das_ms": 107}')             # h-tetra's
        self.assertEqual(client.load_controls(self.game)["das_ms"], 107)
        client.save("controls.json", self.controls(das_ms=50, enabled=False))   # the launcher's
        controls = client.load_controls(self.game)
        self.assertEqual(controls["das_ms"], 50)
        self.table(self.controls())
        client.write_controls(self.game, controls)                              # switched off
        self.assertFalse((self.game / "controls.runtime.bin").exists())

    def test_settings_and_passwords_are_remembered(self):
        self.assertEqual(client.load_settings(),
                         {"server": client.DEFAULT_SERVERS[0], "game": "", "name": "",
                          "shared": "1"})
        client.save("launcher.json", {"server": "10.0.0.2", "name": "alice", "shared_pieces": "0"})
        self.assertEqual(client.load_settings(),
                         {"server": "10.0.0.2", "game": "", "name": "alice", "shared": "1"})
        client.save("launcher.json", {"shared": "0"})
        self.assertEqual(client.load_settings()["shared"], "0")
        with mock.patch.object(client, "keyring") as keyring:
            self.assertTrue(client.save_password("Tet4.example", "alice", "secret"))
            keyring.set_password.assert_called_with("Tet4Launcher", "tet4.example:alice", "secret")
            keyring.get_password.return_value = "secret"
            self.assertEqual(client.saved_password("Tet4.example", "alice"), "secret")
            keyring.get_password.side_effect = keyring.set_password.side_effect = RuntimeError
            self.assertEqual(client.saved_password("Tet4.example", "alice"), "")
            self.assertFalse(client.save_password("Tet4.example", "alice", "secret"))


class LoginTest(PlacesTest):
    async def asyncSetUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patch = mock.patch.object(client, "FOLDER", Path(folder.name))
        patch.start()
        self.addCleanup(patch.stop)

    async def request(self, op: str, **more) -> tuple[list[str], str]:
        return await asyncio.to_thread(client.find_server, self.hosts[0], False, op=op,
                                       name="alice", password=PASSWORD, **more)

    async def test_register_and_log_in(self):
        await self.start(1)
        session = self.store.ticket_session
        with self.assertRaises(client.WrongPassword):
            await self.request("login")
        await self.request("register", gender="F")
        servers, shared = await self.request("login", launcher="tet4-bag-v1")
        self.assertEqual(servers, self.hosts)
        self.assertRegex(shared, r"^[0-9a-f]{32}$")
        key = self.store.book.names["@alice"]
        self.assertEqual(session("alice", shared)[::3], (key, True))
        _, ticket = await self.request("login")
        self.assertEqual(session("alice", ticket)[::3], (key, False))
        with self.assertRaisesRegex(client.LaunchError, "The server says: name taken."):
            await self.request("register")
        await self.places[0].aclose()
        with self.assertRaisesRegex(client.NoServer, f"Could not reach the server {self.hosts[0]}"):
            await self.request("login")

    @unittest.skipIf(sys.platform == "darwin", "it has one address")
    async def test_another_server(self):
        """The one that the player has entered is gone, but it has told of the others."""
        await self.start(3)
        first, second, third = self.hosts
        servers, _ = await self.request("register", gender="F")
        self.assertEqual(servers, [first, second, third])
        await self.places[0].aclose()
        servers, ticket = await self.request("login")
        self.assertEqual(servers, [second, first, third])
        await asyncio.sleep(0.2)
        for lobby in self.lobbies[1:]:
            self.assertEqual(lobby.store.ticket_session("alice", ticket)[1], "F")
        await self.places[1].aclose()
        servers, _ = await self.request("login")
        self.assertEqual(servers, [third, first, second])

    def test_what_servers_have_told(self):
        for text in ("", "[]", '{"a": 5}', '{"b": ["c"]}'):
            (client.FOLDER / "servers.json").write_text(text)
            self.assertEqual(client.known_servers("a"), ["a"])
        client.save("servers.json", {"a": ["b", "a", "c"]})
        self.assertEqual(client.known_servers("a"), ["a", "b", "c"])
        first, second = client.DEFAULT_SERVERS          # these are known before the first login
        self.assertEqual(client.known_servers(first), [first, second])
        self.assertEqual(client.known_servers(second), [second, first])
        client.save("servers.json", {first: [first, "c"]})
        self.assertEqual(client.known_servers(first), [first, "c"])


if __name__ == "__main__":
    unittest.main()
