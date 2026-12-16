"""Watched probe (stage 4 item 1, #29): what does a position override do when
its new target lies behind a running move?

On one axis at a time: start an absolute move 0 -> +1000 at 250 pps, wait
1 s (about +200), then move_to(+100) while it still runs, which aic_driver
sends as target register + override coil (0x001C). Every reading is printed
until the axis rests, then it returns to 0. Limits: aic_driver soft limit
+-2000, start within 10 pulses of 0.

Usage:
    python claude_test/aic_d_override_reverse_probe.py --execute
"""

import argparse
import sys
import time
from pathlib import Path

src = Path(__file__).resolve().parents[1] / "packages" / "aic_driver" / "src"
sys.path.insert(0, str(src))

from aic_driver import Axis, Connection  # noqa: E402

hosts = {"x": "192.168.1.140", "z": "192.168.1.141"}
first_target = 1000
reverse_target = 100
run_before_s = 1.0
watch_s = 6.0


def probe(name, host):
    print(f"\n== {name} ({host}) {time.strftime('%H:%M:%S')}")
    with Connection(host) as connection:
        axis = Axis(connection, -2000, 2000, name=name)
        s = axis.status()
        if abs(s.encoder) > 10:
            print(f"  refused: not near 0 ({s.encoder})")
            return False
        axis.move_to(first_target)
        t0 = time.monotonic()
        time.sleep(run_before_s)
        before = axis.status()
        print(
            f"  before override: cmd {before.commanded} enc {before.encoder} cmd_spd {before.commanded_speed}"
        )
        coil = axis.prepare_move(reverse_target)
        axis.start_move(coil)
        print(
            f"  sent target {reverse_target} with coil 0x{coil:04X} at {time.monotonic() - t0:.2f} s"
        )
        rows = []
        while time.monotonic() - t0 < run_before_s + watch_s:
            s = axis.status()
            rows.append((time.monotonic() - t0, s))
            if (
                len(rows) > 5
                and not s.moving
                and all(not r.moving for _, r in rows[-5:])
            ):
                break
        for t, s in rows:
            print(
                f"  {t:5.2f}s cmd {s.commanded:5d} enc {s.encoder:5d} cmd_spd {s.commanded_speed:5d} enc_spd {s.encoder_speed:5d} inpos {s.in_position} fault 0x{s.fault:04X}"
            )
        end = rows[-1][1]
        peak = max(r.commanded for _, r in rows)
        print(
            f"  [INFO] {name}: peak cmd {peak}, rest at cmd {end.commanded} enc {end.encoder}; "
            f"{'reversed to the new target' if end.commanded == reverse_target else 'did NOT end at the new target'}"
        )
        axis.move_to(0)
        back = axis.wait_settled(0, 15.0)
        print(f"  returned: enc {back.encoder}")
        return back.encoder == 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--axes", nargs="+", default=["x", "z"], choices=["x", "z"])
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} override reverse probe {args.axes}")
    if not args.execute:
        print("Dry run, nothing sent.")
        return 0
    ok = all([probe(a, hosts[a]) for a in args.axes])
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
