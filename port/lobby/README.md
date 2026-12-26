# Voldorium internet lobby server

`sc_lobby.py` is the lobby, NAT hole punching coordinator and relay for ONLINE VERSUS
(protocol at the top of the file; the game side is `m1/online.c`). Python 3 standard library only.

## Where it runs

| | |
| --- | --- |
| Host | Oracle Cloud Always Free, Canada Southeast (Montreal), `instance-20261018-1855`, VM.Standard.E2.1.Micro (1 GB), Oracle Linux 9 |
| Address | `147.15.149.200` (the game's built-in default, `LOBBY_SERVER` in `m1/online.c`; `[net] lobby = host:port` in `voldorium.ini` overrides it) |
| Ports | UDP 7100 lobby, UDP 7101 relay (Oracle security list "Default Security List for sc-lobby-net" and firewalld) |
| Login | SSH with a key only (no passwords, no root login); the user, host and key file are kept out of the repository, in `local.env` (`SC_LOBBY_HOST`, `SC_LOBBY_KEY`) |
| Service | `sc-lobby.service` (systemd), user `sclobby` (no shell, no home), files in `/opt/sc-lobby` |

## Update notice

The server answers the game's update check (`VERSION`, 1.1.6 on) with the newest release
(`LATEST`). It learns that release from GitHub's releases API (`api.github.com`, outbound HTTPS,
once an hour), so the update notice needs no change per release (the build key does, see
below). `SC_LATEST=x.y.z` in the service's environment fixes the answer instead.

## Newest release only

An official build older than the newest release (its version in `OFFICIAL_BUILDS`; a test build
`x.y.z-testN` counts as `x.y.z`) is no longer served: its player list holds one made-up entry,
UPDATE NOW (old versions can only show a name of up to 12 letters, as "Challenge UPDATE NOW."), a
challenge to it is declined, and it is never listed, matched or relayed. A player already in the
lobby is dropped at its next message once the newer release is known (within an hour of
publishing, from GitHub). A build newer than the newest release is served, so the next release
can be deployed and tested before it is published; so are `SC_EXTRA_BUILDS`. Matches already
running are not cut. Local network and manual (`[net] peer`) connections don't use the lobby.

## Official releases only

The lobby serves only official Voldorium releases: their build keys are listed in
`OFFICIAL_BUILDS` at the top of `sc_lobby.py`. Any other build (a fork, a changed or development
build) sees one made-up entry, NOT OFFICIAL, and nobody else; it is never listed, matched or
relayed, and a challenge to the entry is declined. Forks run their own lobby with this file.

**Each release:** add its key (the build prints it as "built Voldorium.exe (build <key>)") to
`OFFICIAL_BUILDS` and deploy the server (`deploy.sh`) before publishing, or the new release's
players are turned away. `SC_EXTRA_BUILDS=key1,key2` in the service's environment admits test
builds; local test lobbies run with `SC_OFFICIAL_ONLY=0`.

## Usage counts

The log gets a `stats` line every hour (today so far) and at the end of each UTC day:

```
stats 2026-11-09 day from 15:00 UTC: game starts 12 players (1.1.6 3, 1.1.7 9); online versus
5 players (1.1.5 1, 1.1.7 4), 9 visits; matches 3 (direct 2, relay 1)
```

- **game starts**: different players who reached the main menu (the update check, 1.1.6 on; not
  with `update_check = 0`), per version.
- **online versus**: different players who opened ONLINE VERSUS, per version (`other`: a build
  that is no release), and **visits**, every opening.
- **matches**: matches set up, and how they connected.

A player is a hash of its address with a salt made at random each day and kept in memory only:
nothing in the log leads back to an address, and a player can't be followed from one day to the
next. Players behind the same router count as one. A restart starts the counts again (the
line says from when, and a last `until stop` line holds the counts before it).

On the server: `journalctl -u sc-lobby | grep stats`.

## Install or update

From `sc/port` on the PC (Git Bash):

```bash
bash lobby/deploy.sh
```

It copies `sc_lobby.py` and `sc-lobby.service` to the server, installs them and restarts the
service. Logs: `journalctl -u sc-lobby -n 50` on the server.

## Tests

- `python -I tests/lobby_server_test.py`: a local server and two fake players (list, challenge,
  match, relay, a stranger dropped). With a host: `python -I tests/lobby_server_test.py 147.15.149.200`
  tests the real server.
- `bash tests/lobby_inet.sh direct|relay`: two game copies meet through a local server, punch (or
  are forced onto the relay) and play; checksums must match.
