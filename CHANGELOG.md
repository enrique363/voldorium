# Changelog

All builds need your own legal disc dump of SoulCalibur (USA, T-1401N, V1.000); see the README.

## 1.2.7 (2026-12-26)

### Changed
- **Online Versus is for the newest release only:** once a new version is out, the internet
  lobby shows older versions just an UPDATE NOW entry, so everyone online plays the same,
  current version. Local network and manual connections are unchanged. (This is a lobby server
  change, so it already applies to 1.2.6 and older.)

### Added
- **CPU opponents in their main outfit** (enrique363/voldorium#44): `[game] cpu_outfit = main` in
  `voldorium.ini` makes the CPU always wear its main outfit in Arcade, Survival and Time Attack,
  instead of a random one of those you've unlocked. In a mirror match it takes its 2P outfit
  when you wear the main one, so you can still tell yourselves apart, and Arcade's final Inferno
  keeps his boss form. The default, `random`, is the original behaviour.
- **Less flashing** (enrique363/voldorium#43): `[video] flashing = 0` in `voldorium.ini`
  calms three effects: the round timer stays one steady colour in its last 10 seconds (instead of
  pulsing between yellow and red up to 7 times a second), the main menu's NEW modes stay yellow
  (instead of a new colour every frame), and soul charge fades in and out in its own colour
  (instead of strobing 15 times a second). Only your own screen changes, so it works online too.
  Still there: a small white spark that twinkles on the weapon during a soul charge, and its quick
  switch from red to green.

A `voldorium.ini` carried over from an older version doesn't have these two lines: add them under
`[video]` and `[game]`.

## 1.2.6 (2026-12-18)

### Added
- **Controller vibration** (enrique363/voldorium#35): every controller now has the Dreamcast's
  Jump Pack, so the controller rumbles in fights like on the Dreamcast, for both players and online
  (your own controller only). `[pad] rumble` in `voldorium.ini` sets the strength in percent
  (`100` normal, up to `200`, `0` off). The game's VIBRATION switch starts on YES at every
  launch while it's on, even over an older save that has NO.
- **FPS counter** (enrique363/voldorium#37): FPS COUNTER in GRAPHICS > MORE SETTINGS, or F10,
  shows the frames per second in the top left corner (remembered in `voldorium.ini`, `[video] fps`).
- **Lighter settings for older graphics cards** (enrique363/voldorium#38): on a new install, the
  first start now also picks ANTI-ALIASING, and treats older cards (NVIDIA GTX 1650 and 1630,
  GTX 1050 and 1030 and before, the MX laptop chips, AMD RX 560 and before) like integrated
  graphics: 2X, HI-RES PICTURES OFF and TEXT ORIGINAL. Other cards get 4X as before. Settings
  you already have are kept.
- **A hint when the game runs slowly:** if it keeps falling behind in fights (offline), a line at
  the bottom of the screen suggests lower ANTI-ALIASING or HI-RES PICTURES OFF, once per session
  (`[video] slow_hint = 0` turns it off).
- **Performance notes for bug reports:** `[debug] perf = 1` in `voldorium.ini` writes slow frames
  (with their texture and disc work) and frame times to `m1_log.txt`.

### Changed
- **The dedicated graphics card is preferred** on PCs that also have Intel graphics: NVIDIA and AMD
  drivers now run Voldorium on the faster card.
- **VOLUME left the GRAPHICS menu** to make room for the FPS counter: the game's own SOUND
  OPTIONS set music and sound effect volume, and `[audio] volume` in `voldorium.ini` still sets
  the overall volume.
- **More of the intro fills the screen** (enrique363/voldorium#36): the speed lines, Xianghua's
  patterned wall and the glow behind the SoulCalibur logo are stretched to 16:9 like the
  menu pictures (`[video] backgrounds = stretch`, the default). The framed shots (the face strips, the
  paper screens) stay as they are.

### Fixed
- **A black flash in the intro** as the camera starts flying to the yellow horizon after the
  Namco logo: the game skips drawing a frame or two there, and the previous picture now stays
  on screen instead of black.
- **The first-start build finds a newer Python next to an older one** (enrique363/voldorium#40):
  when `py` and `python` start Python 3.9 or older but 3.10 or newer is also installed, the build
  now uses the newer one (through the Python launcher, `py -3.12` and so on) instead of downloading
  a portable one.

## 1.2.5 (2026-12-11)

### Fixed
- **VSYNC ON could still tear** (enrique363/voldorium#31): VSYNC ON used adaptive VSync, which
  shows a frame that misses the screen's refresh at once, half drawn. Offline it now uses plain
  VSync, so a frame never tears. Online matches keep adaptive VSync, so a late frame during
  rollback doesn't slow the match down.

### Changed
- **The online lobby is for official releases only:** builds that aren't an official Voldorium
  release (forks, changed builds) now see only a NOT OFFICIAL entry in ONLINE VERSUS and are
  never matched. Forks can run their own lobby with `port/lobby`.

## 1.2.4 (2026-11-30)

### Fixed
- **Inferno's boss form in Arcade, Survival and Time Attack** (enrique363/voldorium#30): every
  fight took place on the same stage, a leftover from before the first fight. Each fight now
  gets the stage the game picks for that opponent.
- **Inferno's boss form against Inferno** (enrique363/voldorium#30): in the final Arcade battle
  (or any fight with a regular Inferno loaded after a boss one), the boss form's flames were
  drawn as blocky squares. They now show normally.
- **LOADING ORIGINAL and the memory card save screen** (enrique363/voldorium#29): the save
  screen after a fight ("Saving SOULCALIBUR game data...") always ran 8 times as fast. It now
  only does with LOADING FAST; with ORIGINAL it takes the Dreamcast's 2.5 s.

## 1.2.3 (2026-11-24)

### Fixed
- **Linux first start stuck downloading Zig** (enrique363/voldorium#28): the compiler now comes
  from Zig's community mirrors first, with ziglang.org as the last resort, shows its progress,
  and moves on to the next source when one fails or crawls. Every source is still checked
  against the pinned SHA-256.

## 1.2.2 (2026-11-24)

### Added
- **Voldo's original 2P outfit** (enrique363/voldorium#22): the US release replaced Voldo's 2P
  outfit, but the original one (the Japanese and European outfit, with the bull's head) is still
  on the US disc. On the character select screen, hold **Y** and press **X** on Voldo to play in
  it. Nothing else changes: Y switches to the US 2P outfit as before, and holding Y while pressing
  A still picks his third outfit. Works in every mode, Online Versus included.
- **Inferno's final boss form** (enrique363/voldorium#23): the flaming Inferno you fight at the
  end of Arcade mode is now playable as his third outfit. On the character select screen, hold
  **Y** and press **A** on Inferno. His usual outfits stay on A and Y, and fights keep their
  usual stages: only the real final battle takes place in Chaos.
- **High-res pictures** (enrique363/voldorium#24): at resolutions above 480p the character
  select portraits, small and large, the main menu backgrounds and the loading screens'
  pictures (backgrounds, the VS screen's portraits) are enlarged in detail on
  your graphics card by Anime4K (MIT licence), a small neural network made for drawn art,
  instead of being blown up blurry. A tiled background is enlarged as one picture, so its
  tiles meet without seams. GRAPHICS, MORE SETTINGS, **HI-RES PICTURES** turns it off
  (`[video] portraits = 0`). With
  an update available, that page's BACK line becomes the UPDATE line.
- **Hi-res text** (enrique363/voldorium#24): menu and HUD text (the game's fonts, names, timer,
  round messages) keeps smooth curved outlines instead of the original pixels' steps, its
  colour is enlarged by Anime4K, and with anti-aliasing on, the outlines are antialiased.
  GRAPHICS, MORE SETTINGS, TEXT now cycles HI-RES (default), ORIGINAL (the smooth text of
  earlier versions, lighter for slower graphics; `[video] fonts = 0`) and SHARP.
- **Hi-res text and pictures are chosen for your graphics card at the first start**: they are
  meant for PCs with a dedicated graphics card. On the Steam Deck, on integrated graphics (most
  laptops) and on cards too slow for a short Anime4K test, the first start sets HI-RES PICTURES
  OFF and TEXT ORIGINAL, which we recommend there (each new menu or loading screen would pause
  while its pictures are enlarged); elsewhere both are on. The choice is written into
  `voldorium.ini` once and never changed again; the GRAPHICS menu changes it any time.
- **Unlock everything offline** (enrique363/voldorium#26): `[game] unlock_all = 1` in
  `voldorium.ini` unlocks everything a complete save has: every character (already played, so
  without NEW labels), costume, stage and extra mode, all 338 Art Gallery pictures in every
  gallery, every Mission Battle chapter with its missions marked as played, and the main menu
  of a finished game. It adds to your memory card's progress (records, points and earned
  unlocks stay) and is saved on the card, so it stays unlocked after setting it back to 0. Only
  in the ini file, not in the menus.

### Changed
- **No more slowdown when Inferno explodes** (enrique363/voldorium#11, enrique363/voldorium#19):
  for about a second after Inferno's last round, the game rewrites about 5 textures every frame.
  Decoding them took about 9 ms per frame even on the test PC (Ryzen 7 7700), which on slower
  CPUs pushed frames past 16.7 ms. Texture decoding is now much faster: that scene takes about
  1.5 ms per frame (496 ms of texture work over the scene down to 46 ms). On Linux and the Steam
  Deck the scene also had a second, bigger cost: each rewritten texture was written into the
  texture already in use, and Mesa waited for the GPU to finish drawing with it first. Five
  waits a frame meant 43 to 62 ms of drawing per frame, about 15 FPS for a second. A rewritten
  texture now gets a fresh texture instead. Same pictures, byte for byte. A third cost, found
  with the test 4 and 5 profilers, remained on every system: the explosion's flames share a
  texture with the high resolution hit level labels, and recolour it every frame. Each new
  colouring rebuilt the labels' art, enlarging the whole texture 4 times (18 to 26 ms a frame).
  Polygons that draw none of the labels now use the plain texture, and the explosion draws in
  about 1 ms a frame.
- **Fights draw about 5 times faster** (enrique363/voldorium#19): a flaw in the port's texture
  cache put almost every texture in the same few places, so each lookup searched through every
  texture seen since the game started, and drawing got slower the longer you played. A lookup
  now looks at one place: 4.8 ms down to 0.8 ms of drawing per fight frame on the test PC by the
  end of arcade mode.
- **Menu screens open without a hitch** (enrique363/voldorium#19): smooth text enlarges new 2D
  textures on the processor, about 9 ms each, and a menu screen's first frames bring several
  (10 to 40 ms a frame). The enlargement now runs on a separate thread: a new texture is drawn
  plain for a frame, then smooth.
- **Shorter hitch when a fight starts** (enrique363/voldorium#19): the roughly 30 new textures
  on a fight's first frame now decode in 7 ms instead of 31 ms on the test PC (on a Steam Deck
  the hitch was about 100 ms).
- **Steam Deck fights hold 60 FPS** (enrique363/voldorium#19): a fight frame used to send each
  of its ~3,800 polygons to the graphics driver with its full drawing state, about 20 calls
  each. Now only what changes is sent (about 220 state changes per fight frame). On a Steam Deck
  LCD, fight frames over 17.5 ms went from 34% to 3%, so fights now lock to 60 FPS instead of
  settling at about 58. Drawing a fight frame on the test PC: 1.02 ms down to 0.59 ms. Same
  pictures, byte for byte (79 screenshots across Arcade, the Mission Battle map and the Art
  Gallery).
- **Smooth memory card save screen** (enrique363/voldorium#19): the save screen runs faster
  than the original by running unshown frames between shown ones. It ran a fixed 8 frames per
  shown frame, which on a Steam Deck took 41 ms each, so the screen moved at 24 FPS. Now each
  shown frame runs only as many as fit in 9 ms: still 60 FPS on screen, still faster than the
  original's 2.5 s, and exactly the same game frames.
- **The log says why VSync is off**: `video: vsync off` now adds whether VSYNC is OFF in the
  settings or the graphics driver refused it, with the driver's reason.
- **The mouse cursor hides** (enrique363/voldorium#21, enrique363/voldorium#25) after 2 seconds without moving, in a
  window and in full screen. Moving the mouse shows it again.

### Fixed
- **Mission Battle objective box with HUD EDGES or MIDDLE** (enrique363/voldorium#21): a one-line
  objective ("Defeat both enemies!") is a shorter box than a two-line one, too short to be kept
  together as one window, so its ends went to the screen sides and its right half was drawn as a
  sliver across the text. Boxes across the middle of the screen now count as a window from a
  lower height. Two-line boxes and the rest of the HUD are unchanged.
- **Disc dumps with quoted track names** (enrique363/voldorium#27, thanks @GUMMIBRI): a .gdi can
  put its track file names in quotes, which names with spaces need (`"SoulCalibur (Track 3).bin"`).
  Voldorium cut such a name at its first space and could not open the disc; both the game and the
  first-start build now read the whole quoted name.

## 1.2.1 (2026-11-17)

### Changed
- **Art Gallery pictures are never stretched**: with BACKGROUNDS STRETCH (the default), the
  gallery's artwork is now shown at its true shape with blurred sides, like BACKGROUNDS BLUR, also
  with its caption open and while changing pictures. The gallery's menus still stretch.

### Fixed
- **Mission Battle map sides** (enrique363/voldorium#17): once more than one region is open, the
  map draws a margin of map pieces beyond the 4:3 screen, for its scrolling. That margin was taken
  for a repeating wallpaper, so the sides showed loose pieces of the wrong part of the map and a
  black corner, jumping as the map changed region. The margin is now left out, and the sides
  follow the background setting (blurred, black...) as on the rest of the map.

## 1.2.0 (2026-11-15)

### Added
- **FSR 1 upscaling** (from enrique363/voldorium#13): four new resolution choices draw the game at
  77%, 67%, 59% or 50% of your screen's resolution and enlarge it with AMD FidelityFX Super
  Resolution 1, which keeps edges sharp, for slower PCs and handhelds. The resolution line in
  GRAPHICS now goes NATIVE, FSR ULTRA QUALITY, QUALITY, BALANCED, PERFORMANCE, then the fixed
  sizes (the help line shows the size it draws at); in `[video]`, `resolution = 67%`.
  A fixed size smaller than the screen is enlarged with FSR too; `upscale = linear` keeps the
  plain enlargement of earlier versions.
- **BACKGROUNDS BLACK** (enrique363/voldorium#15): a fourth choice for 4:3 menu and loading
  pictures in widescreen, next to stretch, blur and replace: plain black sides, as on a 16:9 TV.
  In GRAPHICS, or `backgrounds = black` in `[video]`.

### Changed
- **Esc quits when pressed twice** (enrique363/voldorium#16): the first press shows "Press Esc
  again to quit" at the bottom of the screen for two seconds, without pausing the game, so a
  stray key press no longer ends the game (or an online match). EXIT GAME in the main menu still
  quits straight away.

### Fixed
- **One copy at a time**: starting Voldorium while it is already running (a double click counted
  twice, say) brings the running game to the front instead of starting a second copy, which
  played the intro and its music behind the menu and showed it after EXIT GAME. The restarts
  into and out of an Online Versus match are not affected.
- **Reverb** (enrique363/voldorium#14): the sound chip's effects processor read its delay
  and work memory from the wrong places, so the reverb on the Art Gallery music, the intro and
  wherever else the game uses it did not sound like the music's echo. It now matches the emulator
  Flycast's.

## 1.1.10 (2026-11-14)

### Fixed
- **EXIT GAME** quits straight away, like Esc, instead of first showing a small Windows message box.

## 1.1.9 (2026-11-14)

### Added
- **EXIT GAME in the main menu** (enrique363/voldorium#11): quits Voldorium, also with a
  controller (Esc was the only way before).

### Fixed
- **Fog table** (enrique363/voldorium#11): the PowerVR's table fog (distance fog that fades
  into a colour) is drawn now. The Water Labyrinth's far cave fades into darkness instead of
  showing pieces that pop in and out, and the character select's light tunnel fades softly into
  its bright band instead of ending in hard edges.
- **Stage select in widescreen** (enrique363/voldorium#11): the stage tiles and the chosen
  stage's plate are drawn at 4:3 proportions with their panel, so they sit inside it with their
  NEW labels, on every screen shape.
- **Animated textures** (enrique363/voldorium#11): textures the game changes every frame (palette
  cycling, such as the five in Inferno's defeat) get new contents in place instead of new
  storage each time, which some graphics drivers had to wait for. Reported as a frame drop in
  Inferno's defeat; on the test PC that scene was already well within a frame.
- **Ending credits with BLUR backgrounds** (enrique363/voldorium#11): when the credits shrink
  the ending picture into a frame, the sides stay black instead of showing dark bars and seams;
  4:3 pictures that fill the screen keep their blurred or stretched sides.

## 1.1.8 (2026-11-13)

### Added
- **16:10 and other screen shapes** (enrique363/voldorium#10): the picture takes the shape of the
  resolution, from 4:3 to 16:9. NATIVE follows your screen, so a 16:10 monitor or the Steam
  Deck is filled instead of showing bars above and below; GRAPHICS also offers 16:10 sizes
  (1280x800, 1680x1050, 1920x1200, 2560x1600...) and 4:3 sizes (1024x768, 1440x1080, 1600x1200...;
  4:3 shows the game as framed on the Dreamcast). A narrower picture shows a little less at the
  sides; the HUD placements (EDGES, MIDDLE, 4:3) follow its edges (at 4:3 all three are the
  original HUD). The game itself stays the 16:9 game, so players with different screens still
  meet online.
- **Shoulder buttons and triggers** (enrique363/voldorium#10): `[pad] lb rb lt rt` in
  `voldorium.ini` set what each presses: a Dreamcast button or several at once (`lt = a+b`).
  They no longer have to repeat L and R.
- **F12 takes a screenshot** (enrique363/voldorium#10): a PNG of the picture at the drawing
  resolution, in a `screenshots` folder next to the game. Xbox Game Bar shows its overlay but
  captures nothing from the game's OpenGL window.

### Fixed
- **Unlock announcements** (enrique363/voldorium#10): the CONGRATULATIONS! screens that show a new
  character, stage, costume or mode (after an Arcade clear, for example) ran 8 times too fast
  and their fanfare came out in fragments. They shared their game mode with the memory card save
  that follows, which Voldorium speeds up; now only the save is sped up, and the announcements
  run and sound as on the Dreamcast, with either LOADING setting.
- **Online Versus has the full roster**: online matches run without a memory card (both players
  must run the same game), so character select had only the starting characters, one row. Both
  players now get every character, stage, costume and extra mode unlocked in online matches, the
  same on both sides and never from either player's card.

## 1.1.7 (2026-11-09)

### Changed
- **The update notice's UPDATE TO line is green** (the main menu's green, as on ONLINE
  VERSUS), and it is also in the ONLINE VERSUS lobby, below the players. Selecting it opens the
  release page.

## 1.1.6 (2026-11-09)

### Added
- **Update notice**: at the main menu the game asks the lobby server once whether a newer version
  is out, sending only its version number. When one is, the corner reads `ver. 1.1.6 (1.1.7 is
  out)`, the ONLINE VERSUS and GRAPHICS help lines mention it, and GRAPHICS > MORE SETTINGS gets
  UPDATE TO x.y.z, which opens the release page in the browser (a full screen game is minimized
  first). Nothing is downloaded or installed. No answer, no notice; nothing waits for it.
  `[game] update_check = 0` turns it off, and so does `[net] lobby = none`.
- **Lobby server**: answers the update check with the newest GitHub release, and shows players of
  1.1.5 and earlier an entry named UPDATE NOW at the top of their Online Versus player list
  while a newer release exists (a challenge to it is declined; older versions can show nothing
  but a player's name there).

## 1.1.5 (2026-11-08)

### Added
- **More settings in the game** (enrique363/voldorium#9): GRAPHICS has a second page, MORE
  SETTINGS, with loading speed (moved there), backgrounds (how 4:3 menu pictures fill 16:9:
  stretch, blur or replace), text (smooth or sharp) and the sound volume (off, 25, 50, 75,
  100). Like the other GRAPHICS settings they apply at once and are saved in `voldorium.ini`.
- **Every `voldorium.ini` setting is documented**: a table in the README and a section in the
  player folder's README.txt list each setting, its values and whether the game can change it.
  `voldorium.ini` itself now has a note above each line, and the game keeps those notes when it
  saves the file.

### Changed
- **The fight HUD now defaults to 4:3 everywhere**: a `voldorium.ini` without a `hud` line
  (from a version before 1.1.4) now starts with 4:3 too, instead of EDGES. A `hud` setting you
  chose is kept.

### Fixed
- Saving settings from the game no longer drops a `[debug]` section from `voldorium.ini`.

## 1.1.4 (2026-11-08)

### Added
- **Fight HUD placement** (enrique363/voldorium#7): GRAPHICS > HUD and `[video] hud` in
  `voldorium.ini`. 4:3 places the life bars, names and round markers as in the original 4:3
  game, close together in the middle; MIDDLE moves them halfway out; EDGES puts them at the sides
  of the 16:9 screen, as in earlier versions. New installs start with 4:3; a `voldorium.ini`
  carried over from an earlier version keeps EDGES until you change it. Only the HUD moves (it is
  never stretched in any mode), and only on your own screen: online opponents can use different
  settings.

## 1.1.3 (2026-10-31)

### Fixed
- **Windows display scaling shrank the game's resolution** (enrique363/voldorium#5): with the
  display scale above 100% (Settings > System > Display > Scale, often 150% on TVs), Windows
  told Voldorium the screen was smaller than it is (a 1920 x 1080 TV at 150% looked like
  1280 x 720), so GRAPHICS offered nothing above that and the picture was drawn small and
  stretched up. Voldorium now handles scaling itself (DPI aware): it sees the screen's real
  resolution and draws at it. The log says what it sees (`video: display 1920x1080, DPI aware`).

## 1.1.2 (2026-10-29)

### Added
- **A native Linux version** (`Voldorium-1.1.2-linux.tar.gz`), made the same way as the
  Windows one: the download holds no game code, and the first start builds the game module
  `sc_game.so` from your own disc, after saying what it downloads and asking. It uses the Zig
  compiler (pinned, about 50 MB, SHA-256 checked) and Python 3 from the system, asks for the
  disc dump with the desktop's file picker (zenity or kdialog) and shows the build in a terminal
  window. One build runs on any 64-bit Linux with glibc 2.28 or newer (2018 on), SDL2 and
  OpenGL.
- **Online Versus between Linux and Windows**: both meet in the same lobby (local network or
  internet, direct or through the relay) and play in step with rollback. In tests a Windows and a
  Linux copy played lobby matches and two-peer sessions with about 200 rollbacks each, and every
  state checksum both reported was identical.
- Tests: `port/tests/crossplay.sh` (a Windows and a Linux peer) and `port/tests/lobby_cross.sh`
  (a lobby match between them through a local lobby server); the netplay, lobby and SyncTest
  scripts also run on Linux.

### Changed
- GGPO (`third_party/ggpo`) builds on Linux: its Linux platform layer did not compile upstream.
  Its packets are byte for byte the same on both systems.
- Linux builds: the game runs on a 64 MB stack as on Windows, the time limit and the hang report
  of development runs work there too, and a copy started from the desktop logs to `m1_log.txt`
  next to the executable.

### Fixed
- Online matches no longer freeze when a fight ends. Leaving a fight raises the input delay
  (2 frames in fights, 8 elsewhere), and GGPO sent the other player only the new frame, not the
  frames the longer delay inserts; it then stopped on an internal check (on Windows behind an
  unseen message box) and the other player saw the connection drop. GGPO now sends those
  frames too (`third_party/ggpo`, `udp_proto.cpp`).

## 1.1.0 (2026-10-27)

### Changed
- **The game's code is now a module of its own, `sc_game.dll`, and `Voldorium.exe` holds none
  of it** (885 KB instead of 17.5 MB; the build checks for translated functions and pieces of
  the game's executable). The module talks to the runtime through a fixed table of about twenty
  functions and variables. Same game: screenshots from the menus into a fight are byte-identical
  to 1.0.10, SyncTest and netplay checksums match, and the game runs within a few percent of
  1.0.10's speed (unpaced; far inside a 60 fps frame). Builds of the module are reproducible: the
  same disc and version give the same file on every PC.
- The lobby's build key now also covers the translator, so players who meet online run the same
  game module as well as the same executable.

### Added
- **A ready-to-run Windows download** (`Voldorium-1.1.0-windows.zip`, about 2 MB): unzip it,
  start `Voldorium.exe`, choose your disc dump. It holds no game code.
- **First start builds the game from your disc.** A Voldorium folder without `sc_game.dll`
  (the download, or `tools/build.py --only release`) builds it at its first start, after saying
  what it downloads and asking: `builder/first_run.bat` extracts, translates and compiles, in
  about half a minute on a fast PC once the tools are there. A module from another version is
  rebuilt the same way. See the README's Installing section.

## 1.0.10 (2026-10-24)

### Fixed
- **Arcade: the VS screen before Inferno was garbled for a moment** (enrique363/voldorium#2).
  The VS screen's last picture is held while the next stage loads, but the hold only started
  after a megabyte or more of textures at once, and the stage before Inferno is smaller. It now
  starts as soon as the stage's textures overwrite the VS screen's own.

## 1.0.9 (2026-10-24)

### Fixed
- **GRAPHICS > LOADING sent the game into character select** and it could not be left
  (enrique363/voldorium#2): the menu did not recognise its new line and passed the choice on to
  the game's own menu. Selecting it now switches between ORIGINAL and FAST as intended.

## 1.0.8 (2026-10-24)

Fixes from the first issue reports (enrique363/voldorium#1, enrique363/voldorium#2) and more.

### Fixed
- **Practice: FREESTYLE SETTINGS > GUARD IMPACT stopped the game** ("call/jump to 8c032a36: no
  translated function"). The translator now also follows the calls made by functions found
  through pointer tables, which brought in the one function that was missing.
- **Practice menus in 16:9**: the pause menu, the command list and the attack data panel were
  pulled apart (some lines at the left, some in the middle, some at the right). In fights, a
  window's pieces now move together with the window.
- **Character select: dark and bright lines sweeping across the animated background.** The
  light streaks behind the portraits are 3D strips; a strip with a point behind the camera was
  mistaken for flat 2D artwork and narrowed for 16:9 while its neighbours were not, so cracks
  opened between them and showed what lies behind (a bright band, or black). Triangles that
  reach behind the camera are also left out now, as the Dreamcast does: some graphics cards drew
  them as black streaks.
- **Options menu: the scrolling logos flickered** at the sides and were cut in half: they now
  repeat across the whole 16:9 picture.
- **Mission Battle map: the markers flickered and jumped** between two positions (whenever the
  flying comet reached the edge of the screen). The map is now drawn undistorted with its
  markers, with a blurred copy of the map at the sides.
- **Character select (Practice, VS): the two big portraits were stretched** once both players
  had picked: they are no longer taken for a background picture.
- **Before each fight: a garbled VS screen, and the VS screen rushed** (enrique363/voldorium#2).
  Disc reads were instant, so the VS screen was cut short and its sideways sweep-in barely
  played, and the stage's textures replaced its pictures while it was still shown. Disc reads
  outside fights now take the Dreamcast drive's time (as in Flycast), so the VS screen lasts as
  long as on the console, and its last whole picture stays on screen while the fight loads.
  Fights keep instant reads (online play is not affected).
- **The intro ran too fast**: it streams from the disc, so with instant reads it outran the
  original. With the drive's timing it now lasts as long as in Flycast (9031 frames against
  about 9040).

### Added
- **Fast loading** (GRAPHICS menu: LOADING ORIGINAL / FAST; `[game] loading` in
  `voldorium.ini`): FAST makes every disc read instant, as in 1.0.7 (the VS screen is then cut
  short again, but no longer garbled). Online matches always load at the original speed, so both
  players stay in step.
- **High resolution hit level labels in Practice**: the HIGH / MID / S-MID / LOW and "!" labels
  shown at a hit were 64 x 64 pixel pictures drawn several times larger (blocky, and no
  smoothing could add the detail). They are redrawn at 4 times the size in the same style
  (`tools/hitlabels.py`), in every colour the game uses (the art follows the game's palette),
  with the same proportions as the originals. New: replacement art for any texture
  (`textures` folder, `port/m1/tex.c`).

### Changed
- **The memory card save screen** ("Saving SOULCALIBUR game data...", on the way back to the
  main menu) takes 0.3 s instead of 2.5 s: it runs 8 times as fast, showing every eighth
  frame. The game saves exactly as before.

## 1.0.7 (2026-10-21)

### Fixed
- **No version number and no system text** when the game was started from another folder (a
  shortcut or launcher whose "Start in" folder is not the Voldorium folder): the BIOS font
  (`biosfont.bin`) was looked for in that folder. It is now always looked for next to
  `Voldorium.exe`. The screen resolution was not the cause.

## 1.0.6 (2026-10-21)

### Fixed
- The version number in the main menu's corner was hard to see over the unlocked main menu's
  bright background: it now has a dark outline, readable over any background.

## 1.0.5 (2026-10-21)

### Fixed
- **Builder with the Microsoft Store Python** stopped with "unable to open output file ... No
  such file or directory": that Python keeps what it writes under `AppData` in a private copy the
  compiler cannot see. The builder skips it (it then uses its portable Python) and keeps its build
  files in `work\` inside the folder instead of `AppData`. The game itself is unchanged.

## 1.0.4 (2026-10-21)

### Fixed
- **Music dropped out and jumped in level** (the intro, stage music): streamed music plays from a
  ring buffer in the AICA's "ADPCM long stream" mode, and at each lap the decoder either restored
  an old state or stopped decoding until it caught up, holding one value for a whole lap. It now
  carries on through the loop, as the chip does. The intro's level now follows Flycast's within
  1 dB (it swung by up to 20 dB).

### Added
- Footage recording for videos: `M1_RECORD=file.mp4` (with `M1_FFMPEG` and `M1_RESOLUTION`)
  writes one frame per emulated refresh to ffmpeg, in step with `M1_WAV`; it runs at any speed.

## 1.0.3 (2026-10-20)

### Fixed
- **Arcade mode froze** after a few fights: the KO slow motion waits in a short loop for a flag
  that an interrupt sets, and the translated loop never let interrupts run (they were only taken
  at function calls). Tight loops now check in every 4096 instructions, as on the hardware; an
  arcade run now goes through every stage (`port/tests/arcade.sh`).

### Added
- A frozen game writes a hang report to `m1_log.txt` (what it was running) after 8 seconds
  without a frame, so a freeze can be found from the log.
- **One-click builder**: double-click `Build Voldorium.bat` (or drop your `.gdi` onto it). It
  fetches pinned, SHA-256-checked tools into `toolchain/` (nothing is installed), runs every
  step and opens the finished `Voldorium` folder. No Git Bash, Python install or Flycast checkout
  needed any more; the two Flycast files the build uses are downloaded at a pinned commit.
- `tools/build.py`: every build step in one script (the Git Bash scripts now call it).
- README: step by step build instructions and a Troubleshooting table.

### Changed
- The online build key ignores line endings, so every checkout of the same sources matches.
- Reproducible builds: no time stamps or folder names in the executables (they held the build
  folder's path, and so the user name), so the same version builds byte-identical files on
  every PC.

## 1.0.2 (2026-10-19)

### Added
- **VSync** (on by default; GRAPHICS menu and `[video] vsync`): no more screen tearing. Adaptive
  where the graphics driver supports it, so a late frame (a rollback in an online match) shows at
  once instead of slowing the game. On 60 Hz displays the display's refresh sets the pace (steady
  16.66 ms frames); on faster displays the game keeps 60 frames a second, and G-Sync / FreeSync
  work in full screen.
- The player README explains what VSync does and the recommended settings (on for every
  monitor; off only on a 60 Hz monitor without G-Sync / FreeSync, for the lowest input delay).

## 1.0.1 (2026-10-19)

### Fixed
- **Every main menu mode works.** Some modes stopped with a black screen and "no translated
  function": routines the game only reaches through tables of function pointers or stored
  callbacks had never been translated. A new scanner (`tools/find_entries.py`) found 150 of
  them, and a new test (`port/tests/modes.sh`) runs every main menu entry.
- **Missing text and pictures are back**: the Art Gallery's descriptions, item numbers, points
  and "?" thumbnails, the VS screen's score and DRAW count, the TEAM BATTLE title. The
  renderer's alpha test compared floating point values and dropped fully opaque text; it now
  compares 8-bit values as the Dreamcast does.
- **Colours**: red and blue were swapped in every vertex colour (the VERSUS BATTLE bar was red
  instead of blue, the NEW labels blue instead of red).
- **Online match ending**: when a match is cut off (lost connection, the opponent quits or
  closes the game, or Esc), both players go back to the main menu, with the cursor on ONLINE
  VERSUS and the reason in the help line. Before, both were stuck on a black screen.
- **VS BATTLE** no longer says "A Controller was removed": a second game controller is now
  player 2.
- **L / R triggers** reach the game (they were always released): the gallery's picture viewer
  changes pictures with them. Keyboard Q / W, a controller's triggers or shoulder buttons.
- Changes made in the GRAPHICS menu (resolution, full screen, anti-aliasing) now also apply to
  online matches.
- Building from the repository uses its own copy of GGPO (`third_party/ggpo`).

### Added
- **Smooth text**: menu and HUD text is drawn from upscaled copies of the game's font
  textures, so it keeps its size with smooth edges at high resolutions. `[video] text = sharp`
  in `voldorium.ini` restores the original pixels.
- **Version number** in the window title ("Voldorium ver. 1.0.1") and in the lower right corner
  of the main menu.
- `tools/vmu_import.py` copies a save in Nexus .dci format into the memory card image
  (`vmu_a1.bin`), replacing the game's old save.

### Changed
- The player README explains that the game confirms with A (Z on the keyboard) everywhere
  except the main menu, where Start also works.

## 1.0.0 (2026-10-19)

First version.

- Native Windows port by static recompilation of the game's SH-4 code to C, with a native
  runtime (BIOS, video, sound, controllers, memory card).
- 16:9 widescreen with undistorted HUD, menus and text; full screen at the desktop's
  resolution; a GRAPHICS menu for resolution, full screen and anti-aliasing.
- Online Versus in the main menu: a worldwide lobby with ping, accept / decline, NAT hole
  punching with a relay fallback, and GGPO rollback netcode.
- A built-in virtual memory card; optional 16:9 replacement artwork.
