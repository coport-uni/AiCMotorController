"""sLAN/all x2 RS-485 link test over TCP_Server sockets.

Path: PC -TCP-> SLAN_A -RS485-> SLAN_B -TCP-> PC (and reverse).
Sends data only; does not change device settings.

Usage: python slan_rs485_link_test.py [SLAN_1_IP] [SLAN_2_IP] [--port 4001]
"""

import argparse
import socket
import statistics
import sys
import time

DEFAULT_SLAN_1_IP = "192.168.1.140"
DEFAULT_SLAN_2_IP = "192.168.1.123"
DEFAULT_PORT = 4001
BAUD = 115200

A = (DEFAULT_SLAN_1_IP, DEFAULT_PORT)  # SLAN_1, replaced by parse_args()
B = (DEFAULT_SLAN_2_IP, DEFAULT_PORT)  # SLAN_2, replaced by parse_args()


def parse_args():
    p = argparse.ArgumentParser(
        description="Check two sLAN_all adapters talk over RS-485."
    )
    p.add_argument("slan_1_ip", nargs="?", default=DEFAULT_SLAN_1_IP)
    p.add_argument("slan_2_ip", nargs="?", default=DEFAULT_SLAN_2_IP)
    p.add_argument("--port", type=int, default=DEFAULT_PORT)
    return p.parse_args()


def connect(addr):
    s = socket.create_connection(addr, timeout=3)
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    return s


def drain(s, wait=0.2):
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


def recv_n(s, n, timeout):
    end = time.perf_counter() + timeout
    buf = b""
    while len(buf) < n:
        left = end - time.perf_counter()
        if left <= 0:
            break
        s.settimeout(left)
        try:
            d = s.recv(n - len(buf))
        except socket.timeout:
            break
        if not d:
            break
        buf += d
    return buf


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return bytes([crc & 0xFF, crc >> 8])


def result(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    return ok


def one_way(src, dst, payload, name):
    drain(src)
    drain(dst)
    src.sendall(payload)
    wire = len(payload) * 10 / BAUD
    got = recv_n(dst, len(payload), timeout=1.0 + wire * 3)
    echo = drain(src, 0.3)
    ok = got == payload
    detail = f"sent={len(payload)}B recv={len(got)}B"
    if not ok and got:
        mism = next((i for i, (x, y) in enumerate(zip(got, payload)) if x != y), None)
        detail += f" first_mismatch={mism}"
    r1 = result(name, ok, detail)
    r2 = result(
        name + " / no echo back to sender",
        echo == b"",
        f"echo={len(echo)}B {echo[:16].hex(' ') if echo else ''}",
    )
    return r1 and r2


def main():
    global A, B
    args = parse_args()
    A = (args.slan_1_ip, args.port)
    B = (args.slan_2_ip, args.port)
    try:
        a = connect(A)
    except OSError as e:
        print("[FAIL] TCP connect SLAN_1", A, e)
        return 1
    try:
        b = connect(B)
    except OSError as e:
        print("[FAIL] TCP connect SLAN_2", B, e)
        return 1
    print(f"[PASS] TCP connect SLAN_1 {A[0]} & SLAN_2 {B[0]} :{A[1]}")

    oks = []
    oks.append(one_way(a, b, b"HELLO_FROM_SLAN_1\r\n", "text SLAN_1 -> SLAN_2"))
    oks.append(one_way(b, a, b"HELLO_FROM_SLAN_2\r\n", "text SLAN_2 -> SLAN_1"))

    pattern = bytes(range(256))
    oks.append(one_way(a, b, pattern * 4, "binary 0x00-0xFF x4 SLAN_1 -> SLAN_2"))
    oks.append(one_way(b, a, pattern * 4, "binary 0x00-0xFF x4 SLAN_2 -> SLAN_1"))
    oks.append(one_way(a, b, pattern * 32, "bulk 8KB SLAN_1 -> SLAN_2"))
    oks.append(one_way(b, a, pattern * 32, "bulk 8KB SLAN_2 -> SLAN_1"))

    # Modbus RTU round trip: A = master (PC side), B = simulated motor (ID 1)
    req = bytes([0x01, 0x03, 0x00, 0x00, 0x00, 0x01])
    req += crc16(req)
    rsp = bytes([0x01, 0x03, 0x02, 0x00, 0x2A])
    rsp += crc16(rsp)
    drain(a)
    drain(b)
    rtts, errs = [], 0
    N = 100
    for _ in range(N):
        if errs >= 5 and not rtts:
            print("  (aborting Modbus loop: 5 failures, no success)")
            break
        t0 = time.perf_counter()
        a.sendall(req)
        got_req = recv_n(b, len(req), 1.0)
        if got_req != req:
            errs += 1
            drain(a)
            drain(b)
            continue
        b.sendall(rsp)
        got_rsp = recv_n(a, len(rsp), 1.0)
        t1 = time.perf_counter()
        if got_rsp != rsp or crc16(got_rsp[:-2]) != got_rsp[-2:]:
            errs += 1
            drain(a)
            drain(b)
            continue
        rtts.append((t1 - t0) * 1000)
    if rtts:
        rtts.sort()
        p95 = rtts[int(len(rtts) * 0.95) - 1]
        detail = (
            f"ok={len(rtts)}/{N} err={errs} min={rtts[0]:.1f} avg={statistics.mean(rtts):.1f} "
            f"p95={p95:.1f} max={rtts[-1]:.1f} ms  req={req.hex(' ')} rsp={rsp.hex(' ')}"
        )
    else:
        detail = f"ok=0/{N} err={errs}"
    oks.append(result("Modbus RTU frame round trip x100", errs == 0, detail))

    a.close()
    b.close()
    print("ALL PASS" if all(oks) else "SOME FAILED")
    return 0 if all(oks) else 2


if __name__ == "__main__":
    sys.exit(main())
