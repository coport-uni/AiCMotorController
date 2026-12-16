"""Stage 1 motor primitives: stops, chained moves, override, timing.

One-off bench script for stage 1 of docs/OHT_development_plan.md. Each
sub-test drives one AiC-D motor and judges the result by the encoder
(0x03EA) against the commanded position (0x03E8).

Limits enforced in code: every target stays within max_travel_pulses of
the commanded position read when the script connects, speeds stay at or
below max_speed_pps, holding writes go only to 0x0002-0x0009, and the
only coils written are absolute move, relative move, override, the
three stops and alarm reset. Any unexpected fault, missing answer,
timeout or Ctrl+C sends a decelerating stop.

Run only with the shafts bare. Without --execute nothing is sent.

Usage:
    python claude_test/aic_d_stage1_test.py IP TEST [--count N] --execute
    TEST: slow-stop fast-stop emg chain abs-while-moving override-probe
          override reads reconnect second-conn idle-reconnect goto
"""

import argparse
import random
import socket
import statistics
import subprocess
import sys
import time

import aic_d_one_rev_test as rev
import aic_d_readonly_probe as probe

coil_abs_move = 0x0011
coil_rel_move = 0x0012
coil_emg = 0x000B
coil_alarm_reset = 0x000C
coil_override = 0x001C
coil_fast_stop = 0x0016
coil_slow_stop = 0x0017
rev.allowed_coils |= {coil_abs_move, coil_emg, coil_alarm_reset, coil_override}

max_travel_pulses = 2000
max_speed_pps = 500
emg_bit_03f2 = 13
stop_time_limit_s = 0.5
encoder_tolerance = 1

profile = (100, 250, 200, 200)  # start pps, max pps, accel ms, decel ms


class Bench:
    """One connection to one driver, with the session's travel limits."""

    def __init__(self, ip, port, node):
        self.ip, self.port, self.node = ip, port, node
        self.sock = connect(ip, port)
        m = self.monitor()
        if m is None:
            raise ConnectionError("no answer to the first monitor read")
        self.home = m["cmd_pos"]
        print(f"session start: {rev.describe(m)}")
        print(
            f"travel limit {self.home - max_travel_pulses}"
            f"..{self.home + max_travel_pulses}"
        )

    def monitor(self):
        m, note = rev.read_monitor(self.sock, self.node)
        if m is None:
            print(f"  no answer: {note}")
        return m

    def coil(self, addr, label):
        return rev.send_write(self.sock, rev.build_write_coil(self.node, addr), label)

    def write_distance(self, value):
        self.check_target(value)
        req = rev.build_write_registers(self.node, 0x0008, rev.split32(value))
        return rev.send_write(self.sock, req, f"0x0008 = {value}")

    def write_profile(self, prof=profile):
        start, top, acc, dec = prof
        if not 0 < start <= top <= max_speed_pps:
            raise ValueError("speed outside limit")
        regs = rev.split32(start) + rev.split32(top) + [acc, dec]
        req = rev.build_write_registers(self.node, 0x0002, regs)
        return rev.send_write(self.sock, req, "profile")

    def check_target(self, absolute):
        if abs(absolute - self.home) > max_travel_pulses:
            raise ValueError(f"target {absolute} outside travel limit")

    def ready(self):
        """Return the monitor if idle, servo on and fault free, else None."""
        m = self.monitor()
        if m is None:
            return None
        if rev.fault_text(m):
            print(f"  not ready: {rev.fault_text(m)}")
            return None
        if not m["outputs"] >> rev.servo_on_bit_03f6 & 1:
            print("  not ready: servo off")
            return None
        if m["cmd_speed"] or m["enc_speed"]:
            print("  not ready: moving")
            return None
        return m

    def start_abs(self, target):
        self.check_target(target)
        return (
            self.write_profile()
            and self.write_distance(target)
            and self.coil(coil_abs_move, f"abs move to {target}")
        )

    def start_rel(self, distance, current):
        self.check_target(current + distance)
        # 0x0008 holds a relative distance here, so check the endpoint.
        req = rev.build_write_registers(self.node, 0x0008, rev.split32(distance))
        return (
            self.write_profile()
            and rev.send_write(self.sock, req, f"0x0008 = {distance} (rel)")
            and self.coil(coil_rel_move, f"rel move {distance:+d}")
        )

    def poll(self, until, timeout_s, label="", allow_emg=False):
        """Poll the monitor until until(m) is true. Returns (trace, last)."""
        t0 = time.perf_counter()
        trace = []
        try:
            while True:
                time.sleep(rev.poll_interval_s)
                m = self.monitor()
                t = time.perf_counter() - t0
                if m is None:
                    self.coil(coil_slow_stop, "slow stop")
                    return trace, None
                trace.append((t, m))
                print(f"  {label}{t:5.2f}s {rev.describe(m)}")
                fault = rev.fault_text(m)
                emg_only = (m["state"] & rev.fault_mask_03f2) == 1 << emg_bit_03f2
                if fault and not (allow_emg and emg_only):
                    print(f"  fault: {fault}")
                    self.coil(coil_slow_stop, "slow stop")
                    return trace, None
                if until(m):
                    return trace, m
                if t > timeout_s:
                    print("  timeout")
                    self.coil(coil_slow_stop, "slow stop")
                    return trace, None
        except KeyboardInterrupt:
            self.coil(coil_slow_stop, "slow stop")
            raise

    def settle(self, target, timeout_s=None):
        """Wait for In-position at target; True if encoder agrees."""
        if timeout_s is None:
            # Worst case: from the far travel limit, plus ramps and slack.
            far = max_travel_pulses * 2 + abs(target - self.home)
            timeout_s = far / profile[1] + 3.0

        def done(m):
            return (
                m["cmd_pos"] == target
                and m["cmd_speed"] == 0
                and m["outputs"] >> rev.in_position_bit_03f6 & 1
            )

        _, m = self.poll(done, timeout_s)
        if m is None:
            return False, None
        err = m["enc_pos"] - m["cmd_pos"]
        return abs(err) <= encoder_tolerance, m

    def go_abs(self, target, label):
        if self.ready() is None:
            return False
        if not self.start_abs(target):
            return False
        ok, m = self.settle(target)
        err = None if m is None else m["enc_pos"] - target
        print(f"[{'PASS' if ok else 'FAIL'}] {label}: target {target}, error {err}")
        return ok

    def close(self):
        self.sock.close()


def connect(ip, port, timeout_s=3.0):
    sock = socket.create_connection((ip, port), timeout=timeout_s)
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    return sock


def wait_still(bench, timeout_s=3.0):
    """Wait until the commanded speed is 0; return (seconds, monitor)."""
    trace, m = bench.poll(lambda m: m["cmd_speed"] == 0, timeout_s, allow_emg=True)
    return (trace[-1][0] if trace else 0.0), m


def test_stop(bench, count, coil, name):
    """Start a long move, stop it after 1 s, check it stops short and settles."""
    results = []
    for i in range(count):
        print(f"\n== {name} {i + 1}/{count} ==")
        if bench.ready() is None:
            return False
        target = bench.home + 1000
        if not bench.start_abs(target):
            return False
        time.sleep(1.0)
        before = bench.monitor()
        t_send = time.perf_counter()
        bench.coil(coil, name)
        _, m = wait_still(bench)
        if m is None or before is None:
            return False
        seconds = time.perf_counter() - t_send
        stopped_at = m["cmd_pos"]
        settled_ok, _ = bench.settle(stopped_at)
        dist = stopped_at - before["cmd_pos"]
        ok = seconds <= stop_time_limit_s and stopped_at != target and settled_ok
        print(
            f"[{'PASS' if ok else 'FAIL'}] {name}: still after {seconds:.3f} s,"
            f" stopping distance {dist} pulses, stopped at {stopped_at}"
            f" (target {target}), settled {settled_ok}"
        )
        back = bench.go_abs(bench.home, "return")
        results.append(ok and back)
        if not back:
            break
    return all(results) and len(results) == count


def test_emg(bench, count):
    # The EMG bit is expected here, so poll() lets it through once.
    results = []
    for i in range(count):
        print(f"\n== EMG {i + 1}/{count} ==")
        if bench.ready() is None:
            return False
        target = bench.home + 1000
        if not bench.start_abs(target):
            return False
        time.sleep(1.0)
        before = bench.monitor()
        t_send = time.perf_counter()
        bench.coil(coil_emg, "EMG")
        _, m = wait_still(bench)
        if m is None:
            return False
        seconds = time.perf_counter() - t_send
        emg_on = bool(m["state"] >> emg_bit_03f2 & 1)
        servo_on = bool(m["outputs"] >> rev.servo_on_bit_03f6 & 1)
        time.sleep(0.5)
        held = bench.monitor()
        print(f"  held: {held and rev.describe(held)}")
        bench.coil(coil_alarm_reset, "alarm reset")
        # The first run showed the servo drops out for a moment after the
        # reset, so poll fast and record how long and how far.
        t_reset = time.perf_counter()
        servo_off_s, after = None, None
        drift = 0
        while time.perf_counter() - t_reset < 5.0:
            after = bench.monitor()
            if after is None:
                break
            t = time.perf_counter() - t_reset
            print(f"  reset {t:5.2f}s {rev.describe(after)}")
            drift = max(drift, abs(after["enc_pos"] - held["enc_pos"]))
            servo = after["outputs"] >> rev.servo_on_bit_03f6 & 1
            if not servo and servo_off_s is None:
                servo_off_s = t
            # The servo comes back before the axis has settled: the
            # 19:21 watched run saw it still creeping when the next move
            # was asked for, so wait for In-position and zero speed too.
            settled = (
                after["outputs"] >> rev.in_position_bit_03f6 & 1
                and not after["cmd_speed"]
                and not after["enc_speed"]
            )
            if servo and settled and not rev.fault_text(after) and t > 0.5:
                break
        cleared = (
            after is not None
            and not rev.fault_text(after)
            and after["outputs"] >> rev.servo_on_bit_03f6 & 1
        )
        recover_s = time.perf_counter() - t_reset
        ok = (
            seconds <= stop_time_limit_s
            and emg_on
            and servo_on
            and cleared
            and m["cmd_pos"] != target
        )
        print(
            f"[{'PASS' if ok else 'FAIL'}] EMG: still after {seconds:.3f} s,"
            f" stopping distance {m['cmd_pos'] - before['cmd_pos']},"
            f" EMG bit {emg_on}, servo on during EMG {servo_on},"
            f" ready again {cleared} after {recover_s:.2f} s"
        )
        print(
            f"[INFO] alarm reset: servo seen off at"
            f" {'-' if servo_off_s is None else f'{servo_off_s:.2f} s'},"
            f" encoder moved up to {drift} pulses"
        )
        back = bench.go_abs(bench.home, "return")
        results.append(ok and back)
        if not back:
            break
    return all(results) and len(results) == count


def test_chain(bench, count):
    rng = random.Random(1)
    errors = []
    for i in range(count):
        target = bench.home + rng.randrange(-1000, 1001, 10)
        print(f"\n== chain {i + 1}/{count} -> {target} ==")
        if bench.ready() is None or not bench.start_abs(target):
            return False
        ok, m = bench.settle(target)
        if m is None:
            return False
        errors.append(m["enc_pos"] - target)
        print(f"  error {errors[-1]:+d}")
    back = bench.go_abs(bench.home, "return")
    worst = max(abs(e) for e in errors)
    ok = worst <= encoder_tolerance and back
    print(f"[{'PASS' if ok else 'FAIL'}] chain: {count} moves, errors {errors}")
    return ok


def test_abs_while_moving(bench):
    print("\n== new absolute move while moving ==")
    if bench.ready() is None or not bench.start_abs(bench.home + 1000):
        return False
    time.sleep(1.0)
    new_target = bench.home + 300
    bench.write_distance(new_target)
    bench.coil(coil_abs_move, f"abs move to {new_target} while moving")

    def idle(m):
        return m["cmd_speed"] == 0 and m["outputs"] >> rev.in_position_bit_03f6 & 1

    trace, m = bench.poll(idle, 10.0)
    if m is None:
        return False
    where = m["cmd_pos"]
    verdict = (
        "took the new target"
        if where == new_target
        else "kept the first target"
        if where == bench.home + 1000
        else f"stopped at {where}"
    )
    print(f"[INFO] abs while moving: driver {verdict}")
    return bench.go_abs(bench.home, "return")


def run_override(bench, kind, first, value, label):
    """Start a move, override it after 0.8 s with 0x0008 = value.

    kind is "rel" (first is a distance) or "abs" (first is a target).
    The 2300-pulse surprise of the first probe showed the driver may add
    the value to the current target, so every reading of the value is
    checked against the travel limit before anything is sent.
    """
    start = bench.ready()
    if start is None:
        return None
    s = start["cmd_pos"]
    first_target = s + first if kind == "rel" else first
    for candidate in (value, s + value, first_target + value, first_target):
        bench.check_target(candidate)
    if kind == "rel":
        if not bench.start_rel(first, s):
            return None
    elif not bench.start_abs(first):
        return None
    time.sleep(0.8)
    bench.write_distance(value)
    bench.coil(coil_override, f"override 0x0008 = {value}")

    def idle(m):
        return m["cmd_speed"] == 0 and m["outputs"] >> rev.in_position_bit_03f6 & 1

    trace, m = bench.poll(idle, 4 * max_travel_pulses / profile[1], label)
    if m is None:
        return None
    speeds = [t[1]["cmd_speed"] for t in trace[:-1]]
    first_zero = next((k for k, v in enumerate(speeds) if v == 0), None)
    no_dip = first_zero is None or all(v == 0 for v in speeds[first_zero:])
    err = m["enc_pos"] - m["cmd_pos"]
    return s, first_target, m["cmd_pos"], no_dip, err


def name_result(end, s, first_target, value):
    names = {
        value: "absolute target",
        s + value: "distance from the move's start",
        first_target + value: "added to the first target",
        first_target: "ignored (first target kept)",
    }
    return names.get(end, f"unknown, ended at {end}")


def test_override_probe(bench):
    # Session start near 0; each reading of the value stays in the limit.
    if abs(bench.home) > 100:
        print("  refused: needs a session start near 0")
        return False
    ok = True
    for kind, first in (("rel", 800), ("abs", bench.home + 800)):
        print(f"\n== override probe: {kind} move, then 0x0008 = 200 ==")
        if not bench.go_abs(bench.home, "to start"):
            return False
        r = run_override(bench, kind, first, 200, f"{kind} ")
        if r is None:
            return False
        s, first_target, end, no_dip, err = r
        print(
            f"[INFO] override after {kind} move: 0x0008 read as"
            f" {name_result(end, s, first_target, 200)}; ended at {end};"
            f" speed never 0 before end: {no_dip}; encoder - command {err:+d}"
        )
        ok = ok and abs(err) <= encoder_tolerance
    return bench.go_abs(bench.home, "return") and ok


def test_override(bench, count, mode):
    """Extend and shorten count times each, from an absolute move.

    mode says how the probe found 0x0008 is read during an override of
    an absolute move: "abs" (new target) or "rel" (added to the target).
    """
    results = []
    for i in range(count):
        for delta, name in ((300, "extend"), (-300, "shorten")):
            print(f"\n== override {name} {i + 1}/{count} ==")
            if not bench.go_abs(bench.home - 400, "to start"):
                return False
            first = bench.home + 400
            want = first + delta
            value = want if mode == "abs" else delta
            r = run_override(bench, "abs", first, value, f"{name} ")
            if r is None:
                return False
            _, _, end, no_dip, err = r
            ok = end == want and no_dip and abs(err) <= encoder_tolerance
            print(
                f"[{'PASS' if ok else 'FAIL'}] override {name}: end {end}"
                f" (want {want}), no stop {no_dip}, error {err:+d}"
            )
            results.append(ok)
    back = bench.go_abs(bench.home, "return")
    print(f"override: {sum(results)}/{len(results)} pass")
    return all(results) and back


def exchange_monitor(sock, node):
    """Read the monitor block without the probe's 50 ms drain wait."""
    sock.setblocking(False)
    try:
        while sock.recv(4096):
            pass
    except (BlockingIOError, OSError):
        pass
    sock.setblocking(True)
    req = probe.build_request(node, 0x04, 0x03E7, 16)
    t0 = time.perf_counter()
    sock.sendall(req)
    rsp = probe.recv_frame(sock, 0x04, 16)
    ms = (time.perf_counter() - t0) * 1000
    good = len(rsp) == 37 and probe.crc16(rsp[:-2]) == rsp[-2:]
    return good, ms


def summarize(times):
    times = sorted(times)
    p95 = times[max(int(len(times) * 0.95) - 1, 0)]
    return (
        f"median {statistics.median(times):.1f} ms, p95 {p95:.1f} ms,"
        f" max {times[-1]:.1f} ms, min {times[0]:.1f} ms"
    )


def test_reads(bench, count):
    """Time count monitor reads (send to last byte), no drain wait."""
    times, errors = [], 0
    for _ in range(count):
        good, ms = exchange_monitor(bench.sock, bench.node)
        times.append(ms)
        errors += not good
    print(
        f"[{'PASS' if errors == 0 else 'FAIL'}] {count} monitor reads"
        f" (FC04, 16 words, request to answer): errors {errors},"
        f" {summarize(times)}"
    )
    return errors == 0


def arp_entry(ip):
    """Return this PC's ARP line for ip, to catch a wrong MAC (#18)."""
    out = subprocess.run(["arp", "-a", ip], capture_output=True, text=True)
    lines = [ln.strip() for ln in out.stdout.splitlines() if ip in ln]
    return lines[-1] if lines else "(no entry)"


def try_connect_read(ip, port, node, budget_s=20.0):
    """Connect and read once, retrying for budget_s. Returns seconds or None."""
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < budget_s:
        try:
            sock = connect(ip, port, timeout_s=2.0)
        except OSError as e:
            print(f"    connect failed after {time.perf_counter() - t0:.2f} s: {e}")
            print(f"    arp: {arp_entry(ip)}")
            time.sleep(0.5)
            continue
        try:
            m, note = rev.read_monitor(sock, node)
        finally:
            sock.close()
        if m is not None:
            return time.perf_counter() - t0
        print(f"    no answer after {time.perf_counter() - t0:.2f} s: {note}")
        time.sleep(0.5)
    return None


def test_reconnect(args, count, gap_s):
    took = []
    for i in range(count):
        if gap_s and i:
            print(f"  idle {gap_s:.0f} s")
            time.sleep(gap_s)
            print(f"  arp before try: {arp_entry(args.slan_ip)}")
        s = try_connect_read(args.slan_ip, args.port, args.node)
        stamp = time.strftime("%H:%M:%S")
        print(f"  {stamp} try {i + 1}: {'-' if s is None else f'{s:.2f} s'}")
        took.append(s)
    ok = all(s is not None for s in took)
    worst = max((s for s in took if s is not None), default=0)
    print(
        f"[{'PASS' if ok else 'FAIL'}] reconnect x{count} (gap {gap_s:.0f} s):"
        f" {sum(s is not None for s in took)}/{count} within 20 s,"
        f" slowest {worst:.2f} s"
    )
    return ok


def test_second_conn(bench):
    print("\n== second connection while the first is open ==")
    try:
        other = connect(bench.ip, bench.port)
    except OSError as e:
        print(f"[INFO] second connection refused: {e}")
        return bench.monitor() is not None
    m2, note2 = rev.read_monitor(other, bench.node)
    m1 = bench.monitor()
    print(
        f"[INFO] second connection opened; read on it: {note2 if m2 is None else 'ok'}"
    )
    print(f"[INFO] first connection still reads: {m1 is not None}")
    other.close()
    time.sleep(0.5)
    m1 = bench.monitor()
    print(f"[INFO] first connection after closing the second: {m1 is not None}")
    return m1 is not None


tests = [
    "slow-stop",
    "fast-stop",
    "emg",
    "chain",
    "abs-while-moving",
    "override-probe",
    "override",
    "reads",
    "reconnect",
    "second-conn",
    "idle-reconnect",
    "goto",
]


def parse_args():
    p = argparse.ArgumentParser(description="Stage 1 motor primitives.")
    p.add_argument("slan_ip")
    p.add_argument("test", choices=tests)
    p.add_argument("--port", type=int, default=rev.DEFAULT_PORT)
    p.add_argument("--node", type=int, default=rev.DEFAULT_NODE)
    p.add_argument("--count", type=int)
    p.add_argument("--mode", choices=["abs", "rel"], help="override 0x0008 meaning")
    p.add_argument("--target", type=int, help="absolute target for goto")
    p.add_argument("--idle-min", type=float, default=10.0)
    p.add_argument("--execute", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} {args.test} on"
        f" {args.slan_ip}:{args.port} node {args.node}"
    )
    if not args.execute:
        print("Dry run, nothing sent.")
        return 0
    if args.test == "reconnect":
        return 0 if test_reconnect(args, args.count or 20, 0) else 2
    if args.test == "idle-reconnect":
        return 0 if test_reconnect(args, args.count or 3, args.idle_min * 60) else 2
    bench = Bench(args.slan_ip, args.port, args.node)
    try:
        t = args.test
        if t == "slow-stop":
            ok = test_stop(bench, args.count or 5, coil_slow_stop, "slow stop")
        elif t == "fast-stop":
            ok = test_stop(bench, args.count or 5, coil_fast_stop, "fast stop")
        elif t == "emg":
            ok = test_emg(bench, args.count or 3)
        elif t == "chain":
            ok = test_chain(bench, args.count or 20)
        elif t == "abs-while-moving":
            ok = test_abs_while_moving(bench)
        elif t == "override-probe":
            ok = test_override_probe(bench)
        elif t == "override":
            if not args.mode:
                print("--mode is required")
                return 1
            ok = test_override(bench, args.count or 10, args.mode)
        elif t == "goto":
            ok = bench.go_abs(args.target, "goto")
        elif t == "reads":
            ok = test_reads(bench, args.count or 1000)
        else:
            ok = test_second_conn(bench)
    finally:
        bench.close()
    print("ALL PASS" if ok else "SOME FAILED")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
