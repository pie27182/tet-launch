"""Places of tet-gate, as the launcher finds them."""
import random
import sys
import tempfile
import unittest
from contextlib import AsyncExitStack
from pathlib import Path
from unittest import mock

import gibo
from bang import net
from gate import server, store

PASSWORD = "correct horse"


class PlacesTest(unittest.IsolatedAsyncioTestCase):
    async def start(self, number: int) -> None:
        """So many, each at an address of its own."""
        for patch in (mock.patch.object(store, "SCRYPT", dict(n=2, r=1, p=1, dklen=32)),
                      mock.patch.object(net, "GONE", 0), mock.patch.object(net, "AGAIN", .1)):
            patch.start()
            self.addCleanup(patch.stop)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        start = "127." + ".".join(str(random.randint(1, 254)) for _ in range(2))
        self.hosts = [f"{start}.{each}" for each in range(1, number + 1)]
        if sys.platform == "darwin":                # it has only this one
            self.hosts = ["127.0.0.1"][:number]
        seeds = [f"{each}" * 64 for each in range(1, number + 1)]
        listed = "".join(f"{gibo.public(seed)} {host}:15010\n"
                         for seed, host in zip(seeds, self.hosts))
        self.lobbies, self.places = [], []
        for each, (seed, host) in enumerate(zip(seeds, self.hosts)):
            place = Path(folder.name) / str(each)
            place.mkdir()
            (place / "key").write_text(seed)
            (place / "places").write_text(listed)
            stack = AsyncExitStack()
            self.lobbies.append(await stack.enter_async_context(
                server.listening(server.parse([str(place), "--host", host]))))
            self.places.append(stack)
            self.addAsyncCleanup(stack.aclose)
        self.store = self.lobbies[0].store
