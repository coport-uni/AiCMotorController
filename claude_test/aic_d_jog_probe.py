# Probe (issue #31, ToDo item 10): continuous run 0x000F/0x0010 on one axis with max speed 0x0004 changed while running. Moves under one turn; stops itself beyond 400 pulses. Keep until velocity control is decided.
"""Usage: python claude_test/aic_d_jog_probe.py IP

Writes only coils 0x000F, 0x0010, 0x0011, 0x0016, 0x0017 and holding
0x0002-0x0009. Every test ends with a decelerating stop, the script
ends with an immediate stop and a return to the start position.
"""

import socket
import sys
import time
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "packages" / "aic_driver" / "src")
)
from aic_driver import modbus  # noqa: E402

node = 1
run_cw, run_ccw = 0x000F, 0x0010
allowed = {
    run_cw,
    run_ccw,
    modbus.coil_abs_move,
    modbus.coil_immediate_stop,
    modbus.coil_slow_stop,
}
guard_pulses = 400
sample_s = 0.015


class Box:
    def __init__(self, ip):
        self.sock = socket.create_connection((ip, 4001), timeout=10)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.settimeout(2.0)
        self.t0 = time.perf_counter()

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
        body = (
            bytes([node, modbus.write_coil])
            + address.to_bytes(2, "big")
            + modbus.coil_on.to_bytes(2, "big")
        )
        try:
            self.ask(body + modbus.crc16(body))
            return "ok"
        except modbus.ModbusError as error:
            return f"refused (exception {error.code})"

    def regs(self, address, values):
        self.ask(modbus.build_write_registers(node, address, values))

    def profile(self, start, top, acc=200, dec=200):
        self.regs(0x0002, modbus.split32(start) + modbus.split32(top) + [acc, dec])

    def top_speed(self, top):
        self.regs(0x0004, modbus.split32(top))

    def status(self):
        w = modbus.words(
            self.ask(modbus.build_read(node, modbus.read_input, 0x03E7, 16))
        )
        return {
            "cmd": modbus.int32(w[1], w[2]),
            "enc": modbus.int32(w[3], w[4]),
            "cspd": modbus.int32(w[5], w[6]),
            "espd": modbus.int32(w[7], w[8]),
            "fault": w[11] & 0x37FF,
            "inpos": w[15] >> 1 & 1,
        }


def watch(box, seconds, origin, label, every=0.1):
    """Sample for `seconds`; print every `every` s; stop if past the guard."""
    end = time.perf_counter() + seconds
    last_print = 0.0
    s = box.status()
    while time.perf_counter() < end:
        s = box.status()
        if abs(s["enc"] - origin) > guard_pulses or s["fault"]:
            print(
                f"    {box.ms():6d} ms GUARD: {s} -> slow stop {box.coil(modbus.coil_slow_stop)}"
            )
            return s, True
        if time.perf_counter() - last_print >= every:
            last_print = time.perf_counter()
            print(
                f"    {box.ms():6d} ms {label}: cmd {s['cmd']:5d} enc {s['enc']:5d} cspd {s['cspd']:4d} espd {s['espd']:4d} inpos {s['inpos']}"
            )
        time.sleep(sample_s)
    return s, False


def stop_and_time(box, origin, coil=modbus.coil_slow_stop):
    t = time.perf_counter()
    print(f"    {box.ms():6d} ms stop 0x{coil:04X}: {box.coil(coil)}")
    speed0 = inpos = None
    while time.perf_counter() - t < 2.0:
        s = box.status()
        now = (time.perf_counter() - t) * 1000
        if speed0 is None and s["cspd"] == 0:
            speed0 = now
        if speed0 is not None and inpos is None and s["inpos"]:
            inpos = now
            break
        time.sleep(sample_s)
    s = box.status()
    print(
        f"    stopped: commanded speed 0 after {speed0 and round(speed0)} ms, In-position after {inpos and round(inpos)} ms, at cmd {s['cmd']} enc {s['enc']}"
    )
    return speed0, inpos


def main():
    ip = sys.argv[1]
    box = Box(ip)
    origin = box.status()
    print(f"== {ip} {time.strftime('%Y-%m-%d %H:%M:%S')} start {origin}")
    if origin["fault"] or origin["cspd"]:
        sys.exit("not ready")
    o = origin["enc"]
    try:
        print("  T1 run CW at 100 pps for 0.8 s, then decelerating stop")
        box.profile(50, 100)
        print(f"    {box.ms():6d} ms run CW: {box.coil(run_cw)}")
        _, hit = watch(box, 0.8, o, "T1")
        if not hit:
            stop_and_time(box, o)

        print(
            "  T2 run CCW at 100, change 0x0004 while running: 250 after 0.4 s, 50 after 0.8 s, stop at 1.2 s"
        )
        box.profile(50, 100)
        print(f"    {box.ms():6d} ms run CCW: {box.coil(run_ccw)}")
        _, hit = watch(box, 0.4, o, "T2 100")
        if not hit:
            box.top_speed(250)
            print(f"    {box.ms():6d} ms 0x0004 = 250 written")
            _, hit = watch(box, 0.4, o, "T2 250")
        if not hit:
            box.top_speed(50)
            print(f"    {box.ms():6d} ms 0x0004 = 50 written")
            _, hit = watch(box, 0.4, o, "T2 50")
        if not hit:
            stop_and_time(box, o)

        print("  T3 run CW at 100, send run CW again 3 times while running")
        box.profile(50, 100)
        print(f"    {box.ms():6d} ms run CW: {box.coil(run_cw)}")
        hit = False
        for i in range(3):
            _, hit = watch(box, 0.2, o, "T3")
            if hit:
                break
            print(f"    {box.ms():6d} ms run CW again: {box.coil(run_cw)}")
        if not hit:
            watch(box, 0.2, o, "T3")
            stop_and_time(box, o)

        print("  T4 run CW at 100 for 0.5 s, then run CCW while running")
        box.profile(50, 100)
        print(f"    {box.ms():6d} ms run CW: {box.coil(run_cw)}")
        _, hit = watch(box, 0.5, o, "T4 cw")
        if not hit:
            print(f"    {box.ms():6d} ms run CCW while running CW: {box.coil(run_ccw)}")
            _, hit = watch(box, 0.8, o, "T4 after")
        if not hit:
            stop_and_time(box, o)

        print(
            "  T5 restart delay: run CCW at 100 for 0.4 s, decelerating stop, then try run CW every 20 ms until taken"
        )
        box.profile(50, 100)
        print(f"    {box.ms():6d} ms run CCW: {box.coil(run_ccw)}")
        _, hit = watch(box, 0.4, o, "T5")
        if not hit:
            t = time.perf_counter()
            print(f"    {box.ms():6d} ms slow stop: {box.coil(modbus.coil_slow_stop)}")
            tries, result, speed0, inpos = 0, "", None, None
            while time.perf_counter() - t < 2.0:
                s = box.status()
                now = round((time.perf_counter() - t) * 1000)
                if speed0 is None and s["cspd"] == 0:
                    speed0 = now
                if inpos is None and s["inpos"] and s["cspd"] == 0:
                    inpos = now
                result = box.coil(run_cw)
                tries += 1
                if result == "ok":
                    break
                time.sleep(0.02)
            taken = round((time.perf_counter() - t) * 1000)
            print(
                f"    run CW taken after {taken} ms ({tries} tries, last {result}); commanded speed 0 at {speed0} ms, In-position at {inpos} ms"
            )
            _, hit = watch(box, 0.3, o, "T5 cw")
            if not hit:
                stop_and_time(box, o)

        print("  T6 the same with the immediate stop")
        box.profile(50, 100)
        print(f"    {box.ms():6d} ms run CW: {box.coil(run_cw)}")
        _, hit = watch(box, 0.4, o, "T6")
        if not hit:
            t = time.perf_counter()
            print(
                f"    {box.ms():6d} ms immediate stop: {box.coil(modbus.coil_immediate_stop)}"
            )
            tries, result = 0, ""
            while time.perf_counter() - t < 2.0:
                result = box.coil(run_ccw)
                tries += 1
                if result == "ok":
                    break
                time.sleep(0.02)
            print(
                f"    run CCW taken after {round((time.perf_counter() - t) * 1000)} ms ({tries} tries, last {result})"
            )
            _, hit = watch(box, 0.3, o, "T6 ccw")
            if not hit:
                stop_and_time(box, o)
    finally:
        print(f"  finally: immediate stop {box.coil(modbus.coil_immediate_stop)}")
        time.sleep(0.5)
        for _ in range(100):
            if box.status()["cspd"] == 0:
                break
            time.sleep(0.05)
        box.profile(100, 250)
        box.regs(0x0008, modbus.split32(o))
        result = ""
        for _ in range(100):
            result = box.coil(modbus.coil_abs_move)
            if result == "ok":
                break
            time.sleep(0.05)
        print(f"  return to {o}: {result}")
        for _ in range(200):
            s = box.status()
            if s["cspd"] == 0 and s["inpos"] and s["cmd"] == o:
                break
            time.sleep(0.05)
        print(f"  end: {box.status()}")


if __name__ == "__main__":
    main()
