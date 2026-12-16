# Probe (issue #31): do answers get lost after a speed change during a move, and does a pause or a different order avoid it? Both boxes in parallel, each within 0..300 pulses (under one turn). Keep until the track mode is rebuilt.
"""Usage: python claude_test/aic_d_speed_change_loss_probe.py [--cycles 8]

Per box and variant, repeated cycles: a 20 Hz stream that keeps an
absolute target 0.3 s ahead (override every frame) from 0 up to 250
pulses, with 0x0004 switched between 150 and 250 every frame; then back
to 0. Variants:
  A  read, speed write, target write, override (next request at once)
  B  the same with a 20 ms pause after the speed write
  C  read, target write, override, speed write last (the next request
     is the next frame's read, about 15 ms later)
An answer missing after 0.3 s counts as lost; the connection is then
reopened so no late answer is mistaken for the next one.
"""

import argparse
import socket
import sys
import threading
import time
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "packages" / "aic_driver" / "src")
)
from aic_driver import modbus  # noqa: E402

node = 1
port = 4001
top = 250
lead = 80
guard = 400
read_request = modbus.build_read(node, modbus.read_input, 0x03E7, 16)


class Link:
    def __init__(self, ip):
        self.ip = ip
        self.lost = []
        self.sent = 0
        self.connect()

    def connect(self):
        self.sock = socket.create_connection((self.ip, port), timeout=10)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(0.3)

    def ask(self, request, label):
        self.sent += 1
        want = modbus.expected_length(request)
        self.sock.sendall(request)
        answer = b""
        try:
            while len(answer) < want:
                chunk = self.sock.recv(want - len(answer))
                if not chunk:
                    raise ConnectionError("closed")
                answer += chunk
                if len(answer) >= 2 and answer[1] & modbus.exception_flag:
                    want = 5
        except (socket.timeout, ConnectionError):
            self.lost.append((time.strftime("%H:%M:%S"), label, len(answer)))
            self.sock.close()
            self.connect()
            return None
        if answer[1] & modbus.exception_flag:
            return ("exception", answer[2])
        return answer

    def status(self):
        for _ in range(5):
            answer = self.ask(read_request, "read")
            if isinstance(answer, bytes):
                w = modbus.words(answer[3:-2])
                s = {
                    "cmd": modbus.int32(w[1], w[2]),
                    "enc": modbus.int32(w[3], w[4]),
                    "cspd": modbus.int32(w[5], w[6]),
                    "inpos": w[15] >> 1 & 1,
                }
                if abs(s["enc"]) > guard:
                    self.ask(
                        modbus.build_write_coil(node, modbus.coil_immediate_stop),
                        "guard stop",
                    )
                    raise RuntimeError(f"{self.ip}: guard at {s}")
                return s
        raise RuntimeError(f"{self.ip}: no status")

    def write(self, address, values, label):
        if not 0x0002 <= address <= 0x0008:
            raise ValueError(hex(address))
        return self.ask(modbus.build_write_registers(node, address, values), label)

    def coil(self, coil, label):
        return self.ask(modbus.build_write_coil(node, coil), label)

    def settle(self, timeout=6.0):
        end = time.perf_counter() + timeout
        while time.perf_counter() < end:
            s = self.status()
            if s["cspd"] == 0 and s["inpos"]:
                return s
            time.sleep(0.03)
        raise RuntimeError(f"{self.ip}: not settled")

    def go(self, position):
        self.settle()
        self.write(
            0x0002, modbus.split32(100) + modbus.split32(250) + [200, 200], "profile"
        )
        self.write(0x0008, modbus.split32(position), "target")
        for _ in range(100):
            if isinstance(self.coil(modbus.coil_abs_move, "abs"), bytes):
                break
            time.sleep(0.03)
        return self.settle(10.0)


def cycle(link, variant):
    link.write(0x0002, modbus.split32(20) + modbus.split32(top) + [230, 250], "profile")
    link.write(0x0008, modbus.split32(lead), "target")
    link.coil(modbus.coil_abs_move, "abs")
    frame = 0
    deadline = time.perf_counter() + 3.0
    while time.perf_counter() < deadline:
        t0 = time.perf_counter()
        s = link.status()
        if s["cmd"] >= 250 - lead:
            break
        speed = 150 if frame % 2 else 250
        frame += 1
        target = min(250, s["cmd"] + lead)
        if variant in ("A", "B"):
            link.write(0x0004, modbus.split32(speed), "speed")
            if variant == "B":
                time.sleep(0.02)
            link.write(0x0008, modbus.split32(target), "target after speed")
            link.coil(modbus.coil_position_override, "override after speed")
        else:
            link.write(0x0008, modbus.split32(target), "target")
            link.coil(modbus.coil_position_override, "override")
            link.write(0x0004, modbus.split32(speed), "speed last")
        time.sleep(max(0.0, 0.05 - (time.perf_counter() - t0)))
    link.write(0x0008, modbus.split32(250), "final target")
    link.coil(modbus.coil_position_override, "final override")
    link.settle()
    link.go(0)
    return frame


def worker(ip, cycles, results):
    link = Link(ip)
    out = {}
    try:
        link.go(0)
        for variant in ("A", "B", "C"):
            lost_before, sent_before, changes = len(link.lost), link.sent, 0
            for _ in range(cycles):
                changes += cycle(link, variant)
            out[variant] = (changes, link.sent - sent_before, link.lost[lost_before:])
            print(
                f"{ip} {variant}: {changes} speed changes, {link.sent - sent_before} requests, {len(link.lost) - lost_before} answers lost {link.lost[lost_before:][:6]}",
                flush=True,
            )
        s = link.go(0)
        out["end"] = s
    except Exception as error:
        out["error"] = repr(error)
        try:
            link.coil(modbus.coil_slow_stop, "final stop")
        except Exception:
            pass
    results[ip] = out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cycles", type=int, default=8)
    args = parser.parse_args()
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} speed-change loss probe, {args.cycles} cycles per variant, both boxes in parallel"
    )
    results = {}
    threads = [
        threading.Thread(target=worker, args=(ip, args.cycles, results))
        for ip in ("192.168.1.140", "192.168.1.141")
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    for ip, out in sorted(results.items()):
        for variant in ("A", "B", "C"):
            if variant in out:
                changes, sent, lost = out[variant]
                print(
                    f"{ip} {variant}: {changes} speed changes, {sent} requests, {len(lost)} answers lost {lost[:6]}"
                )
        print(f"{ip} end: {out.get('end')} {out.get('error', '')}")


if __name__ == "__main__":
    main()
