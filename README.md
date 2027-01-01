# tet-launch

실행: the launcher for the original client of Hangame Tetris, `Tet4.exe` 1.3.4. It logs in and starts your copy
of the game. The game is **not included**: you need its folder, the one with `Tet4.exe`. To play without
it and without any download, open the address of a server in a browser.

**Here:** what runs on the player's computer beside `Tet4.exe`. **Not here:** changes of the game itself, which stays the
measure for all else; servers ([tet-gate]); the browser client ([tet-web]).

## Play on Windows

1. Download **Tet4Launcher.exe** from the [latest release](https://github.com/pie27182/tet-launch/releases/latest)
   and run it. Windows may warn of an unknown publisher: click **More info**, then **Run anyway**.
2. Click **Browse...** and choose the folder of your game.
3. Enter an account name and a password and click **Play**. If the account does not exist yet, the launcher
   offers to create it.

**Keys and speed...** sets your keys, up to three for an action, and how fast a held key moves the piece. The
launcher stays in the background until you leave the game, and brings your friends and whispers into it.

## Play on Linux

    sudo apt install wine python3 python3-tk python3-keyring python3-pil
    git clone https://github.com/pie27182/tet-launch
    cd tet-launch && python3 -m launch

`--console` asks in the terminal instead. Without `python3-keyring` the password is not remembered, and without
`python3-pil` there is no English copy.

## Many servers, one game

The launcher comes with `tet4server.duckdns.org` and `tet2xd.duckdns.org`; another server is typed into the window.
A server tells the launcher at each login which others have the same accounts. If the one in the window does not
answer, the launcher takes the next that does, and you have the same name, 내공, TP and things there. If one goes
while you play, friends and whispers come by another; a game that was going on there is lost.

## What it does to the game

Your `Tet4.exe` is never changed. In its folder the launcher writes only files that the game looks for by itself:
`controls.runtime.bin`, your keys, and while you play `social.*.bin`, `observer*.bin` and `tet4server….cfg`; and for
shared pieces the program that runs.

**Shared pieces**, on unless you switch it off, gives all in a room the same pieces, browsers and bots too: in Item and
No Item without a map, if all in the room can. It runs a temporary copy of `Tet4.exe`, `Tet4-shared-….exe`. Switched off,
or with `--no-shared-pieces`, `Tet4.exe` itself is started.

Two things are only for who wants them, and work on a copy of the whole game:

- **Season...** lays the pictures and sounds of a [season][seasons] over a copy in a folder beside it, such as
  `…-winter`. `Tet4.exe` in it is the same. To be back, choose the folder of the game again.
- **Make it English** translates a copy, `…-english`. With a season, too, make it English first.

## The program

| | |
|---|---|
| `client.py` | the window, the keys, the login, the start |
| `friends.py`, `mailbox.asm` | friends and whispers, between the server and the game |
| `watch.py` | the fields of others, for who sits a game out |
| `pages.py` | the web pages that the game opens |
| `season.py` | the copy with a season |
| `english.py`, `captions.py`, `english/` | the English copy: its words are in `english/` |
| `shared_bag.py` | shared pieces |

What the game wants is in [PROTOCOL.md][protocol] of tet-hgwire. Settings are in `%LOCALAPPDATA%\Tet4` on Windows and in
`~/.local/share/tet4` elsewhere.

GitHub builds `Tet4Launcher.exe` for each pull request; a tag such as `v1.0.0` publishes it as a release.
`python3 -m unittest` needs [tet-gate], and nothing of the game.

A part of [tet-pcbang](https://github.com/pie27182/tet-pcbang), which has the map and [the rules for changes][rules].

[tet-gate]: https://github.com/pie27182/tet-gate
[tet-web]: https://github.com/pie27182/tet-web
[seasons]: https://github.com/pie27182/tet-art/tree/main/seasons
[protocol]: https://github.com/pie27182/tet-hgwire/blob/main/PROTOCOL.md
[rules]: https://github.com/pie27182/tet-pcbang/blob/main/CONTRIBUTING.md
