#!/usr/bin/env python3
"""Voldorium: internet lobby, NAT hole punching coordinator and relay (UDP).

Lobby, UDP 7100. Every datagram is one line of printable ASCII, at most 200 bytes:
  game -> server  "SCL1 <build> <id> HELLO <rtt ms> <name>"   presence (every 2 s while in ONLINE VERSUS);
                                                          rtt: its last round trip to the server
                  "SCL1 <build> <id> BYE"
                  "SCL1 <build> <id> TO <peer id> <verb> [<arg>]"   lobby message for another player
                                                          (verbs CHAL, ACCEPT, DECLINE, CANCEL, BUSY)
                  "SCL1 <build> <id> PUNCHED <token> <0|1>"   hole punching result
                  "SCL1 <build> <id> VERSION <x.y.z>"   update check, once at the main menu (1.1.6 on)
  server -> game  "SCL1 LIST <id>,<name>,<ip>:<port>,<rtt> ..."  the other players of the same build
                  "SCL1 FROM <peer id> <ip>:<port> <verb> [<arg>]"
                  "SCL1 MATCH <token> <peer ip>:<port>"    after an ACCEPT, to both players: punch now
                  "SCL1 GO <token> DIRECT <peer ip>:<port>" or "SCL1 GO <token> RELAY <relay port>"
                  "SCL1 LATEST <x.y.z>"                   the newest release (answer to VERSION)
The address the server sees for a player is its public (outside the router) address of the game
port; the game uses that same port for punching and for GGPO.

Relay, UDP 7101. A player registers with "SCR1 <token> <id>" from its game port; once both
players of a match have registered, any other datagram from one is forwarded to the other.
Nothing else is forwarded: unknown senders are dropped.

Latest release only. The newest release comes from SC_LATEST (x.y.z), else from GitHub's
releases API, asked hourly. 1.1.6 and later ask for it themselves (VERSION) and say so in their
menus. An official build older than the newest release (its version in OFFICIAL_BUILDS; a test
build x.y.z-testN counts as x.y.z) is no longer served: its player list holds one made-up entry,
UPDATE NOW (old games show names of up to 12 letters there, as "Challenge UPDATE NOW."), a
challenge to it is declined, and it is never listed, matched or relayed. A build newer than the
newest release (the next one, deployed before it is published) and SC_EXTRA_BUILDS are served.

Official releases only. The lobby serves only the builds of official Voldorium releases
(OFFICIAL_BUILDS, the build keys of the release tags; add each new release's key before deploying
it). Any other build (a fork, a changed or development build) gets a player list with one made-up
entry, NOT OFFICIAL, and nothing else: it is never listed, matched or relayed. Forks run their own
lobby (this file). SC_EXTRA_BUILDS (comma separated keys) admits test builds; SC_OFFICIAL_ONLY=0
turns the check off (local tests).

Usage counts. Once an hour (so far today) and at the end of each UTC day the log gets a "stats"
line: game starts (update checks, 1.1.6 on) and Online Versus players, each as different players
per version, lobby visits, and matches (direct or relay). A player is counted by a hash of its
address with a salt made at random each day and never written down, so the counts cannot be
traced back to an address, nor linked from one day to the next. A restart starts the counts again
(the line says from when).

Privacy: the log holds ids, match tokens and counts only, no names or addresses; VERSION is not
logged one by one.
Protections: printable ASCII and length checks on every lobby datagram, a token bucket per
source address, caps on players, matches and relays, relay rate and size limits, idle expiry.
The server keeps no files and runs nothing it receives. Standard library only (Python 3.6+).
"""
import hashlib
import os
import re
import secrets
import selectors
import signal
import socket
import sys
import threading
import time
import json
import urllib.request

LOBBY_PORT = int(os.environ.get('SC_LOBBY_PORT', '7100'))
RELAY_PORT = LOBBY_PORT + 1
MAX_PLAYERS = 500
MAX_LIST = 12                 # players per LIST reply (one datagram)
PLAYER_TIMEOUT = 8.0          # seconds without HELLO
MATCH_TIMEOUT = 15.0          # punch phase
MAX_MATCHES = 200
RELAY_IDLE = 60.0             # seconds without traffic
RELAY_MAX_AGE = 4 * 3600.0
MAX_RELAYS = 100
RELAY_PPS = 400               # packets per second per relay (GGPO sends far fewer)
RELAY_BPS = 200_000           # bytes per second per relay
RELAY_MAX_PACKET = 1400
RATE = 30.0                   # lobby datagrams per second per source address
BURST = 60.0

TOKEN_RE = re.compile(r'^[0-9a-f]{16}$')
ID_RE = re.compile(r'^[0-9a-f]{8}$')
BUILD_RE = re.compile(r'^[0-9A-Za-z]{1,16}$')
NAME_RE = re.compile(r'^[A-Z0-9 -]{1,12}$')
VERBS = {'CHAL', 'ACCEPT', 'DECLINE', 'CANCEL', 'BUSY'}
VERSION_RE = re.compile(r'^\d{1,3}\.\d{1,3}\.\d{1,3}$')
RELEASES_URL = 'https://api.github.com/repos/enrique363/voldorium/releases/latest'
LATEST_EVERY = 3600.0         # seconds between GitHub checks
# the build keys (tools/build.py build_id) of the releases before the update check: they never
# send VERSION, so the lobby tells them about a newer release with made-up list entries
RELEASE_BUILDS = {
    '5e26c1503049': '1.0.3', '97ea52148da4': '1.0.4', '02c0216fdf90': '1.0.5', 'c49a332fb17b': '1.0.6',
    'a3d65679a990': '1.0.7', '02ceb75017de': '1.0.8', 'bae0bd2248a9': '1.0.9', '3f3f241f32e3': '1.0.10',
    '065ec8255871': '1.1.0', '1804a88d98fa': '1.1.1', '86790e5f87d4': '1.1.2', 'ba6994650b69': '1.1.3',
    'b618f58aec4d': '1.1.4', 'c8671adb8ad2': '1.1.5',
}
# the build keys of every official release (the build prints "built Voldorium.exe (build <key>)"); the
# lobby turns every other build away. Add the new key here with each release.
OFFICIAL_BUILDS = dict(RELEASE_BUILDS, **{
    '844cfcab6845': '1.1.6', '3e0058c9ac40': '1.1.7', '0f1bdea7c2d9': '1.1.8', 'c68706da5c48': '1.1.9',
    '5e2ff59437e9': '1.1.10', 'cff407790e55': '1.2.0', 'c308016b454b': '1.2.1',
    '60887bc482e2': '1.2.2-test1', '4bd03f68dc78': '1.2.2-test2', '383f470134f4': '1.2.2-test3',
    '03fd933cfb64': '1.2.2-test4', 'bdf8c6a00ad7': '1.2.2-test5', '500ac7683a92': '1.2.2-test6',
    '92c7333cd258': '1.2.2', '3eed11f9c084': '1.2.3', '91c8137ac6d2': '1.2.4', '7e1fdadb473f': '1.2.5',
    'dec418cce7d7': '1.2.6', '4e1df30eb0c9': '1.2.7',
})
OFFICIAL_ONLY = os.environ.get('SC_OFFICIAL_ONLY', '1') != '0'
EXTRA_BUILDS = {b for b in os.environ.get('SC_EXTRA_BUILDS', '').split(',') if BUILD_RE.match(b)}
NOTICE = [('fffffff0', 'UPDATE_NOW')]   # ids and names (_ = space; 12 letters at most)
UNOFFICIAL = ('fffffff1', 'NOT_OFFICIAL')
NOTICE_IDS = {i for i, _ in NOTICE} | {UNOFFICIAL[0]}


def official(build):
    return not OFFICIAL_ONLY or build in OFFICIAL_BUILDS or build in EXTRA_BUILDS


def vtuple(v):
    return tuple(int(x) for x in v.split('.'))


def log(*a):
    print(time.strftime('%Y-%m-%d %H:%M:%S'), *a, flush=True)


def addr_str(a):
    return '%s:%d' % a


class Bucket:
    __slots__ = ('tokens', 'last')

    def __init__(self):
        self.tokens = BURST
        self.last = time.monotonic()

    def take(self):
        now = time.monotonic()
        self.tokens = min(BURST, self.tokens + (now - self.last) * RATE)
        self.last = now
        if self.tokens < 1:
            return False
        self.tokens -= 1
        return True


class Player:
    __slots__ = ('id', 'build', 'name', 'addr', 'seen', 'rtt')

    def __init__(self, pid, build, name, addr):
        self.id, self.build, self.name, self.addr, self.seen = pid, build, name, addr, time.monotonic()
        self.rtt = 0


class Match:
    __slots__ = ('token', 'a', 'b', 'addr', 'result', 'created', 'done')

    def __init__(self, token, a, b):
        self.token, self.a, self.b = token, a, b          # player ids, a = challenger
        self.addr = {}                                    # id -> public address at match time
        self.result = {}                                  # id -> punched 0/1
        self.created = time.monotonic()
        self.done = False


class Relay:
    __slots__ = ('token', 'ids', 'addrs', 'last', 'created', 'window', 'pkts', 'bytes')

    def __init__(self, token, ids):
        self.token, self.ids = token, ids
        self.addrs = {}                                   # id -> address registered on the relay port
        self.last = self.created = time.monotonic()
        self.window, self.pkts, self.bytes = int(self.created), 0, 0


class Stats:
    """Today's usage counts (UTC): different players per version (salted address hashes, the salt
    new each day and kept in memory only), lobby visits and matches."""
    MAX = 100000                  # players remembered per day and kind

    def __init__(self):
        self.start(time.gmtime())

    def start(self, t):
        self.day, self.since = time.strftime('%Y-%m-%d', t), time.strftime('%H:%M', t)
        self.salt = secrets.token_bytes(16)
        self.starts = {}          # version -> player hashes: game starts (update checks)
        self.lobby = {}           # version -> player hashes: Online Versus
        self.visits = self.matches = self.direct = self.relay = 0

    def add(self, kind, version, addr):
        h = hashlib.sha256(self.salt + addr[0].encode('ascii')).digest()[:8]
        seen = kind.setdefault(version, set())
        if len(seen) < self.MAX:
            seen.add(h)

    @staticmethod
    def per_version(kind):
        if not kind:
            return '0 players'
        def order(v):
            return (0, vtuple(v)) if VERSION_RE.match(v) else (1, ())
        everyone = set().union(*kind.values())
        return '%d players (%s)' % (len(everyone), ', '.join('%s %d' % (v, len(kind[v])) for v in sorted(kind, key=order)))

    def report(self, when):
        log('stats %s %s from %s UTC: game starts %s; online versus %s, %d visits; '
            'matches %d (direct %d, relay %d)' % (self.day, when, self.since, self.per_version(self.starts),
                                                  self.per_version(self.lobby), self.visits, self.matches,
                                                  self.direct, self.relay))

    def tick(self):
        """Each second: the day's line at midnight UTC, the running one on the hour."""
        t = time.gmtime()
        if time.strftime('%Y-%m-%d', t) != self.day:
            self.report('day')
            self.start(t)
        elif t.tm_min == 0 and t.tm_sec == 0:
            self.report('so far')


class Server:
    def __init__(self):
        self.lobby = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.lobby.bind(('0.0.0.0', LOBBY_PORT))
        self.lobby.setblocking(False)
        self.relay = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.relay.bind(('0.0.0.0', RELAY_PORT))
        self.relay.setblocking(False)
        self.players = {}        # id -> Player
        self.buckets = {}        # ip -> Bucket
        self.matches = {}        # token -> Match
        self.relays = {}         # token -> Relay
        self.relay_by_addr = {}  # address -> Relay
        self.sel = selectors.DefaultSelector()
        self.sel.register(self.lobby, selectors.EVENT_READ, self.on_lobby)
        self.sel.register(self.relay, selectors.EVENT_READ, self.on_relay)
        self.last_sweep = time.monotonic()
        self.latest = ''         # the newest release, x.y.z ('' unknown)
        self.stats = Stats()
        self.build_version = {}  # build key -> version, from VERSION (1.1.6 on)
        fixed = os.environ.get('SC_LATEST', '')
        if VERSION_RE.match(fixed):
            self.latest = fixed
        else:
            threading.Thread(target=self.ask_github, daemon=True).start()
        log('lobby on UDP %d, relay on UDP %d' % (LOBBY_PORT, RELAY_PORT))

    def ask_github(self):
        """The newest release's tag (vX.Y.Z) from GitHub, every LATEST_EVERY seconds."""
        while True:
            try:
                req = urllib.request.Request(RELEASES_URL, headers={'User-Agent': 'voldorium-lobby',
                                                                    'Accept': 'application/vnd.github+json'})
                with urllib.request.urlopen(req, timeout=15) as r:
                    tag = str(json.loads(r.read(65536).decode('utf-8')).get('tag_name', ''))
                v = tag[1:] if tag.startswith('v') else tag
                if VERSION_RE.match(v) and v != self.latest:
                    self.latest = v
                    log('latest release %s' % v)
            except Exception as e:      # offline, rate limited: keep the last answer
                log('release check failed: %s' % type(e).__name__)
            time.sleep(LATEST_EVERY)

    def outdated(self, build):
        """An official build older than the newest release (unknown newest: none is)."""
        old, latest = OFFICIAL_BUILDS.get(build), self.latest
        return bool(old and latest) and vtuple(old.split('-')[0]) < vtuple(latest)

    # ---- lobby ----
    def send(self, addr, text):
        try:
            self.lobby.sendto(text.encode('ascii'), addr)
        except OSError:
            pass

    def on_lobby(self):
        for _ in range(256):
            try:
                data, addr = self.lobby.recvfrom(512)
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                return
            b = self.buckets.get(addr[0])
            if b is None:
                if len(self.buckets) > 20000:
                    continue
                b = self.buckets[addr[0]] = Bucket()
            if not b.take() or len(data) > 200:
                continue
            try:
                text = data.decode('ascii')
            except UnicodeDecodeError:
                continue
            if not text.isprintable():
                continue
            self.handle(text.split(' '), addr)

    def handle(self, w, addr):
        if len(w) < 4 or w[0] != 'SCL1' or not BUILD_RE.match(w[1]) or not ID_RE.match(w[2]):
            return
        build, pid, verb = w[1], w[2], w[3]
        if verb == 'VERSION':
            if len(w) == 5 and VERSION_RE.match(w[4]):
                if self.latest:
                    self.send(addr, 'SCL1 LATEST %s' % self.latest)
                if build in self.build_version or len(self.build_version) < 1000:
                    self.build_version[build] = w[4]
                self.stats.add(self.stats.starts, w[4], addr)
            return
        if not official(build):
            # a fork or changed build: only the NOT OFFICIAL entry, and a challenge to it declined
            if verb == 'HELLO':
                self.send(addr, 'SCL1 LIST %s,%s,0.0.0.0:1,-1' % UNOFFICIAL)
                self.stats.add(self.stats.lobby, 'unofficial', addr)
            elif verb == 'TO' and len(w) >= 6 and w[4] == UNOFFICIAL[0] and w[5] == 'CHAL':
                self.send(addr, 'SCL1 FROM %s 0.0.0.0:1 DECLINE' % UNOFFICIAL[0])
            return
        if self.outdated(build):
            # an older release: only the UPDATE NOW entry, and a challenge to it declined
            if verb == 'HELLO':
                self.send(addr, 'SCL1 LIST ' + ' '.join('%s,%s,0.0.0.0:1,-1' % n for n in NOTICE))
                self.stats.add(self.stats.lobby, self.version_of(build), addr)
            elif verb == 'TO' and len(w) >= 6 and w[4] in NOTICE_IDS and w[5] == 'CHAL':
                self.send(addr, 'SCL1 FROM %s 0.0.0.0:1 DECLINE' % w[4])
            if self.players.pop(pid, None) is not None:
                log('leave %s (outdated)' % pid)   # in the lobby when a newer release came out
            return
        p = self.players.get(pid)
        if p is not None and (p.addr != addr or p.build != build):
            if verb != 'HELLO':
                return            # only the registered address may speak for an id
        if verb == 'HELLO':
            rtt = 0
            if len(w) > 5 and w[4].isdigit() and len(w[4]) <= 4:
                rtt, w = int(w[4]), w[:4] + w[5:]
            name = ' '.join(w[4:])[:12]
            if not NAME_RE.match(name):
                return
            if p is None:
                if len(self.players) >= MAX_PLAYERS:
                    return
                p = self.players[pid] = Player(pid, build, name, addr)
                log('join %s' % pid)    # no names or addresses in the log
                self.stats.visits += 1
                self.stats.add(self.stats.lobby, self.version_of(build), addr)
            p.name, p.addr, p.build, p.seen, p.rtt = name, addr, build, time.monotonic(), rtt
            self.send_list(p)
        elif verb == 'BYE' and p is not None:
            del self.players[pid]
            log('leave %s' % pid)
        elif verb == 'TO' and p is not None and len(w) >= 6:
            target, msg = w[4], w[5]
            arg = ' '.join(w[6:])[:12]
            if target in NOTICE_IDS and msg == 'CHAL' and self.outdated(p.build):
                self.send(p.addr, 'SCL1 FROM %s 0.0.0.0:1 DECLINE' % target)
                return
            t = self.players.get(target)
            if not ID_RE.match(target) or msg not in VERBS or t is None or t.build != p.build or target == pid:
                return
            if arg and not NAME_RE.match(arg):
                return
            p.seen = time.monotonic()
            self.send(t.addr, 'SCL1 FROM %s %s %s%s' % (pid, addr_str(p.addr), msg, ' ' + arg if arg else ''))
            if msg == 'ACCEPT':
                self.start_match(challenger=t, accepter=p)
        elif verb == 'PUNCHED' and p is not None and len(w) == 6 and TOKEN_RE.match(w[4]) and w[5] in ('0', '1'):
            m = self.matches.get(w[4])
            if m is not None and pid in (m.a, m.b) and not m.done:
                m.result[pid] = w[5] == '1'
                if len(m.result) == 2:
                    self.finish_match(m)

    def version_of(self, build):
        return OFFICIAL_BUILDS.get(build) or self.build_version.get(build) or 'other'

    def send_list(self, p):
        others = [o for o in self.players.values() if o.build == p.build and o.id != p.id]
        others.sort(key=lambda o: o.seen, reverse=True)
        items = ['%s,%s,%s,%d' % (o.id, o.name.replace(' ', '_'), addr_str(o.addr), o.rtt) for o in others[:MAX_LIST]]
        if self.outdated(p.build):
            items = ['%s,%s,0.0.0.0:1,-1' % n for n in NOTICE] + items[:MAX_LIST - len(NOTICE)]
        self.send(p.addr, 'SCL1 LIST ' + ' '.join(items))

    def start_match(self, challenger, accepter):
        if len(self.matches) >= MAX_MATCHES:
            return
        token = secrets.token_hex(8)
        m = Match(token, challenger.id, accepter.id)
        m.addr = {challenger.id: challenger.addr, accepter.id: accepter.addr}
        self.matches[token] = m
        self.send(challenger.addr, 'SCL1 MATCH %s %s' % (token, addr_str(accepter.addr)))
        self.send(accepter.addr, 'SCL1 MATCH %s %s' % (token, addr_str(challenger.addr)))
        log('match %s %s vs %s' % (token, challenger.id, accepter.id))
        self.stats.matches += 1

    def finish_match(self, m):
        m.done = True
        a, b = m.addr[m.a], m.addr[m.b]
        if m.result.get(m.a) and m.result.get(m.b):
            self.send(a, 'SCL1 GO %s DIRECT %s' % (m.token, addr_str(b)))
            self.send(b, 'SCL1 GO %s DIRECT %s' % (m.token, addr_str(a)))
            log('match %s direct' % m.token)
            self.stats.direct += 1
        else:
            if len(self.relays) >= MAX_RELAYS:
                log('match %s: relay full' % m.token)
                return
            self.relays[m.token] = Relay(m.token, (m.a, m.b))
            for x in (a, b):
                self.send(x, 'SCL1 GO %s RELAY %d' % (m.token, RELAY_PORT))
            log('match %s relay' % m.token)
            self.stats.relay += 1

    # ---- relay ----
    def on_relay(self):
        for _ in range(512):
            try:
                data, addr = self.relay.recvfrom(2048)
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                return
            r = self.relay_by_addr.get(addr)
            if r is None:
                self.register(data, addr)
                continue
            now = time.monotonic()
            if int(now) != r.window:
                r.window, r.pkts, r.bytes = int(now), 0, 0
            r.pkts += 1
            r.bytes += len(data)
            if r.pkts > RELAY_PPS or r.bytes > RELAY_BPS or len(data) > RELAY_MAX_PACKET:
                continue
            if data.startswith(b'SCR1 '):
                continue          # repeated registration
            other = [x for i, x in r.addrs.items() if x != addr]
            if other:
                r.last = now
                try:
                    self.relay.sendto(data, other[0])
                except OSError:
                    pass

    def register(self, data, addr):
        if len(data) > 64 or not data.startswith(b'SCR1 '):
            return
        try:
            w = data.decode('ascii').split(' ')
        except UnicodeDecodeError:
            return
        if len(w) != 3 or not TOKEN_RE.match(w[1]) or not ID_RE.match(w[2]):
            return
        r = self.relays.get(w[1])
        if r is None or w[2] not in r.ids or w[2] in r.addrs:
            return
        r.addrs[w[2]] = addr
        self.relay_by_addr[addr] = r
        r.last = time.monotonic()
        log('relay %s: %s registered' % (r.token, w[2]))

    # ---- housekeeping ----
    def sweep(self):
        self.stats.tick()
        now = time.monotonic()
        for pid in [k for k, p in self.players.items() if now - p.seen > PLAYER_TIMEOUT]:
            del self.players[pid]
        for t in [k for k, m in self.matches.items() if now - m.created > MATCH_TIMEOUT]:
            m = self.matches.pop(t)
            if not m.done:
                log('match %s timed out (%d reports)' % (t, len(m.result)))
                if m.result:
                    self.finish_match(m)     # one side reported: the other gets relay too
        for t in [k for k, r in self.relays.items()
                  if now - r.last > RELAY_IDLE or now - r.created > RELAY_MAX_AGE]:
            r = self.relays.pop(t)
            for a in r.addrs.values():
                self.relay_by_addr.pop(a, None)
            log('relay %s closed' % t)
        if len(self.buckets) > 5000:
            self.buckets = {ip: b for ip, b in self.buckets.items() if now - b.last < 60}

    def run(self):
        while True:
            for key, _ in self.sel.select(timeout=1.0):
                key.data()
            if time.monotonic() - self.last_sweep >= 1.0:
                self.last_sweep = time.monotonic()
                self.sweep()


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))    # systemd stop or restart: the counts first
    server = Server()
    try:
        server.run()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        server.stats.report('until stop')
