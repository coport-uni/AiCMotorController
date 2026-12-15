"""Bench check of the stage 2b aic_driver criteria on both motors (issue #25).

Phases, each printed with a timestamp:
  sync      20 round trips 0 -> +1000 -> 0 on both axes through TwoAxis.
            Error within 1 pulse; start gap within 50 ms. The gap comes
            from the encoders: both axes are sampled in parallel while
            they cruise at 250 pps, and the position difference at the
            same moment divided by the speed is the time difference.
  watchdog  Start 0 -> +1000 on both, then send nothing. The watchdog
            must fire and both axes must be still within 0.5 s of it.
  cable     HANDS-ON. X runs 0 <-> +1800 until the user pulls the X
            (SLAN_1, .140) network cable. The caller must get
            ConnectionLost. After the cable is back, X must stand still
            for 5 s at the last target (or where a stop left it).
  softcut   As cable, without hands: X goes through a local relay that
            drops all traffic for 10 s, then for 30 s (past the 20 s connect
            budget), during a 0 -> +1800 move.
  second    While this program holds both boxes, a second program tries
            to open them. It must get BoxBusy; this one keeps moving.
  long      --long-min of round trips, a --pause-min pause with the
            connections open, then --long-min more. Any exception fails.
Limits: driver soft limit +-2000, 250 pps profile; both axes must start
within 10 pulses of 0. Without --execute only the status is read.

Usage:
    python claude_test/aic_driver_stage2b_check.py --phases sync watchdog --execute
"""

import argparse
import socket
import logging
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

src = Path(__file__).resolve().parents[1] / "packages" / "aic_driver" / "src"
sys.path.insert(0, str(src))

from aic_driver import Connection, ConnectionLost, Profile, TwoAxis  # noqa: E402

x_host, z_host = "192.168.1.140", "192.168.1.141"
cruise_pps = Profile().max_pps
# The first sync run (19:47) found the reported speed is not always exactly 250.
cruise_tolerance_pps = 10
settle_timeout_s = 10.0
start_gap_limit_s = 0.05
stop_after_watchdog_limit_s = 0.5
home_tolerance = 10
cable_far = 1800
cable_wait_s = 300.0
still_check_s = 5.0
near_pulses = 2


def stamp():
    return time.strftime("%H:%M:%S")


def say(text):
    print(f"  {stamp()} {text}", flush=True)


def show(oht, label):
    for axis, s in zip(oht.axes, oht.status()):
        say(
            f"{label} {axis.name}: cmd={s.commanded} enc={s.encoder} spd={s.encoder_speed} "
            f"fault=0x{s.fault:04X} servo={s.servo_on} inpos={s.in_position} "
            f"reconnects={axis.connection.reconnect_count}"
        )


def check_home(oht):
    x, z = oht.status()
    if abs(x.encoder) > home_tolerance or abs(z.encoder) > home_tolerance:
        say(f"refused: axes not near 0 (x {x.encoder}, z {z.encoder})")
        return False
    return True


def sample(axis, samples, done):
    # (time in the middle of the exchange, encoder, encoder speed)
    while not done.is_set():
        t0 = time.monotonic()
        s = axis.status()
        samples.append(((t0 + time.monotonic()) / 2, s.encoder, s.encoder_speed))


def cruising(speed):
    return abs(abs(speed) - cruise_pps) <= cruise_tolerance_pps


def sample_status(axis, samples, done):
    # (time in the middle of the exchange, full Status)
    while not done.is_set():
        t0 = time.monotonic()
        s = axis.status()
        samples.append(((t0 + time.monotonic()) / 2, s))


def stopped_after(samples, fired):
    """Seconds from fired until the motion has ended and the axis is near.

    Criterion chosen by the user (2026-12-15): commanded speed 0 and the
    encoder within near_pulses of where it settles, both for good.
    """
    after = [(t, s) for t, s in samples if t > fired]
    if not after:
        return None
    final = after[-1][1].encoder
    last_bad = fired
    for t, s in after:
        if s.commanded_speed != 0 or abs(s.encoder - final) > near_pulses:
            last_bad = t
    good = [t for t, _ in after if t > last_bad]
    return good[0] - fired if good else None


def speeds_seen(samples):
    return sorted({v for _, _, v in samples})


def start_gap_s(x_samples, z_samples):
    """Median time by which Z trails X while both cruise; None if unknown."""
    z_cruise = [(t, e) for t, e, v in z_samples if cruising(v)]
    gaps = []
    for t, x_enc, v in x_samples:
        if not cruising(v):
            continue
        before = [p for p in z_cruise if p[0] <= t]
        after = [p for p in z_cruise if p[0] > t]
        if not before or not after:
            continue
        (t1, e1), (t2, e2) = before[-1], after[0]
        z_enc = e1 + (e2 - e1) * (t - t1) / (t2 - t1)
        gaps.append((x_enc - z_enc) / (v if v else cruise_pps))
    return statistics.median(gaps) if gaps else None


def timed_move(oht, target):
    x_samples, z_samples, done = [], [], threading.Event()
    oht.move_to(target, target)
    threads = [
        threading.Thread(target=sample, args=(oht.x, x_samples, done)),
        threading.Thread(target=sample, args=(oht.z, z_samples, done)),
    ]
    for t in threads:
        t.start()
    try:
        while True:
            oht.keep_moving()
            if x_samples and z_samples:
                _, xe, xv = x_samples[-1]
                _, ze, zv = z_samples[-1]
                if xv == 0 and zv == 0 and xe == target and ze == target:
                    break
            if len(x_samples) > settle_timeout_s / 0.04:
                break
            time.sleep(0.02)
    finally:
        done.set()
        for t in threads:
            t.join()
    x, z = oht.wait_settled(target, target, settle_timeout_s)
    gap = start_gap_s(x_samples, z_samples)
    if gap is None:
        say(
            f"no gap: {len(x_samples)}/{len(z_samples)} samples, "
            f"speeds x {speeds_seen(x_samples)} z {speeds_seen(z_samples)}"
        )
    return x, z, gap


def phase_sync(count):
    print(f"\n== sync {stamp()}: {count} round trips 0 -> +1000 -> 0")
    ok = True
    gaps = []
    with TwoAxis(x_host, z_host) as oht:
        if not check_home(oht):
            return False
        for i in range(count):
            for target in (1000, 0):
                x, z, gap = timed_move(oht, target)
                ex, ez = x.encoder - target, z.encoder - target
                good = (
                    abs(ex) <= 1
                    and abs(ez) <= 1
                    and gap is not None
                    and abs(gap) <= start_gap_limit_s
                )
                ok &= good
                gaps.append(gap)
                gap_text = "unknown" if gap is None else f"{gap * 1000:+.1f} ms"
                say(
                    f"[{'PASS' if good else 'FAIL'}] {i + 1}/{count} -> {target}: "
                    f"error x {ex:+d} z {ez:+d}, Z behind X by {gap_text}"
                )
        known = [abs(g) for g in gaps if g is not None]
        if known:
            say(
                f"start gap over {len(known)} moves: median {statistics.median(known) * 1000:.1f} ms, "
                f"max {max(known) * 1000:.1f} ms"
            )
        say(f"watchdog trips {oht.watchdog_trips} (want 0)")
        ok &= oht.watchdog_trips == 0
    return ok


def phase_watchdog():
    print(f"\n== watchdog {stamp()}: start 0 -> +1000, then send nothing")
    with TwoAxis(x_host, z_host) as oht:
        if not check_home(oht):
            return False
        oht.move_to(1000, 1000)
        sent = time.monotonic()
        # Both axes are read in parallel so the stop is seen within one
        # exchange; the 20:37 run read them one after the other.
        x_samples, z_samples, done = [], [], threading.Event()
        threads = [
            threading.Thread(target=sample_status, args=(oht.x, x_samples, done)),
            threading.Thread(target=sample_status, args=(oht.z, z_samples, done)),
        ]
        for t in threads:
            t.start()
        while time.monotonic() - sent < settle_timeout_s:
            time.sleep(0.05)
            fired = oht.last_watchdog_at
            # Sample a fixed 1.5 s past the watchdog; the 20:42 runs stopped
            # at the first still reading and missed X's later ones.
            if fired is not None and time.monotonic() - fired > 1.5:
                break
        done.set()
        for t in threads:
            t.join()
        fired = oht.last_watchdog_at
        if fired is None:
            say("[FAIL] watchdog did not fire")
            ok = False
        else:
            took = [stopped_after(samples, fired) for samples in (x_samples, z_samples)]
            x, z = oht.status()
            ok = (
                None not in took
                and max(took) <= stop_after_watchdog_limit_s
                and x.commanded < 1000
                and z.commanded < 1000
            )
            text = ", ".join("?" if t is None else f"{t:.2f} s" for t in took)
            say(
                f"[{'PASS' if ok else 'FAIL'}] watchdog fired {fired - sent:.2f} s after the last "
                f"command; motion ended and within {near_pulses} pulses of rest: x, z {text} "
                f"(limit {stop_after_watchdog_limit_s} s); stopped at x {x.encoder}, z {z.encoder} "
                f"(target 1000)"
            )
        oht.move_to(0, 0)
        x, z = oht.wait_settled(0, 0, settle_timeout_s)
        say(f"returned: x {x.encoder}, z {z.encoder}")
        return ok and x.encoder == 0 and z.encoder == 0


def phase_cable():
    print(
        f"\n== cable {stamp()}: HANDS-ON, pull the X (SLAN_1, .140) network cable while X moves"
    )
    oht = TwoAxis(x_host, z_host)
    oht.open()
    try:
        if not check_home(oht):
            return False
        last_target = None
        lost_at = None
        deadline = time.monotonic() + cable_wait_s
        while lost_at is None and time.monotonic() < deadline:
            for target in (cable_far, 0):
                try:
                    oht.move_to(target, 0)
                    last_target = target
                    say(f"X moving to {target}")
                    oht.wait_settled(target, 0, settle_timeout_s)
                except ConnectionLost as error:
                    lost_at = time.monotonic()
                    say(f"caller got ConnectionLost: {error}")
                    break
        if lost_at is None:
            say("[FAIL] no cable pull seen")
            return False
        say(f"last target sent to X: {last_target}; waiting for the cable to come back")
        while True:
            try:
                x = oht.x.status()
                break
            except ConnectionLost:
                if time.monotonic() - lost_at > cable_wait_s:
                    say("[FAIL] X did not come back")
                    return False
        say(
            f"X back after {time.monotonic() - lost_at:.1f} s: cmd {x.commanded} enc {x.encoder} spd {x.encoder_speed}"
        )
        first = x
        t_end = time.monotonic() + still_check_s
        moved = False
        while time.monotonic() < t_end:
            x = oht.x.status()
            moved |= x.encoder != first.encoder or x.moving
        z = oht.z.status()
        ok = not moved and not first.moving and abs(z.encoder) <= 1
        say(
            f"[{'PASS' if ok else 'FAIL'}] after reconnecting X stood at {first.encoder} for "
            f"{still_check_s:.0f} s (moved: {moved}); last target {last_target}; "
            f"watchdog trips {oht.watchdog_trips}; Z at {z.encoder}"
        )
        oht.move_to(0, 0)
        x, z = oht.wait_settled(0, 0, settle_timeout_s)
        say(f"returned: x {x.encoder}, z {z.encoder}")
        return ok
    finally:
        oht.close()


class CutProxy:
    """Relay 127.0.0.1:<port> -> X box that can black-hole the link.

    While cut, bytes in both directions are dropped and new connections
    are accepted but never answered, as when the cable is out. When the
    driver drops its socket the relay closes its upstream too, so the box
    (one client at a time) is free for the reconnect.
    """

    def __init__(self, host, port=4001):
        self.upstream = (host, port)
        self.cut = threading.Event()
        self.server = socket.socket()
        self.server.bind(("127.0.0.1", 0))
        self.server.listen(4)
        self.port = self.server.getsockname()[1]
        self.running = True
        threading.Thread(target=self._serve, daemon=True).start()

    def close(self):
        self.running = False
        self.server.close()

    def _serve(self):
        while self.running:
            try:
                client, _ = self.server.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(client,), daemon=True).start()

    def _handle(self, client):
        if self.cut.is_set():
            # Silent until the driver gives up on this socket.
            with client:
                while client.recv(4096):
                    pass
            return
        upstream = socket.create_connection(self.upstream, timeout=3)
        upstream.settimeout(None)
        done = threading.Event()

        def pump(src, dst):
            try:
                while True:
                    data = src.recv(4096)
                    if not data:
                        break
                    if not self.cut.is_set():
                        dst.sendall(data)
            except OSError:
                pass
            done.set()

        threading.Thread(target=pump, args=(client, upstream), daemon=True).start()
        threading.Thread(target=pump, args=(upstream, client), daemon=True).start()
        done.wait()
        for sock in (client, upstream):
            try:
                sock.close()
            except OSError:
                pass


def soft_cut_case(oht, proxy, cut_s):
    """Cut X for cut_s during a 0 -> +1800 move; return (ok, last X target)."""
    say(f"-- cut of {cut_s:.0f} s (driver connect budget 20 s)")
    oht.move_to(cable_far, 0)
    # Act as a live caller until the cut; the 20:03 run slept here and
    # the watchdog stopped X before the link was cut.
    until = time.monotonic() + 2.0
    while time.monotonic() < until:
        oht.keep_moving()
        time.sleep(0.05)
    before = oht.x.status()
    say(f"X before the cut: enc {before.encoder} spd {before.encoder_speed}")
    proxy.cut.set()
    cut_at = time.monotonic()
    # The caller may be blocked inside the driver, so a timer ends the cut.
    threading.Timer(cut_s, proxy.cut.clear).start()
    say("link cut")
    lost = None
    try:
        oht.wait_settled(cable_far, 0, settle_timeout_s + cut_s)
    except (ConnectionLost, TimeoutError) as error:
        lost = error
        say(
            f"caller got {type(error).__name__} after {time.monotonic() - cut_at:.1f} s: {error}"
        )
    while proxy.cut.is_set():
        time.sleep(0.05)
    say(
        f"link back after {time.monotonic() - cut_at:.1f} s; watchdog trips {oht.watchdog_trips}"
    )
    while True:
        try:
            first = oht.x.status()
            break
        except ConnectionLost:
            say("X not back yet")
    say(
        f"X after the cut: cmd {first.commanded} enc {first.encoder} spd {first.encoder_speed}"
    )
    t_end = time.monotonic() + still_check_s
    moved = False
    while time.monotonic() < t_end:
        x = oht.x.status()
        moved |= x.encoder != first.encoder or x.moving
    within = 0 <= first.encoder <= cable_far
    ok = not moved and not first.moving and within
    say(
        f"[{'PASS' if ok else 'FAIL'}] cut {cut_s:.0f} s: X still at {first.encoder} for "
        f"{still_check_s:.0f} s (moved: {moved}), never past {cable_far}: {within}, "
        f"caller error: {type(lost).__name__ if lost else 'none'}"
    )
    oht.move_to(0, 0)
    x, z = oht.wait_settled(0, 0, settle_timeout_s)
    say(f"returned: x {x.encoder}, z {z.encoder}")
    return ok and x.encoder == 0


def phase_softcut():
    print(f"\n== softcut {stamp()}: X through a relay that cuts the link mid-move")
    proxy = CutProxy(x_host)

    def factory(host, node):
        if host == x_host:
            return Connection("127.0.0.1", node, port=proxy.port)
        return Connection(host, node)

    oht = TwoAxis(x_host, z_host, connection_factory=factory)
    oht.open()
    try:
        if not check_home(oht):
            return False
        short = soft_cut_case(oht, proxy, 10.0)
        long = soft_cut_case(oht, proxy, 30.0)
        return short and long
    finally:
        oht.close()
        proxy.close()


second_program = f"""
import sys
sys.path.insert(0, {str(src)!r})
from aic_driver import BoxBusy, TwoAxis
try:
    TwoAxis({x_host!r}, {z_host!r}).open()
    print("SECOND: opened (not expected)")
except BoxBusy as error:
    print(f"SECOND: BoxBusy: {{error}}")
except Exception as error:
    print(f"SECOND: other error {{type(error).__name__}}: {{error}}")
"""


def phase_second():
    print(f"\n== second {stamp()}: a second program tries to open the boxes")
    with TwoAxis(x_host, z_host) as oht:
        if not check_home(oht):
            return False
        other = subprocess.Popen(
            [sys.executable, "-I", "-c", second_program],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        moves_ok = True
        while other.poll() is None:
            for target in (500, 0):
                oht.move_to(target, target)
                x, z = oht.wait_settled(target, target, settle_timeout_s)
                moves_ok &= x.encoder == target and z.encoder == target
                say(f"first program -> {target}: x {x.encoder}, z {z.encoder}")
        output = other.stdout.read().strip()
        for line in output.splitlines():
            say(line)
        busy = "SECOND: BoxBusy" in output
        ok = busy and moves_ok
        say(
            f"[{'PASS' if ok else 'FAIL'}] second program refused: {busy}; first kept moving: {moves_ok}"
        )
        return ok


def phase_long(long_min, pause_min):
    print(
        f"\n== long {stamp()}: {long_min} min moves, {pause_min} min pause, {long_min} min moves"
    )
    moves = 0
    with TwoAxis(x_host, z_host) as oht:
        if not check_home(oht):
            return False
        for part in ("before", "pause", "after"):
            if part == "pause":
                say(f"pausing {pause_min} min with the connections open")
                time.sleep(pause_min * 60)
                show(oht, "after pause")
                continue
            end = time.monotonic() + long_min * 60
            while time.monotonic() < end:
                for target in (1000, 0):
                    oht.move_to(target, target)
                    x, z = oht.wait_settled(target, target, settle_timeout_s)
                    moves += 1
                    if x.encoder != target or z.encoder != target:
                        say(
                            f"[FAIL] move {moves} -> {target}: x {x.encoder}, z {z.encoder}"
                        )
                        return False
            say(f"{part}: {moves} moves so far, all at target")
        show(oht, "end")
        reconnects = [a.connection.reconnect_count for a in oht.axes]
        say(
            f"[PASS] {moves} moves, no exception; reconnects x {reconnects[0]} z {reconnects[1]}"
        )
        return True


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--phases",
        nargs="+",
        default=["sync"],
        choices=["sync", "watchdog", "cable", "softcut", "second", "long"],
    )
    p.add_argument("--count", type=int, default=20)
    p.add_argument("--long-min", type=float, default=10.0)
    p.add_argument("--pause-min", type=float, default=10.0)
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()
    logging.basicConfig(
        level=logging.INFO,
        format="  %(asctime)s %(name)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} aic_driver stage 2b check {args.phases}"
    )
    if not args.execute:
        with TwoAxis(x_host, z_host) as oht:
            show(oht, "dry")
        return 0
    results = {}
    for phase in args.phases:
        try:
            if phase == "sync":
                results[phase] = phase_sync(args.count)
            elif phase == "watchdog":
                results[phase] = phase_watchdog()
            elif phase == "softcut":
                results[phase] = phase_softcut()
            elif phase == "cable":
                results[phase] = phase_cable()
            elif phase == "second":
                results[phase] = phase_second()
            else:
                results[phase] = phase_long(args.long_min, args.pause_min)
        except Exception as error:
            say(f"[FAIL] {phase}: {type(error).__name__}: {error}")
            results[phase] = False
            break
    print(
        "\n" + ", ".join(f"{k}: {'PASS' if v else 'FAIL'}" for k, v in results.items())
    )
    print("ALL PASS" if results and all(results.values()) else "SOME FAILED")
    return 0 if results and all(results.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
