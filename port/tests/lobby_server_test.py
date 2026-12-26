"""Exercises the lobby server (lobby/sc_lobby.py) with two fake players over UDP.

Usage: python -I tests/lobby_server_test.py [host [port]]   (default: starts a local server on
port 7200 and tests that; with a host, tests that server). Checks: both players list each other,
a challenge reaches the other side, ACCEPT starts a match, failed punching gives a relay, and the
relay forwards between the two registered addresses only; malformed input is ignored; a build
that is not an official release only gets the NOT OFFICIAL entry, and an official release older than
the newest one (1.2.5 here; the local server is told the newest is 1.2.6) only gets UPDATE NOW. The
fake players use build "test", which the local server admits with SC_EXTRA_BUILDS; a remote server
must admit it too.
"""
import os
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def sock():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(('0.0.0.0', 0))
    s.settimeout(3)
    return s


def expect(s, prefix):
    end = time.time() + 5
    while time.time() < end:
        try:
            data, _ = s.recvfrom(2048)
        except socket.timeout:
            break
        if data.decode('ascii', 'replace').startswith(prefix):
            return data.decode('ascii', 'replace')
    raise SystemExit('FAIL: no "%s"' % prefix)


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else None
    port = int(sys.argv[2]) if len(sys.argv) > 2 else (7100 if host else 7200)
    server = None
    if not host:
        env = dict(os.environ, SC_LOBBY_PORT=str(port), SC_EXTRA_BUILDS='test', SC_LATEST='1.2.6')
        server = subprocess.Popen([sys.executable, '-I', os.path.join(HERE, '..', 'lobby', 'sc_lobby.py')], env=env)
        time.sleep(1)
        host = '127.0.0.1'
    lobby, relay = (host, port), (host, port + 1)
    a, b = sock(), sock()
    try:
        a.sendto(b'garbage \x00\xff', lobby)
        a.sendto(b'SCL1 test aaaaaaaa HELLO 25 ALICE', lobby)
        b.sendto(b'SCL1 test bbbbbbbb HELLO 40 BOB', lobby)
        expect(b, 'SCL1 LIST aaaaaaaa,ALICE,')
        a.sendto(b'SCL1 test aaaaaaaa HELLO 25 ALICE', lobby)
        print('list ok:', expect(a, 'SCL1 LIST bbbbbbbb,BOB,'))
        f = sock()                     # a fork's build: never listed, only NOT OFFICIAL
        f.sendto(b'SCL1 forkbuild1 cccccccc HELLO 30 FORK', lobby)
        lst = expect(f, 'SCL1 LIST ')
        assert lst == 'SCL1 LIST fffffff1,NOT_OFFICIAL,0.0.0.0:1,-1', lst
        f.sendto(b'SCL1 forkbuild1 cccccccc TO fffffff1 CHAL FORK', lobby)
        expect(f, 'SCL1 FROM fffffff1 0.0.0.0:1 DECLINE')
        f.sendto(b'SCL1 forkbuild1 cccccccc TO aaaaaaaa CHAL FORK', lobby)
        a.sendto(b'SCL1 test aaaaaaaa HELLO 25 ALICE', lobby)
        lst = expect(a, 'SCL1 LIST ')
        assert 'cccccccc' not in lst and 'FORK' not in lst, lst
        print('unofficial build turned away ok')
        if server:                     # two players on 1.2.5 (outdated): never listed or matched
            o1, o2 = sock(), sock()
            o2.sendto(b'SCL1 7e1fdadb473f dddddddd HELLO 30 OLDTWO', lobby)
            o1.sendto(b'SCL1 7e1fdadb473f eeeeeeee HELLO 30 OLDONE', lobby)
            lst = expect(o1, 'SCL1 LIST ')
            assert lst == 'SCL1 LIST fffffff0,UPDATE_NOW,0.0.0.0:1,-1', lst
            o1.sendto(b'SCL1 7e1fdadb473f eeeeeeee TO fffffff0 CHAL OLDONE', lobby)
            expect(o1, 'SCL1 FROM fffffff0 0.0.0.0:1 DECLINE')
            o1.sendto(b'SCL1 7e1fdadb473f eeeeeeee TO dddddddd CHAL OLDONE', lobby)
            o2.settimeout(1)
            try:
                data, _ = o2.recvfrom(2048)
                assert not data.startswith(b'SCL1 FROM eeeeeeee'), data
            except socket.timeout:
                pass
            o2.settimeout(3)
            o2.sendto(b'SCL1 7e1fdadb473f dddddddd HELLO 30 OLDTWO', lobby)
            lst = expect(o2, 'SCL1 LIST ')
            assert 'eeeeeeee' not in lst, lst
            print('outdated release turned away ok')
        a.sendto(b'SCL1 test aaaaaaaa TO bbbbbbbb CHAL ALICE', lobby)
        print('challenge ok:', expect(b, 'SCL1 FROM aaaaaaaa'))
        b.sendto(b'SCL1 test bbbbbbbb TO aaaaaaaa ACCEPT', lobby)
        expect(a, 'SCL1 FROM bbbbbbbb')
        token = expect(a, 'SCL1 MATCH').split()[2]
        expect(b, 'SCL1 MATCH ' + token)
        print('match ok:', token)
        for s, pid in ((a, 'aaaaaaaa'), (b, 'bbbbbbbb')):
            s.sendto(('SCL1 test %s PUNCHED %s 0' % (pid, token)).encode(), lobby)
        go = expect(a, 'SCL1 GO')
        expect(b, 'SCL1 GO')
        assert go.split()[3] == 'RELAY', go
        print('relay chosen ok')
        a.sendto(('SCR1 %s aaaaaaaa' % token).encode(), relay)
        b.sendto(('SCR1 %s bbbbbbbb' % token).encode(), relay)
        time.sleep(0.3)
        a.sendto(b'ggpo-from-a', relay)
        data, _ = b.recvfrom(2048)
        assert data == b'ggpo-from-a', data
        b.sendto(b'ggpo-from-b', relay)
        data, _ = a.recvfrom(2048)
        assert data == b'ggpo-from-b', data
        print('relay forwards ok')
        c = sock()                     # a stranger cannot inject into the relay
        c.sendto(b'evil', relay)
        b.settimeout(1)
        try:
            data, _ = b.recvfrom(2048)
            raise SystemExit('FAIL: stranger got through: %r' % data)
        except socket.timeout:
            print('stranger dropped ok')
        print('PASS')
    finally:
        if server:
            server.terminate()


if __name__ == '__main__':
    main()
