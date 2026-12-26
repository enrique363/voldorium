# Voldorium

[![Latest release](https://img.shields.io/github/v/release/enrique363/voldorium?label=latest%20release)](https://github.com/enrique363/voldorium/releases/latest)

<p align="center">
  <img src="docs/images/fight-16x9.jpg" width="49%" alt="A fight in 16:9">
  <img src="docs/images/select-hires.jpg" width="49%" alt="Character select with hi-res portraits and text">
</p>
<p align="center">
  <img src="docs/images/inferno-boss-outfit.jpg" width="49%" alt="Inferno's final boss form as a playable outfit">
  <img src="docs/images/voldo-original-2p.jpg" width="49%" alt="Voldo's original 2P outfit">
</p>

A native Windows and Linux port of the Dreamcast fighting game **SoulCalibur** (USA, T-1401N, V1.000),
made by static recompilation: the game's SH-4 machine code is translated into C and compiled
together with a small native runtime that stands in for the Dreamcast hardware. It adds:

**Picture**
- **Widescreen**: 16:9, or your screen's own shape down to 4:3 (16:10 monitors, the Steam Deck).
  The 3D scene is widened, while the HUD, menus and text keep their true proportions.
- **Fight HUD placement**: kept in the 4:3 middle (the default) or spread to the screen's edges.
- **4:3 menu and loading pictures** in widescreen: stretched, with blurred sides, with black
  sides, or replaced by optional 16:9 artwork.
- **Any resolution**: full screen at the desktop's native resolution, or any fixed size.
- **AMD FSR 1 upscaling**: ULTRA QUALITY, QUALITY, BALANCED and PERFORMANCE presets draw below
  native and upscale with sharp edges, for slower PCs and handhelds.
- **Multisample anti-aliasing and VSync** (no tearing).
- **Hi-res text**: menu and HUD text drawn from enlarged copies of the game's font, with smooth
  curved outlines and crisp colour (Anime4K), antialiased under MSAA. The lighter ORIGINAL smooth
  text and SHARP pixels are in the GRAPHICS menu.
- **High-res pictures**: the character select portraits and the menu and loading screen
  pictures enlarged in detail on your GPU by Anime4K, a small neural network (GRAPHICS menu,
  HI-RES PICTURES).

  Hi-res text and high-res pictures are meant for PCs with a **dedicated graphics card**. Each
  picture or font is enlarged once, when it appears; on integrated graphics (most laptops) and
  the **Steam Deck** that means a pause at menus and loading screens, so we recommend playing
  there with HI-RES PICTURES OFF and TEXT ORIGINAL. The first start picks this for you, along
  with ANTI-ALIASING: both off and 2X on integrated graphics, older graphics cards (a GTX 1650
  or 1630, a GTX 1050 or 1030 and before, AMD's RX 560 and before) and cards too slow for a quick test; both off
  and 4X on the Steam Deck; both on and 4X elsewhere. It writes the result into
  `voldorium.ini`, and the GRAPHICS menu changes it; a setting you chose is never changed.
  If the game keeps falling behind in fights anyway, it suggests lighter settings once at the
  bottom of the screen (`[video] slow_hint = 0` turns that off).
- New high resolution art for the hit level labels in Practice (`port/m1/textures`, drawn by
  `tools/hitlabels.py`).
- **F12 takes a screenshot** (PNG at the full drawing size).
- **F10 shows an FPS counter** in the top left corner (`[video] fps` remembers it).

**Online**
- **Online Versus** in the game's own main menu: a worldwide lobby with matchmaking, ping and
  accept/decline.
- **GGPO rollback netcode**, with NAT hole punching and a relay server as fallback.
- **Windows and Linux players meet in the same lobby**, the full roster unlocked in every match.
- **Update notice**: the main menu tells you when a newer version is out.

**Characters**
- **Inferno's final boss form** as a playable outfit: the flaming Inferno from the end of Arcade
  mode (hold **Y** and press **A** on Inferno at character select).
- **Voldo's original 2P outfit**: the Japanese and European one with the bull's head, still on the
  US disc but unused there (hold **Y** and press **X** on Voldo). Works online too.
- **Unlock everything** offline with one line in `voldorium.ini` (`[game] unlock_all = 1`): every
  character, costume, stage, extra mode, Art Gallery picture and Mission Battle chapter.

**Play**
- **Fast loading** (or the original loading times, if you prefer).
- **Smooth on the Steam Deck**: fights hold 60 FPS, and Inferno's explosion no longer slows down.
- A built-in virtual memory card: progress and unlocks are saved.
- **Keyboard and controllers** (Xbox layout, the Steam Deck's controls): a second controller is
  player 2 for VS BATTLE; keyboard keys can be remapped in `voldorium.ini`.
- **Customizable bumpers and triggers**: set what LB, RB, LT and RT press in `[pad]` in
  `voldorium.ini`, any Dreamcast button or several at once (`lt = a+b`).
- **Controller vibration** (the Dreamcast Jump Pack): the controller rumbles in fights, offline and
  online; strength or off in `[pad] rumble`.
- **CPU opponents in their main outfit** if you like (`[game] cpu_outfit = main`).
- **Less flashing** for photosensitive players (`[video] flashing = 0`).
- **GRAPHICS menu in the game** (two pages) for every picture setting; everything else in a
  documented `voldorium.ini`.
- **Native Windows and Linux versions**: no emulator. The game module is built once on your own
  PC from your own disc.
- Safe quitting: **EXIT GAME** in the main menu, or **Esc** pressed twice.

What changed in each version: [CHANGELOG.md](CHANGELOG.md).

## You need your own copy of the game

> **This repository contains no game code, no game data and no executable.**
> Voldorium only works with a disc dump (`.gdi`) that **you made yourself from a SoulCalibur
> disc you own**. Nothing here can play anything without it, and none of it may be used with
> copies you do not legally own. Do not ask for, link to or share game files or a built game
> module here: `sc_game.dll` contains code translated from the game, so it is as much the
> game's copyright as the disc and must not be distributed either. `Voldorium.exe` holds none of
> it (the build checks): it loads `sc_game.dll`, which is built on each player's own PC from
> their own disc.

Only the USA release (T-1401N, V1.000) is supported: the translation tables are made for it, and
`tools/extract_boot.py` checks the SHA-1 of the files it extracts.

This is an independent, non-commercial preservation and interoperability project. It is not
affiliated with, endorsed or sponsored by Bandai Namco Entertainment or Sega. SoulCalibur is a
trademark of Bandai Namco Entertainment Inc.; Dreamcast is a trademark of Sega Corporation.

## What is in the repository

| Path | What |
| --- | --- |
| `port/sh4c/` | The translator: SH-4 to C (`sh4c.py`), the batch driver (`sweep.py`), the runtime header |
| `port/functions.json` | Where the game's functions start and end (addresses only, no code) |
| `port/m1/` | The native runtime: HLE BIOS, memory map, maple (pads, memory card), Tile Accelerator to OpenGL renderer, AICA sound, GGPO netplay, online lobby, settings |
| `port/lobby/` | The matchmaking and relay server (Python, standard library only) |
| `port/tests/` | Lobby, netplay, artwork and translator tests |
| `port/m0/` | Translator validation against the Flycast emulator (oracle capture scripts) |
| `port/art/` | Icon source |
| `tools/` | Analysis helpers; `extract_boot.py` extracts the boot files from your dump |
| `names/`, `ghidra-scripts/` | Function and variable names, Ghidra scripts used for the analysis |
| `ggpo/savestate_ranges.tsv` | Which memory ranges make up a rollback save state |
| `flycast-trace/` | Patches to a Flycast checkout used to record traces for validation |
| `third_party/ggpo/` | GGPO (MIT), with small changes for this port |
| `docs/` | Design notes and findings |

Not in the repository, by design (see `.gitignore`): `disc/` (your dump), `extracted/`, anything
generated from them (`port/build/`), Ghidra projects, traces, and `port/art16x9/refs.txt`.

## System requirements

SoulCalibur is an old game, but Voldorium is not an emulator for old machines. It recompiles the
whole game to run natively, draws it at modern resolutions in widescreen with anti-aliasing and
FSR upscaling, runs rollback netcode online, and builds the game module from your disc on your
own PC. It is made and tested for current desktop PCs.

**Required** (it will not start without these):
- A 64-bit (x86-64) CPU, with Windows 10 or 11 (64-bit), or Linux with glibc 2.28 or newer
- A graphics card and driver with **OpenGL 3.3**
- About 1 GB of free disk space for the first start

**Supported and tested:**
- Desktop PCs with a current CPU and a **dedicated graphics card** from NVIDIA or AMD, with up to
  date drivers. Development and testing are done on a Ryzen 7 7700 with a GeForce RTX 4060.
- The **Steam Deck on SteamOS**, with the Linux version (see [Steam Deck](#steam-deck)).

**Not supported:**
- **Older PCs and laptops**, and **integrated graphics** (graphics built into the CPU, as in
  most laptops and office PCs), apart from the Steam Deck on SteamOS
- Windows installed on the Steam Deck
- 32-bit systems, Windows 7 and 8, and macOS

Some of these machines may run the game, but they are not tested and we can't fix problems that
only happen on them. If the game runs in slow motion, with stretched or crackling sound, the PC
can't keep up with 60 frames per second. A lower resolution or an FSR preset in GRAPHICS can help
when the graphics card is what holds it back, but not a slow CPU.

## Installing

You need Windows 10 or 11, your own disc dump of SoulCalibur (USA, T-1401N, V1.000) as a
`.gdi` file with its track files, about 1 GB of free disk space and an internet connection for
the first start. Nothing else has to be installed.

### Windows (download, from 1.1.0)

1. From [**Releases**](https://github.com/enrique363/voldorium/releases/latest), under
   **Assets**, download **`Voldorium-<version>-windows.zip`** (about 2 MB) and unzip it anywhere
   you can write to (not `Program Files`).
2. Start **`Voldorium.exe`** and choose your `.gdi` file when it asks.
3. The first start builds the game from your disc. It first says what it downloads and asks:
   the [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) compiler (about 190 MB), two small
   files from [Flycast](https://github.com/flyinghead/flycast) (the SH-4 sine table and its
   replacement BIOS font) and, only if you have no Python 3.10 or newer, a portable Python
   (about 11 MB). Each is a fixed version checked against its SHA-256, and all of it goes into
   the `builder` folder; nothing is installed on the system. A window then shows the three
   steps (extract the boot files from your dump, translate the game code to C, compile it into
   `sc_game.dll`), which take from about half a minute to a few minutes. The game starts when
   it is done; later starts go straight to the game.

The download holds no game code: `Voldorium.exe` is the runtime (renderer, sound, netplay,
lobby), and the game's code is made from your own disc on your PC. After you update to a new
version, the first start rebuilds `sc_game.dll` the same way (the tools are already there).
Everyone on the same version builds a byte-identical `sc_game.dll`, so Online Versus works
between any two players of that version. The internet lobby serves only the newest release: once
a new version is out, older ones see just an UPDATE NOW entry there until you update (local
network and manual connections still work between two copies of the same version).

To uninstall, delete the folder. Your settings and memory card are in it (`voldorium.ini`,
`vmu_a1.bin`): keep those two files to carry them over to a new version.

From 1.1.6 on, the game says when a newer version is out: the main menu's corner reads
`ver. 1.1.6 (1.1.7 is out)`, and ONLINE VERSUS and GRAPHICS > MORE SETTINGS get a green
**UPDATE TO 1.1.7** line that opens the release page in your browser (the line is in ONLINE
VERSUS and green from 1.1.7 on). Nothing is downloaded or installed for you. The game
asks the lobby server once per start, sending only its version number; `[game] update_check = 0`
turns it off. In Online Versus, an older version's player list holds only an entry named UPDATE
NOW: the internet lobby matches the newest release only. To hear about each release by email, use **Watch > Custom > Releases** on
this repository.

### Linux

You need a 64-bit Linux with glibc 2.28 or newer (any distribution from 2018 on), SDL2 and
OpenGL (desktop systems have them), Python 3, your own disc dump and an internet connection for
the first start.

1. From [**Releases**](https://github.com/enrique363/voldorium/releases/latest), download
   **`Voldorium-<version>-linux.tar.gz`** and unpack it anywhere you can write to
   (`tar xf Voldorium-<version>-linux.tar.gz`).
2. Start **`voldorium`** in that folder and choose your `.gdi` file when it asks (with
   `zenity` or `kdialog`; without either it says where to write the path in `voldorium.ini`).
3. The first start builds `sc_game.so` from your disc, as on Windows, after saying what it
   downloads and asking: the [Zig](https://ziglang.org) compiler (0.14.1, about 50 MB) and the
   two Flycast files, each checked against its SHA-256, into the `builder` folder. It shows the
   build in a terminal window (konsole, GNOME Terminal or xterm; otherwise it writes
   `builder/work/build.log`).

Online Versus matches Linux and Windows players of the same version: the lobby key and the game
are the same, and matches stay in step frame for frame.

## Building it yourself

The whole game (the executables as well as the game module) can also be built from the source.

### The easy way

1. Download the latest version from
   [**Releases**](https://github.com/enrique363/voldorium/releases/latest): under **Assets**,
   **Source code (zip)**. Unzip it anywhere. (The green **Code** button gives the newest work in
   progress instead; players who want to meet online should build the same release.)
2. Double-click **`Build Voldorium.bat`** in the unzipped folder. You can also drop your `.gdi`
   file onto it.
3. Choose your `.gdi` file when it asks.
4. Wait. The first build downloads its tools (about 220 MB, once) and then takes from about a
   minute to ten, depending on the PC. When it is done, the **`Voldorium`** folder opens:
   start `Voldorium.exe`.

What the builder does, so you know what runs on your PC:

| Step | What happens |
| --- | --- |
| Tools | Downloads into `toolchain/` here, at fixed versions, each checked against its SHA-256: the [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) compiler, [SDL2](https://github.com/libsdl-org/SDL), and two files from [Flycast](https://github.com/flyinghead/flycast) (the SH-4 sine table header and its replacement BIOS font). A portable Python too, if you have no Python 3.10 or newer. Nothing is installed on the system; delete `toolchain/` to remove it all. |
| 1. Extract | Reads the boot files from your dump into `extracted/` and checks they are the supported release. |
| 2. Translate | Turns the game code into C (`port/build/sweep/`). |
| 3. GGPO | Builds the rollback netcode library. |
| 4. Compile | Builds `Voldorium.exe` (the runtime: no game code) and the game module `sc_game.dll` (the translated game code, with Flycast's sine table); objects in `%LOCALAPPDATA%\sc-m1`. |
| 5. Player folder | Puts the game, `SDL2.dll`, the font, `voldorium.ini` and `README.txt` in `Voldorium/`. |

Run it again after updating the repository: finished steps are skipped and your settings and
memory card in `Voldorium/` are kept. Builds are reproducible: everyone who builds the same
version gets a byte-identical `Voldorium.exe` and `sc_game.dll` (pinned tools, no time stamps
or folder names in them), which is what the online lobby needs to match players.

### Troubleshooting

| Message | What to do |
| --- | --- |
| `This dump is not SoulCalibur USA (T-1401N, V1.000)` | Only that release is supported. Check the `.gdi` is the USA disc and that its track files are complete. |
| `no high-density data track` | Choose the `.gdi` file itself, with all its `.bin` / `.raw` track files in the same folder. |
| `unable to open output file ... No such file or directory` | You have an old version of the builder and the Microsoft Store version of Python, which hides what it writes in `AppData` from the compiler. Download the latest release: its builder skips that Python. |
| `could not download ...` | Check the internet connection (or a firewall or proxy) and run the builder again. |
| `does not match its pinned SHA-256` | The download was damaged or changed. Delete the `toolchain` folder and run the builder again; if it keeps happening, open an issue. |
| Windows SmartScreen warns about the `.bat` | It is a plain text script: right-click it, **Edit**, to read it first. Then **More info**, **Run anyway**. |
| Windows Defender quarantines `Voldorium.exe` as a Trojan ("executes commands from an attacker", often `Trojan:Win32/Wacatac` with `!ml`) | A known false positive. Each new version is an unsigned program Microsoft has not seen yet, and its first start runs a script that downloads the compiler and builds a DLL, which Defender's machine-learning check reads as a malware loader. In Windows Security > Virus & threat protection > **Protection history**, open the item and choose **Actions > Allow on device**. Only do this for a copy from this repository's Releases or one you built yourself. Reports to Microsoft ([submit as "Incorrectly detected"](https://www.microsoft.com/wdsi/filesubmission)) help clear it for everyone. |
| Another antivirus removes `Voldorium.exe` | The same false positive: allow it, or exclude the Voldorium folder. |
| Online Versus does not find a friend | Both of you must build the same release (the version is in the main menu corner). |

### By hand (developers)

`tools/build.py` does every step and can be run directly: `python -I tools/build.py --gdi
path\to\soulcalibur.gdi [--download] [--player-dir DIR]` (`--help` lists the options). It finds
its tools in this order: the variables `LLVM_MINGW`, `SDL2_DIR` and `FLYCAST` (the environment,
or a `local.env` file at the repository root, which is not committed), an `engines/` folder next
to the repository, then `toolchain/`. The Git Bash scripts `port/m1/build_ggpo.sh`,
`build_win.sh` and `make_player.sh` run its single steps; `port/sh4c/sweep.py` is the
translator and `port/tests/run_all.sh` the test suite.

The game's code and the runtime are separate: `sc_game.dll` (`port/sh4c/module.c` and the
translated code, compiled with `-DSH4_MODULE`) reaches the runtime only through a table of
about twenty functions and variables (`Sh4Host` in `port/sh4c/sh4rt.h`), and `Voldorium.exe`
loads it at start (`port/m1/module.c`). `--only module --gdi ... --module-dir DIR` builds the
module alone. `--only release --release-dir DIR` assembles a folder with the executables, no
game module and the builder (`builder/first_run.bat` and the translator): its first start
builds `sc_game.dll` from the player's disc, after asking. It refuses to finish if any file in
it holds a translated function or a piece of `1ST_READ.BIN`.

On Linux, `tools/build.py` uses [Zig](https://ziglang.org) 0.14.1 (`ZIG`, or `--download`)
for the game module (`--only module`, giving `sc_game.so`) and for the executable `voldorium`
(`--only host`, at the glibc 2.28 baseline; SDL2 and OpenGL development files from the system),
and `--only release` assembles the Linux release folder with `builder/first_run.sh`. For
development, `port/m1/build.sh` builds with the system's gcc into `~/m1_build`, and the test
scripts run there too (`tests/netplay.sh`, `lobby.sh`, `synctest.sh`). `tests/crossplay.sh` and
`tests/lobby_cross.sh` play a Windows copy against a Linux copy in WSL and compare their state
checksums. The lobby key is computed from the same sources on both systems, so a Windows and a
Linux build of the same version meet in the lobby.

Everything you build stays on your machine. Do not upload or share `sc_game.dll`, `sc_game.so`,
a `Voldorium` folder that holds one, or `port/build/`: they contain code translated from the
game.

## Playing

Run `Voldorium.exe` from the player folder. The first time, it asks for your disc dump (the
`.gdi` file) and remembers it in `voldorium.ini`. It starts full screen at your desktop's
resolution; the main menu's **GRAPHICS** entry changes resolution, full screen,
anti-aliasing, VSync and where the fight HUD sits (as in the original 4:3 game by default,
halfway out, or at the screen's edges); its second page, **MORE SETTINGS**, has loading speed
(original or fast), how 4:3 menu pictures fill 16:9, hi-res, original or sharp text, high-res pictures
on or off, and the FPS counter. Music and sound effect volume are in the game's own SOUND
OPTIONS (OPTIONS menu); `[audio] volume` in `voldorium.ini` sets the overall volume.
**F10** also shows or hides the FPS counter (top left corner: the frames per second actually
shown). It's remembered in `voldorium.ini` (`[video] fps`).
**F12** saves a screenshot (PNG, in the `screenshots` folder next to the game; Xbox Game Bar
cannot capture the game's window). **EXIT GAME**, the last main menu entry, quits straight away. **Esc** quits too, when pressed
twice: the first press shows "Press Esc again to quit" for two seconds.
Controllers and keyboard go through SDL2.

**Controls.** Keyboard: arrow keys = D-pad, Z X A S = the Dreamcast's A B X Y, Q / W = L / R,
Enter = Start (`[keys]` in `voldorium.ini`). A controller (Xbox layout) plays with its face
buttons, D-pad or left stick and Start; its shoulder buttons and triggers press L and R. Each of
LB, RB, LT and RT can press other Dreamcast buttons instead, or several at once, set in
`voldorium.ini` while the game is closed:

```ini
[pad]
lb = l
rb = r
lt = a+b
rt = b+y
```

Button names are `a b x y l r start`, joined with `+`. What each Dreamcast button does in a fight
is set by the game's own Button Config (OPTIONS). A second controller is player 2 for VS BATTLE.
Combinations are ordinary inputs, so they work online too.

**Vibration.** Every controller has the Dreamcast's Jump Pack, so the controller rumbles when the
game vibrates in fights, for player 1 and player 2 and online (only your own
controller). `[pad] rumble` sets the strength in percent: `100` normal, up to `200`, `0` off.
The game's own VIBRATION switch (OPTIONS, CONTROLLER SETTING) starts on YES at every launch while
`rumble` is above 0, even if an older save has NO; setting it to NO there lasts until you quit.

**Extra outfits.** At character select, Y and B switch between a character's 1P and 2P outfits,
A or X picks, and holding Y while pressing A picks the third outfit, as on the Dreamcast.
Voldorium adds two: hold **Y** and press **A** on **Inferno** for his final boss form, and hold
**Y** and press **X** on **Voldo** for his original 2P outfit (the one with the bull's head). Fights
keep their usual stages; only the real final battle takes place in Chaos.

**Online Versus** is on the main menu. It lists players around the world (and on your local
network) who are searching with the same build. Pick one to challenge; the other player sees
your ping and accepts or declines. Players are shown as OPPONENT unless they set a nickname
(`[net] name = ...` in `voldorium.ini`); computer names are never sent. Both players must have
built from the same sources: the lobby only matches identical builds. The official lobby is for the
newest official Voldorium release only: older releases see just UPDATE NOW, and changed builds and forks are shown NOT OFFICIAL and must run their own
lobby (`port/lobby`).

Online matches run without your memory card, so both players run exactly the same game. Instead,
both players get **everything unlocked** from the start, whatever their own saves hold: every
character (two full rows at character select), stage, costume and extra mode. Nothing from an
online match is saved to your card.

### Less flashing, and CPU outfits (from 1.2.7)

Both are off by default and are set in `voldorium.ini`, the text file next to `Voldorium.exe`
(`voldorium` on Linux). Close the game, open the file in any text editor, change the line, save and
start the game again. If your file comes from an older version and has no such line, add it right
below the `[video]` or `[game]` heading.

```ini
[video]
flashing = 0

[game]
cpu_outfit = main
```

- **`flashing = 0`** is for photosensitive players. The round timer stays one steady colour in its last
  10 seconds, the main menu's NEW modes stay yellow, and soul charge fades in and out in its colour
  instead of strobing. It changes only your own screen, so you can use it online. It doesn't remove
  every flash in the game: during a soul charge a small white spark still twinkles on the weapon, and
  the switch from red to green is quick.
- **`cpu_outfit = main`** makes CPU opponents wear their main outfit in Arcade, Survival and Time
  Attack instead of a random one. If you play the same character in the main outfit, the CPU takes
  its 2P outfit. The final Inferno keeps his boss form.

### Settings (`voldorium.ini`)

`voldorium.ini` sits next to the executable, with a note above each line. Settings marked ✓ can
also be changed in the game (**GRAPHICS**, applied at once); edit the others while the game is
closed.

| Section | Setting | Values | In game | What it does |
|---|---|---|---|---|
| `[game]` | `disc` | path to a `.gdi` | | Your disc dump. Delete the line to be asked again. |
| | `font` | file | | The Dreamcast system font (optional, `biosfont.bin`). |
| | `loading` | `original`, `fast` | ✓ | Disc reads at the Dreamcast drive's speed, or instant; `fast` also speeds up the memory card save screen. Online is always `original`. |
| | `vmu` | file | | The memory card (default `vmu_a1.bin` next to the game). |
| | `unlock_all` | `0`, `1` | | `1` unlocks everything offline: characters (no NEW labels), costumes, stages, extra modes, all 338 Art Gallery pictures and every Mission Battle chapter. Added to what your memory card holds and saved on it, so it stays unlocked after setting it back to `0` (back up `vmu_a1.bin` first to keep a copy without it). |
| | `cpu_outfit` | `random`, `main` | | `main`: CPU opponents (Arcade, Survival, Time Attack) always wear their main outfit instead of a random one; in a mirror match the CPU takes its 2P outfit when you wear the main one. Arcade's final Inferno keeps his boss form. |
| | `update_check` | `1`, `0` | | Asks the lobby server for a newer version at the main menu (sends only the version). |
| `[video]` | `fullscreen` | `1`, `0` | ✓ | Full screen or a window (also Alt+Enter / F11). |
| | `resolution` | `native`, `77%`, `67%`, `59%`, `50%`, `1920x1080`, `1920x1200`... | ✓ | The size the game is drawn at, and its shape: your monitor's (from 4:3 to 16:9; wider screens get side bars), a share of it that AMD FSR 1 sharpens back up to full size (for slower PCs), or a 16:9, 16:10 or 4:3 size. |
| | `upscale` | `fsr`, `linear` | | How a picture drawn smaller than the screen is enlarged: AMD FSR 1 (default) or plain bilinear. |
| | `window` | `1280x720`... | | The window's size when not full screen. |
| | `msaa` | `0`, `2`, `4`, `8` | ✓ | Anti-aliasing. Not set: chosen at the first start for your graphics card (2 or 4). |
| | `vsync` | `1`, `0` | ✓ | On: no tearing. Off: lowest input delay. |
| | `fps` | `1`, `0` | ✓ | Show the frames per second in the top left corner (also F10). |
| | `flashing` | `1`, `0` | | `0` reduces flashing for photosensitive players: the round timer (last 10 seconds) and the main menu's NEW modes stay one steady colour, and soul charge fades in and out in its colour instead of strobing. Only your own screen, also online. |
| | `slow_hint` | `1`, `0` | | When the game keeps falling behind in fights (offline), suggest lighter graphics settings once at the bottom of the screen. |
| | `hud` | `4:3`, `middle`, `edges` | ✓ | Where the fight HUD sits in 16:9. Only your own screen, also online. |
| | `backgrounds` | `stretch`, `blur`, `black`, `replace` | ✓ | How 4:3 menu and loading pictures fill 16:9 (`replace`: 16:9 art from the `art16x9` folder). The Mission Battle map and Art Gallery pictures are never stretched: `stretch` gives them blurred sides. |
| | `text` | `smooth`, `sharp` | ✓ | Menu and HUD text upscaled with smooth edges, or the original pixels (menu TEXT SHARP). |
| | `fonts` | `1`, `0` | ✓ | Smooth text in high resolution (curved outlines, Anime4K colour; menu TEXT HI-RES), or the lighter smooth text of earlier versions (TEXT ORIGINAL). Not set: chosen at the first start for your graphics card. |
| | `portraits` | `1`, `0` | ✓ | Character select portraits, menu and loading screen pictures enlarged in detail by Anime4K on the GPU (menu HI-RES PICTURES), or as before. Not set: chosen at the first start for your graphics card. |
| `[audio]` | `enabled` | `1`, `0` | | `0`: no sound at all. |
| | `volume` | `0` to `200` | | Overall sound volume in percent (music and effects separately: the game's SOUND OPTIONS). |
| `[keys]` | `up down left right a b x y start l r` | SDL key names | | Keyboard controls (`Up`, `Z`, `Return`...). |
| `[pad]` | `lb rb lt rt` | `l`, `r`, `a+b`... | | What a controller's shoulder buttons and triggers press: Dreamcast buttons (`a b x y l r start`), `+` for several at once. Default: L and R. |
| | `rumble` | `0` to `200` | | Controller vibration (the Dreamcast Jump Pack) in percent: `100` normal, `0` off. |
| `[net]` | `name` | text | | Your nickname in the Online Versus lobby (empty: OPPONENT). |
| | `port` | `7000` | | UDP port for online play. |
| | `delay` | frames, `2` | | Fight input delay online; rollback covers the rest. |
| | `menu_delay` | frames, `8` | | Menu input delay online; raise it over long distances. |
| | `peer`, `player` | `address:port`, `1`/`2` | | Manual connections without the lobby (README.txt). |
| | `lobby` | `host:port`, `none` | | Your own lobby server; `none` turns the internet lobby off. |

More detail is in `port/README.md` and in the README.txt of the player folder.

## Steam Deck

**We recommend SteamOS with the Linux version on the Deck:** it performs best there.
Online Versus matches Deck, Linux and Windows players of the same version.

**Hi-res text and pictures:** on the Deck we recommend TEXT ORIGINAL and HI-RES PICTURES OFF
(GRAPHICS, MORE SETTINGS); the first start sets them so. Turned on, each new menu or loading
screen pauses while its pictures are enlarged.

**Windows installed on the Deck is not supported.** Voldorium draws with OpenGL, and the
Deck's Windows graphics driver adds a large fixed cost to every OpenGL frame, so fights stutter
whatever the settings. If your Deck runs Windows, use SteamOS (for example as dual boot) to play
Voldorium.

- **Linux (native):** copy the unpacked Linux download and your disc dump (the `.gdi` and its
  track files) to the Deck. In Desktop Mode, start `voldorium` once: it asks for the dump and
  builds the game (SteamOS's desktop includes Python and kdialog). Then in Steam choose **Games
  > Add a Non-Steam Game to My Library** and add `voldorium`.
- **Windows, through Proton:** copy the Windows `Voldorium` folder (after its first start) and
  your dump, add `Voldorium.exe` the same way, and in its **Properties > Compatibility** tick
  **Force the use of a specific Steam Play compatibility tool** and pick a recent Proton. Tested
  under Wine 10 (boot, menus, fights, and a lobby match against a Windows PC).

The Deck's controls work as a controller (Steam Input). Its 1280x800 screen shows the game in
16:10 at the native resolution: the picture takes the screen's shape (from 4:3 to 16:9) by
showing a little less at the sides. The game itself is the same 16:9 game on every screen, so
online players still meet whatever their screens. The defaults (full screen, VSync on) suit the Deck's 60 Hz screen.

## Hosting a lobby server

The game uses a public lobby by default. To run your own, see `port/lobby/README.md`
(`sc_lobby.py`, UDP 7100 lobby and 7101 relay, with a systemd unit) and set
`[net] lobby = host:7100` on every player's copy.

## Credits

- [enrique363](https://github.com/enrique363): project lead, direction, testing on real
  hardware and networks.
- [Claude](https://claude.com/claude-code) (Anthropic), through Claude Code: the translator,
  the runtime, the online lobby and the tools, co-author of every commit.

## Licenses

The project's own code is provided for personal, non-commercial use with a legally owned copy
of the game. Third-party parts keep their own licenses:

- GGPO: MIT (`third_party/ggpo/LICENSE`)
- AMD FidelityFX Super Resolution 1 (FSR 1): MIT, ported to GLSL in `port/m1/render.c` (the
  licence text is with it)
- Anime4K (bloc97): MIT, its Upscale CNN x2 (VL) shader in `port/m1/a4k_shaders.h`, made by
  `tools/a4k_shaders.py` (the licence text is with it)
- SDL2: zlib (linked at build time, shipped as `SDL2.dll`; on Linux the system's own)
- Zig (MIT): the Linux builder downloads it at first start; it is not shipped
- Flycast: GPL-2.0. Its sine table header (the SH-4 FSCA results, measured on the hardware)
  and its BIOS font are downloaded by the builder from Flycast's repository at a pinned commit,
  or taken from your own checkout, at build time; they are not stored here. The patches in
  `flycast-trace/` and `port/m0/flycast-hooks/` apply to a Flycast checkout and are offered
  under the GPL-2.0.