"""Dump what SLAN_2 receives when SLAN_1 sends known bytes (and reverse)."""

import socket
import time

A = ("192.168.1.140", 4001)
B = ("192.168.1.123", 4001)


def conn(addr):
    s = socket.create_connection(addr, timeout=3)
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    return s


def drain(s, wait=0.5):
    s.settimeout(wait)
    got = b""
    try:
        while True:
            d = s.recv(65536)
            if not d:
                break
            got += d
    except socket.timeout:
        pass
    return got


a, b = conn(A), conn(B)
print("stale A:", drain(a).hex(" "), "| stale B:", drain(b).hex(" "))
tests = [
    b"\x00",
    b"\xff",
    b"\x55",
    b"\xaa",
    b"\x01",
    b"\x80",
    b"A",
    b"HELLO",
    bytes(range(16)),
]
for src, dst, name in ((a, b, "1->2"), (b, a, "2->1")):
    for t in tests:
        drain(src, 0.1)
        drain(dst, 0.1)
        src.sendall(t)
        time.sleep(0.3)
        got = drain(dst, 0.3)
        print(f"{name} sent {t.hex(' '):<48} got {got.hex(' ')}")
a.close()
b.close()
