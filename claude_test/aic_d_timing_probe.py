# Read-only: back up AiC-D setting registers to JSON and split one Modbus exchange into send -> first byte -> last byte (issue #31). Keep until 20 Hz work is done.
"""Usage: python claude_test/aic_d_timing_probe.py IP [IP ...] [--n 200] [--backup-dir DIR]

Sends only FC03/FC04 read requests; any other function raises ValueError.
"""

import argparse
import json
import socket
import statistics
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "packages" / "aic_driver" / "src")
)
from aic_driver import modbus  # noqa: E402

node = 1
port = 4001
backup_blocks = [
    (0x1388, 3, "setting bits"),
    (0x13BA, 14, "home and jog profile"),
    (0x13EE, 64, "program speeds, limits, compare, motor tuning"),
    (0x1450, 4, "serial: baud, parity, stop bits, response wait time"),
]
timing_reads = [
    (modbus.read_input, 0x03E7, 1, "FC04 x1"),
    (modbus.read_input, 0x03E7, 16, "FC04 x16 (monitor block)"),
    (modbus.read_holding, 0x1450, 4, "FC03 x4"),
]


def exchange(sock, request):
    if request[1] not in (modbus.read_holding, modbus.read_input):
        raise ValueError("read requests only")
    want = modbus.expected_length(request)
    t0 = time.perf_counter()
    sock.sendall(request)
    answer = b""
    t_first = None
    while len(answer) < want:
        chunk = sock.recv(want - len(answer))
        if not chunk:
            raise ConnectionError("closed")
        if t_first is None:
            t_first = time.perf_counter()
        answer += chunk
        if len(answer) >= 2 and answer[1] & modbus.exception_flag:
            want = 5
    t_last = time.perf_counter()
    return answer, (t_first - t0) * 1000, (t_last - t0) * 1000


def read_block(sock, function, address, count):
    request = modbus.build_read(node, function, address, count)
    answer, _, _ = exchange(sock, request)
    return modbus.words(modbus.check_answer(request, answer))


def backup(sock, ip):
    result = {}
    for address, count, label in backup_blocks:
        try:
            values = read_block(sock, modbus.read_holding, address, count)
            for i, v in enumerate(values):
                result[f"0x{address + i:04X}"] = v
            print(f"  backup 0x{address:04X} x{count} ({label}): ok")
        except Exception as error:  # Fall back to one register at a time.
            print(
                f"  backup 0x{address:04X} x{count} block failed ({error}); per register"
            )
            for i in range(count):
                try:
                    v = read_block(sock, modbus.read_holding, address + i, 1)[0]
                    result[f"0x{address + i:04X}"] = v
                except Exception as e2:
                    result[f"0x{address + i:04X}"] = f"error: {e2}"
    return result


def ping(ip):
    out = subprocess.run(
        ["ping", "-n", "20", ip], capture_output=True, text=True, errors="replace"
    ).stdout
    lines = [line for line in out.splitlines() if "ms" in line.lower()]
    return lines[-1].strip() if lines else out.strip()[-200:]


def pct(values, p):
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * p))]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ips", nargs="+")
    parser.add_argument("--n", type=int, default=200)
    parser.add_argument("--backup-dir", default=None)
    args = parser.parse_args()
    for ip in args.ips:
        print(f"== {ip} ({time.strftime('%Y-%m-%d %H:%M:%S')})")
        print(f"  ping: {ping(ip)}")
        sock = socket.create_connection((ip, port), timeout=10)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.settimeout(2.0)
        try:
            registers = backup(sock, ip)
            if args.backup_dir:
                path = (
                    Path(args.backup_dir)
                    / f"aic_d_settings_{ip.replace('.', '_')}.json"
                )
                path.write_text(
                    json.dumps(
                        {
                            "ip": ip,
                            "node": node,
                            "read_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "holding": registers,
                        },
                        indent=1,
                    )
                    + "\n",
                    encoding="utf-8",
                )
                print(f"  saved {path}")
            print(
                f"  0x1450-0x1453 (baud, parity, stop, response wait): {[registers.get(f'0x{a:04X}') for a in range(0x1450, 0x1454)]}"
            )
            for function, address, count, label in timing_reads:
                request = modbus.build_read(node, function, address, count)
                firsts, lasts = [], []
                for _ in range(args.n):
                    answer, t_first, t_last = exchange(sock, request)
                    modbus.check_answer(request, answer)
                    firsts.append(t_first)
                    lasts.append(t_last)
                wire_ms = (len(request) + len(answer)) * 10 / 115200 * 1000
                print(
                    f"  {label}: answer {len(answer)} B, wire ~{wire_ms:.1f} ms; "
                    f"first byte median {statistics.median(firsts):.1f} p95 {pct(firsts, 0.95):.1f}; "
                    f"last byte median {statistics.median(lasts):.1f} p95 {pct(lasts, 0.95):.1f} max {max(lasts):.1f} ms"
                )
        finally:
            sock.close()


if __name__ == "__main__":
    main()
