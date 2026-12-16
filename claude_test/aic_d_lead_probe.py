# Probe (issue #31): bounded speed control with an absolute move whose target is kept a short distance ahead and max speed 0x0004 changed while moving. One axis, under one turn; stops itself beyond 400 pulses from the start. Keep until the control mode is decided.
"""Usage: python claude_test/aic_d_lead_probe.py IP

L1 0x0004 rewritten during an absolute move. L2 does the speed survive
an override? L3 20 Hz stream: target = commanded + lead, override every
frame. L4 the stream stops (like a lost link): where does the axis end?
Writes only coils 0x0011, 0x0016, 0x0017, 0x001C and holding
0x0002-0x0009.
"""

import socket
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "packages" / "aic_driver" / "src")
)
from aic_driver import modbus  # noqa: E402

node = 1
allowed = {
    modbus.coil_abs_move,
    modbus.coil_position_override,
    modbus.coil_immediate_stop,
    modbus.coil_slow_stop,
}
guard_pulses = 400
period_s = 0.05


class Box:
    def __init__(self, ip):
        self.sock = socket.create_connection((ip, 4001), timeout=10)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(2.0)
        self.t0 = time.perf_counter()
        self.origin = 0

    def ms(self):
        return round((time.perf_counter() - self.t0) * 1000)

    def ask(self, request):
        want = modbus.expected_length(request)
        self.sock.sendall(request)
        answer = b""
        while len(answer) < want:
            chunk = self.sock.recv(want - len(answer))
            if not chunk:
                raise ConnectionError("closed")
            answer += chunk
            if len(answer) >= 2 and answer[1] & modbus.exception_flag:
                want = 5
        return modbus.check_answer(request, answer)

    def coil(self, address):
        if address not in allowed:
            raise ValueError(hex(address))
        try:
            self.ask(modbus.build_write_coil(node, address))
            return "ok"
        except modbus.ModbusError as error:
            return f"refused ({error.code})"

    def regs(self, address, values):
        self.ask(modbus.build_write_registers(node, address, values))

    def profile(self, start, top, acc, dec):
        self.regs(0x0002, modbus.split32(start) + modbus.split32(top) + [acc, dec])

    def top_speed(self, top):
        self.regs(0x0004, modbus.split32(top))

    def target(self, position):
        if abs(position - self.origin) > guard_pulses:
            raise ValueError(f"target {position} beyond the guard")
        self.regs(0x0008, modbus.split32(position))

    def status(self):
        w = modbus.words(
            self.ask(modbus.build_read(node, modbus.read_input, 0x03E7, 16))
        )
        s = {
            "cmd": modbus.int32(w[1], w[2]),
            "enc": modbus.int32(w[3], w[4]),
            "cspd": modbus.int32(w[5], w[6]),
            "fault": w[11] & 0x37FF,
            "inpos": w[15] >> 1 & 1,
        }
        if abs(s["enc"] - self.origin) > guard_pulses:
            print(
                f"    GUARD at {s}: immediate stop {self.coil(modbus.coil_immediate_stop)}"
            )
            raise RuntimeError("guard")
        return s

    def line(self, label, s):
        print(
            f"    {self.ms():6d} ms {label}: cmd {s['cmd']:5d} enc {s['enc']:5d} cspd {s['cspd']:4d} inpos {s['inpos']}"
        )

    def watch(self, seconds, label, every=0.1):
        end = time.perf_counter() + seconds
        last = 0.0
        while time.perf_counter() < end:
            s = self.status()
            if time.perf_counter() - last >= every:
                last = time.perf_counter()
                self.line(label, s)
            time.sleep(0.015)

    def settle(self, timeout=5.0):
        end = time.perf_counter() + timeout
        while time.perf_counter() < end:
            s = self.status()
            if s["cspd"] == 0 and s["inpos"]:
                return s
            time.sleep(0.02)
        raise RuntimeError("not settled")

    def go(self, position):
        self.settle()
        self.profile(100, 250, 200, 200)
        self.target(position)
        result = ""
        for _ in range(100):
            result = self.coil(modbus.coil_abs_move)
            if result == "ok":
                break
            time.sleep(0.02)
        s = self.settle(10.0)
        print(f"    {self.ms():6d} ms back at {s['cmd']} (abs {result})")


def l1(box):
    print(
        "  L1 abs move to +300 at 100 pps; 0x0004 = 250 after 0.4 s, = 60 after 0.8 s, slow stop at 1.2 s"
    )
    box.profile(20, 100, 80, 80)
    box.target(box.origin + 300)
    print(f"    {box.ms():6d} ms abs: {box.coil(modbus.coil_abs_move)}")
    box.watch(0.4, "L1 100")
    box.top_speed(250)
    print(f"    {box.ms():6d} ms 0x0004 = 250")
    box.watch(0.4, "L1 250")
    box.top_speed(60)
    print(f"    {box.ms():6d} ms 0x0004 = 60")
    box.watch(0.4, "L1 60")
    print(f"    {box.ms():6d} ms slow stop: {box.coil(modbus.coil_slow_stop)}")
    box.settle()


def l2(box):
    print(
        "  L2 abs move to +300 at 100 pps; 0x0004 = 200 after 0.3 s; override to +350 after 0.6 s: does 200 stay?"
    )
    box.profile(20, 100, 80, 80)
    box.target(box.origin + 300)
    print(f"    {box.ms():6d} ms abs: {box.coil(modbus.coil_abs_move)}")
    box.watch(0.3, "L2 100")
    box.top_speed(200)
    print(f"    {box.ms():6d} ms 0x0004 = 200")
    box.watch(0.3, "L2 200")
    box.target(box.origin + 350)
    print(
        f"    {box.ms():6d} ms override to +350: {box.coil(modbus.coil_position_override)}"
    )
    box.watch(0.4, "L2 after override")
    print(f"    {box.ms():6d} ms slow stop: {box.coil(modbus.coil_slow_stop)}")
    box.settle()


def stream(box, speed, lead_s, seconds, label):
    """Every 50 ms: read, then target = commanded + lead, override."""
    box.profile(
        20, speed, max(1, round((speed - 20) * 1000 / 1000)), max(1, round(speed))
    )
    lead = round(speed * lead_s) + 10
    box.target(box.origin + lead)
    print(f"    {box.ms():6d} ms abs to +{lead}: {box.coil(modbus.coil_abs_move)}")
    refusals, speeds, frame_ms, last_target = 0, [], [], box.origin + lead
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        t0 = time.perf_counter()
        s = box.status()
        speeds.append(s["cspd"])
        last_target = s["cmd"] + lead
        box.target(last_target)
        result = box.coil(modbus.coil_position_override)
        if result != "ok":
            refusals += 1
            print(
                f"    {box.ms():6d} ms override {result} at cmd {s['cmd']} cspd {s['cspd']}"
            )
        frame_ms.append((time.perf_counter() - t0) * 1000)
        time.sleep(max(0.0, period_s - (time.perf_counter() - t0)))
    steady = speeds[len(speeds) // 3 :]
    print(
        f"    {label}: {len(frame_ms)} frames, frame median {statistics.median(frame_ms):.1f} max {max(frame_ms):.1f} ms; "
        f"override refused {refusals}; commanded speed after the ramp min {min(steady)} median {statistics.median(steady)} max {max(steady)}"
    )
    return last_target


def l3_l4(box):
    print(
        "  L3 20 Hz stream at 150 pps, lead 0.3 s, 1.5 s; then L4: stop sending, see where it ends"
    )
    last_target = stream(box, 150, 0.3, 1.5, "L3")
    stopped_at = time.perf_counter()
    box.watch(1.0, "L4 no more frames", every=0.1)
    s = box.settle()
    print(
        f"    L4: last target {last_target}, ended at cmd {s['cmd']} enc {s['enc']} "
        f"({s['cmd'] - last_target:+d} from the last target), {round((time.perf_counter() - stopped_at) * 1000)} ms after the last frame"
    )


def l5(box):
    print("  L5 the same at 300 pps, lead 0.2 s, 0.8 s")
    last_target = stream(box, 300, 0.2, 0.8, "L5")
    s = box.settle()
    print(
        f"    L5: last target {last_target}, ended at cmd {s['cmd']} ({s['cmd'] - last_target:+d})"
    )


def main():
    box = Box(sys.argv[1])
    s = box.status()
    box.origin = s["cmd"]
    print(f"== {sys.argv[1]} {time.strftime('%Y-%m-%d %H:%M:%S')} start {s}")
    if s["fault"] or s["cspd"]:
        sys.exit("not ready")
    try:
        for test in (l1, l2, l3_l4, l5):
            test(box)
            box.go(box.origin)
    finally:
        try:
            print(f"  finally: slow stop {box.coil(modbus.coil_slow_stop)}")
            box.go(box.origin)
        except Exception as error:
            print(
                f"  finally: immediate stop {box.coil(modbus.coil_immediate_stop)} ({error!r})"
            )
        print(f"  end: {box.status()}")


if __name__ == "__main__":
    main()
