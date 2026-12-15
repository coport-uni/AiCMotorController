"""Bench check of packages/aic_driver on both motors (stage 2a, issue #23).

Phases, each printed with a timestamp:
  move     Both axes 0 -> +500 -> 0 through TwoAxis; encoder within +-1.
  cold     Close both connections, wait --idle-min with no traffic,
           then open again (SLAN_2 drops out here) and move both axes
           +250 -> 0. The caller must see no error.
  warm     Keep both connections open with the keep-alive for
           --idle-min, then move both axes +250 -> 0.
Limits come from the driver: soft limit +-2000 pulses, 250 pps profile.
Without --execute only the status of both axes is read.

Usage:
    python claude_test/aic_driver_hw_check.py --phases move cold warm --execute
"""

import argparse
import logging
import sys
import time
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "packages" / "aic_driver" / "src")
)

from aic_driver import TwoAxis  # noqa: E402

settle_timeout_s = 10.0


def stamp():
    return time.strftime("%H:%M:%S")


def show(oht, label):
    for axis, s in zip(oht.axes, oht.status()):
        print(
            f"  {stamp()} {label} {axis.name}: cmd={s.commanded} enc={s.encoder} "
            f"fault=0x{s.fault:04X} servo={s.servo_on} inpos={s.in_position} "
            f"reconnects={axis.connection.reconnect_count}"
        )


def round_trip(oht, distance, label):
    ok = True
    for target in (distance, 0):
        t0 = time.perf_counter()
        oht.move_to(target, target)
        # TwoAxis.wait_settled feeds the stage 2b watchdog while waiting.
        for axis, s in zip(
            oht.axes, oht.wait_settled(target, target, settle_timeout_s)
        ):
            err = s.encoder - target
            good = abs(err) <= 1
            ok &= good
            print(
                f"  {stamp()} [{'PASS' if good else 'FAIL'}] {label} {axis.name} -> {target}: "
                f"encoder {s.encoder}, error {err:+d}, {time.perf_counter() - t0:.2f} s"
            )
    return ok


def phase_move():
    print(f"\n== move {stamp()}")
    with TwoAxis("192.168.1.140", "192.168.1.141") as oht:
        show(oht, "start")
        return round_trip(oht, 500, "move")


def phase_cold(idle_s):
    print(f"\n== cold {stamp()}: closed, idle {idle_s:.0f} s")
    time.sleep(idle_s)
    oht = TwoAxis("192.168.1.140", "192.168.1.141")
    for axis in oht.axes:
        t0 = time.perf_counter()
        axis.connection.open()
        print(
            f"  {stamp()} open {axis.name} ({axis.connection.host}): {time.perf_counter() - t0:.2f} s"
        )
    try:
        show(oht, "after idle")
        return round_trip(oht, 250, "cold")
    finally:
        oht.close()


def phase_warm(idle_s):
    print(f"\n== warm {stamp()}: open with keep-alive, idle {idle_s:.0f} s")
    with TwoAxis("192.168.1.140", "192.168.1.141") as oht:
        show(oht, "start")
        time.sleep(idle_s)
        show(oht, "after idle")
        ok = round_trip(oht, 250, "warm")
        show(oht, "end")
        return ok


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--phases", nargs="+", default=["move"], choices=["move", "cold", "warm"]
    )
    p.add_argument("--idle-min", type=float, default=10.0)
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()
    logging.basicConfig(
        level=logging.INFO,
        format="  %(asctime)s %(name)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} aic_driver hardware check {args.phases}"
    )
    if not args.execute:
        with TwoAxis("192.168.1.140", "192.168.1.141") as oht:
            show(oht, "dry")
        return 0
    results = {}
    for phase in args.phases:
        if phase == "move":
            results[phase] = phase_move()
        elif phase == "cold":
            results[phase] = phase_cold(args.idle_min * 60)
        else:
            results[phase] = phase_warm(args.idle_min * 60)
    print(
        "\n" + ", ".join(f"{k}: {'PASS' if v else 'FAIL'}" for k, v in results.items())
    )
    print("ALL PASS" if all(results.values()) else "SOME FAILED")
    return 0 if all(results.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
