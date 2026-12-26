Voldorium
=========

A native Windows and Linux engine for the Dreamcast fighting game SoulCalibur (USA). It contains
no game data: it runs your own disc dump. (Linux: read voldorium for Voldorium.exe, sc_game.so for
sc_game.dll, and see the Linux section below.)

Start Voldorium.exe. The first time, it asks for your disc dump (the .gdi file of your own
disc, with its track files next to it); after that it starts straight away.
The game's code is not in Voldorium.exe: it is the game module sc_game.dll, made from your disc
on this PC. When it is missing (a downloaded Voldorium, or after an update) the first start
builds it: it tells you what it downloads (the compiler, two small Flycast files, Python if you
have none, each checked against a fixed SHA-256, into the builder folder), asks, and takes a
minute or two in a window of its own. Never share sc_game.dll: it is the game's code.
Everything else is in the game's own menus. To choose another disc dump, delete the "disc ="
line in voldorium.ini.

Controls: arrow keys = D-pad, Z = A, X = B, A = X, S = Y, Q / W = L / R triggers,
Enter = Start (change them in voldorium.ini, [keys], with SDL key names). Confirm with A (Z,
or the controller's A button): Start (Enter) only works in the main menu; B (X) goes back. A
game controller plays player 1 with the keyboard (left stick or D-pad; triggers or shoulder
buttons for L / R); a second controller is player 2, for VS BATTLE. The shoulder buttons and
triggers can press other buttons or several at once, e.g. A and B together: [pad] in
voldorium.ini (see voldorium.ini below). In the gallery's picture
viewer L / R change pictures (the D-pad moves the picture).

Extra outfits: at character select, Y and B switch between a character's 1P and 2P outfits, A
or X picks, and holding Y while pressing A picks the third outfit. Voldorium adds two: hold Y
and press A on Inferno for his final boss form, and hold Y and press X on Voldo for his original
2P outfit (the one with the bull's head). Fights keep their usual stages.
The game starts full screen at your monitor's resolution. GRAPHICS in the main menu (under
OPTIONS) switches between full screen and a window, sets the resolution the game is drawn at
(native, which also takes your monitor's shape from 4:3 to 16:9, such as 16:10; or a 16:9,
16:10 or 4:3 size up to your monitor's; 4:3 shows the game as framed on the Dreamcast), anti-aliasing (off, 2x, 4x, 8x), VSync (see
below) and the fight HUD (4:3, the default: life bars and names where the original 4:3 game has
them; MIDDLE: halfway out; EDGES: at the sides of the 16:9 screen; only your own screen
changes, also online). MORE SETTINGS, its second page, has loading (ORIGINAL: the disc loads as
fast as the Dreamcast's drive, as on the console; FAST: instantly, so the VS screen before a
fight is cut short; online matches always load at the original speed), backgrounds and text
(see 16:9 pictures below) and the sound volume (100, off, 25, 50, 75). Changes apply at once
and are saved in voldorium.ini; every setting is listed under "voldorium.ini" below. Alt+Enter
or F11: full screen on/off. F12: a screenshot (PNG, in the screenshots folder next to the
game; Xbox Game Bar cannot capture the game's window). EXIT GAME (the last main menu entry)
or Esc: quit (during an online match: leave it and go back to the main
menu; if a match is cut off, both players return there).

VSync
-----
VSync makes the game wait for your monitor to finish showing one picture before it sends the
next, so you never see two half pictures at once (screen tearing: a horizontal line where the
image is split, most visible when the camera moves). The cost is a short wait for the next
screen refresh. Voldorium uses adaptive VSync where the graphics driver offers it: a picture
that is late shows at once instead of waiting a whole refresh, so online matches never slow down.

Recommended: leave VSync ON (the default) on every monitor.
- G-Sync / FreeSync monitor: the game runs at 60 frames a second, below the monitor's maximum,
  so the monitor shows each picture as soon as it is ready. VSync then adds no delay at all and
  only catches the cases where G-Sync / FreeSync is not active. For G-Sync in this game (it
  runs as a borderless full screen window), choose "Enable for windowed and full screen mode"
  in the NVIDIA Control Panel (Set up G-SYNC), or turn on Variable refresh rate in Windows
  (Settings > Display > Graphics). With it working, the monitor's own on-screen display shows
  about 60 Hz while you play.
- 120 Hz and faster monitors without G-Sync / FreeSync: VSync on costs at most one short
  refresh (about 3 ms on average at 180 Hz).
- 60 Hz monitors without G-Sync / FreeSync: VSync on adds about half a frame (around 8 ms) on
  average. Turn it OFF only if you want the lowest possible input delay and do not mind tearing.

Online Versus (same network)
----------------------------
Choose ONLINE VERSUS in the main menu (under VS BATTLE). Other players appear as OPPONENT:
nothing about your PC (not even its name) is shown to them. To show a nickname instead, add
"name = YOURNICK" under [net] in voldorium.ini. The lobby lists every player on
your network who is in the same lobby with the same build of the game. Pick a name to
challenge that player; they choose ACCEPT or DECLINE. The game then restarts both copies
straight into VS BATTLE character select, connected (rollback in fights). No ports to set.
The first time, Windows may ask whether Voldorium may use the network: allow it (private
networks), or the lobby stays empty.
Players on other networks (over the internet) appear in the same list, through the lobby
server: still no ports to set. If your router blocks a direct connection, the match goes
through the server's relay automatically.
Online matches run without your memory card (both players must run exactly the same game), so
both players get everything unlocked from the start, whatever their own saves hold: every
character, stage, costume and extra mode. Nothing from an online match is saved to your card.

Linux
-----
The Linux download works the same way: start "voldorium" (from a file manager or a terminal).
The first start asks for the disc dump with your desktop's file picker (zenity or kdialog; without
either it says where to write the path in voldorium.ini) and builds the game module sc_game.so,
in a terminal window when it finds one: it downloads the Zig compiler (about 50 MB) and the two
Flycast files into the builder folder, and needs Python 3 (python3), which most systems have.
Needs a 64-bit PC with glibc 2.28 or newer (2018 on), SDL2 (libSDL2-2.0.so.0) and OpenGL; desktop
systems have them. Never share sc_game.so: it is the game's code. Online Versus matches Linux and
Windows players of the same version.

Steam Deck
----------
Either version runs on the Deck. Linux (native): copy this folder and your disc dump to the
Deck, start voldorium once in Desktop Mode (the first start builds the game; SteamOS's desktop
comes with Python and kdialog, but this is not yet tested on a real Deck), then Steam > Games > Add a Non-Steam Game to My Library > voldorium. Windows: add
Voldorium.exe the same way, and in its Properties > Compatibility force a recent Proton. Online
Versus works between Deck, Linux and Windows players of the same version. The 1280x800 screen
shows the game in 16:10, filling it. Recommended there: TEXT ORIGINAL and HI-RES PICTURES OFF
(GRAPHICS, MORE SETTINGS; the first start sets them so, see Which hardware).

Memory card
-----------
The game has a memory card (VMU) in controller port A: vmu_a1.bin next to the executable holds
your saves (options, unlocked characters, records). The first start creates it. Online matches
run without a card, so both players start alike. A save of your own from a real card or an
emulator in Nexus .dci format can be copied in with tools/vmu_import.py from the source
repository (python tools/vmu_import.py vmu_a1.bin yoursave.dci; the old card is kept as .bak).

16:9 pictures
-------------
Menus and loading screens whose artwork is 4:3: voldorium.ini [video] backgrounds chooses how
they fill 16:9. stretch (default): the picture is stretched to full width. blur: softly
blurred sides. replace: a 16:9 version replaces the picture where there is one (blurred sides
elsewhere): put <name>.png in the art16x9 folder (names in art16x9/refs.txt, any 16:9 size,
the original picture centred at the same scale).

Text: menu and HUD text is drawn from enlarged copies of the game's font textures, so it keeps
its size at high resolutions: the letters' outlines follow their curves instead of the original
pixels' steps, their colour is enlarged by Anime4K (see High-res pictures), and with
anti-aliasing on, the outlines are antialiased too. GRAPHICS, MORE SETTINGS, TEXT chooses:
HI-RES (that, the default), ORIGINAL (the smooth text of earlier versions: lighter, for slower
graphics; [video] fonts = 0) or SHARP (the original pixels; [video] text = sharp).

High-res pictures: the character select portraits and the menu and loading screen pictures
(backgrounds, the VS screen's portraits) are enlarged in detail on your graphics card by
Anime4K (MIT licence, github.com/bloc97/Anime4K), a small neural network made for drawn art.
A background is enlarged as one picture when it appears (a fraction of a second, once).
GRAPHICS, MORE SETTINGS, HI-RES PICTURES (or [video] portraits = 0) turns it off.

Which hardware: hi-res text and high-res pictures are meant for PCs with a dedicated graphics
card. On integrated graphics (most laptops) and the Steam Deck, each new menu or loading
screen would pause while its pictures are enlarged, so play there with HI-RES PICTURES OFF and
TEXT ORIGINAL (recommended). The first start chooses for you: both off on the Steam Deck, on
integrated graphics and on graphics cards too slow for a short test, on elsewhere. It writes
them into voldorium.ini ([video] portraits and fonts) and never changes them again; the
GRAPHICS menu does, any time.

HD art: the textures folder holds new, high resolution art that the game's textures are drawn
with instead: the HIGH / MID / S-MID / LOW and "!" labels shown at a hit in Practice
(textures/replace.txt lists each piece; delete the folder for the original pictures).

Manual connection (GGPO rollback, any network)
----------------------------------------------
Without the lobby, two players can also connect from a command prompt in this folder, both at
about the same time (the session begins at boot):
  Voldorium.exe --join <other player's address>:7000 --port 7000 --player 1
(the other player uses --player 2 and the first player's address). Each player opens UDP port
7000 in their router / firewall. Menus run in lockstep ("menu_delay" in voldorium.ini sets their
input delay, raise it on long distances); fights use rollback with --delay frames (default 2).

Windows Defender says Trojan
----------------------------
Defender may quarantine Voldorium.exe as a Trojan ("executes commands from an attacker"). It is a
known false positive: each new version is an unsigned program Microsoft has not seen yet, and
its first start runs a script that downloads the compiler and builds a DLL, which Defender's
automatic check takes for a malware loader. If your copy comes from the project's GitHub
Releases (or you built it yourself): Windows Security > Virus & threat protection > Protection
history, open the item, Actions > Allow on device. Reporting it to Microsoft as "Incorrectly
detected" (microsoft.com/wdsi/filesubmission) helps clear it for everyone.

Updates
-------
At the main menu the game asks the lobby server once whether a newer version is out (it sends
only its version number). If one is, the lower right corner reads "ver. 1.1.6 (1.1.7 is out)"
and ONLINE VERSUS and GRAPHICS > MORE SETTINGS have UPDATE TO 1.1.7 (in green), which opens the
download page in your browser.
Nothing is downloaded or installed for you: unpack the new version and copy voldorium.ini and
vmu_a1.bin into it. [game] update_check = 0 turns the check off. Online Versus only matches
players of the same version, and the internet lobby only the newest one: an older version sees
just UPDATE NOW there until you update.

Less flashing, and CPU outfits
------------------------------
Close the game, open voldorium.ini (next to the game) in a text editor, change the line, save and
start the game again. In a voldorium.ini from before 1.2.7 the lines are missing: add them right
below the [video] or [game] heading.
flashing = 0 (under [video]) is for photosensitive players: a steady round timer and main menu
labels, and soul charge fades instead of strobing. Only your own screen, also online. Not every
flash is gone: a small white spark on the weapon still twinkles during a soul charge, and its
switch from red to green is quick.
cpu_outfit = main (under [game]): CPU opponents in Arcade, Survival and Time Attack wear their
main outfit instead of a random one.

voldorium.ini
-------------
The settings file next to the executable; a note above each line says what it does. The ones
marked * are also in the game (GRAPHICS). Edit it while the game is closed.
[game]   disc         your disc dump (.gdi); delete the line to choose another
         font         the Dreamcast system font file (optional)
         loading *    original or fast (see above)
         vmu          the memory card file (default vmu_a1.bin next to the game)
         unlock_all   1: everything unlocked offline: characters (no NEW labels), costumes,
                      stages, extra modes, all Art Gallery pictures, all Mission Battle
                      chapters (saved on your memory card: it stays after setting it back to 0)
         update_check 1: say when a newer version is out (see Updates), 0: never ask
         cpu_outfit   random (as in the original) or main: CPU opponents wear their main
                      outfit (in a mirror match, the 2P one when you wear the main one)
[video]  fullscreen * 1 full screen, 0 a window
         resolution * native (your screen's size and shape), 77%, 67%, 59% or 50% of it (upscaled
                      with AMD FSR 1), or a 16:9, 16:10 or 4:3 size such as 1920x1080
         upscale      fsr (AMD FSR 1, default) or linear: how a smaller picture is enlarged
         window       the window's size when not full screen (default 1280x720)
         msaa *       anti-aliasing: 0, 2, 4 or 8
         backgrounds * stretch, blur, black or replace (see 16:9 pictures)
         hud *        4:3, middle or edges
         text *       smooth or sharp
         fonts *      1 (hi-res smooth text) or 0 (original, lighter); first start: chosen
                      for your graphics card (see Which hardware)
         portraits *  1 (high-res pictures) or 0; first start: as fonts
         vsync *      1 on, 0 off (see VSync)
         flashing     1 as in the original, 0 reduced for photosensitive players (steady round
                      timer and main menu labels, soul charge without strobing)
[audio]  enabled      0: no sound at all
         volume *     percent, 0 to 200
[keys]   up down left right a b x y start l r: keyboard keys, as SDL key names (see Controls)
[pad]    lb rb lt rt  what the controller's shoulder buttons and triggers press: Dreamcast
                      buttons a b x y l r start, joined with + for several (lt = a+b); default L, R
[net]    name         your nickname in the Online Versus lobby
         port         UDP port for online play (default 7000)
         delay        fight input delay in frames online (default 2)
         menu_delay   menu input delay in frames online (default 8; raise it over long distances)
         peer, player the manual connection (see below)
         lobby        your own lobby server as host:port (none: no internet lobby)

m1_log.txt (next to the executable) is the log. During an online session it has a line every
60 frames like "net: frame 1250 checksum 1a2b3c..."; the two players' lines for the same frame
must match. If they do not, keep both logs: that is a desync report.

Files: voldorium.ini (settings), savestate_ranges.tsv (what rollback saves), biosfont.bin
(optional system font). No game data is included.
