# tet-launch

실행: the launcher for the original client of Hangame Tetris, `Tet4.exe` 1.3.4. It logs in and starts your copy
of the game as it is. The game is **not included**: you need its folder, the one with `Tet4.exe`. To play without
it and without any download, open the address of a server in a browser.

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

A server tells the launcher at each login which others have the same accounts. If the one in the window does not
answer, the launcher takes the next that does, and you have the same name, 내공, TP and things there. If one goes
while you play, friends and whispers come by another; a game that was going on there is lost.

## What it does to the game

Nothing: `Tet4.exe` is started unchanged. In its folder the launcher writes only files that the game looks for by
itself: `controls.runtime.bin`, your keys, and while you play `social.*.bin`, `observer*.bin` and
`tet4server….cfg`.

Two things are only for who wants them, and work on a copy:

- **Make it English** translates a copy of the game in a folder beside it, `…-english`.
- **Shared pieces** gives all in a room the same pieces, browsers and bots too. It runs a temporary copy.

## The program

| | |
|---|---|
| `client.py` | the window, the keys, the login, the start |
| `friends.py`, `mailbox.asm` | friends and whispers, between the server and the game |
| `watch.py` | the fields of others, for who sits a game out |
| `pages.py` | the web pages that the game opens |
| `english.py`, `captions.py`, `english/` | the English copy |
| `shared_bag.py` | shared pieces |

It is the launcher of [tet4-server], and its PROTOCOL.md says what the game wants. Settings are in
`%LOCALAPPDATA%\Tet4` on Windows and in `~/.local/share/tet4` elsewhere.

GitHub builds `Tet4Launcher.exe` for each pull request; a tag such as `v1.0.0` publishes it as a release.
`python3 -m unittest` needs [tet-gate], and nothing of the game.

[tet4-server]: https://github.com/pie27182/tet4-server
[tet-gate]: https://github.com/pie27182/tet-gate
