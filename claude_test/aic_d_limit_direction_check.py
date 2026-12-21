# Half-turn direction check of one AiC-D axis with limit sensors (issue #33).
# Moves from the current position by --pulses (default +250 = half a turn)
# at a low speed, logging encoder and limit bits every 50 ms, and stops at
# once if the encoder goes beyond the move plus a margin. It does not
# return to the start. Lifetime: limit-sensor bring-up, 2026-12.
#
# Usage: python claude_test/aic_d_limit_direction_check.py 192.168.1.141 --pulses 250
import argparse
import time

from aic_driver.axis import Axis, Profile
from aic_driver.connection import Connection

guard_margin = 50  # pulses beyond the move before the immediate stop
poll_s = 0.05

parser = argparse.ArgumentParser()
parser.add_argument("host")
parser.add_argument("--pulses", type=int, default=250)
parser.add_argument("--speed", type=int, default=100)
parser.add_argument("--timeout", type=float, default=10.0)
parser.add_argument("--target", type=int, default=None, help="absolute target")
parser.add_argument("--print-every", type=float, default=0.0)
args = parser.parse_args()


def limits(s):
    # 0x03F3 bit 3/4: hardware limit +/-.
    return s.limit_bits >> 3 & 1, s.limit_bits >> 4 & 1


with Connection(args.host, keepalive_s=0) as link:
    start = Axis(link, -(10**9), 10**9, name="probe").status()
    target = start.encoder + args.pulses if args.target is None else args.target
    guard = abs(target - start.encoder) + guard_margin
    axis = Axis(
        link,
        min(start.encoder, target) - guard_margin,
        max(start.encoder, target) + guard_margin,
        max_speed_pps=args.speed,
        name="axis",
    )
    print(
        f"start encoder {start.encoder}, commanded {start.commanded}, "
        f"HW+ {limits(start)[0]}, HW- {limits(start)[1]}, "
        f"fault 0x{start.fault:04X}, servo {start.servo_on}"
    )
    print(f"target {target} at {args.speed} pps")
    profile = Profile(start_pps=min(50, args.speed), max_pps=args.speed)
    axis.move_to(target, profile)
    t0 = time.monotonic()
    last = None
    printed_at = -1e9
    result = "timeout"
    try:
        while time.monotonic() - t0 < args.timeout:
            s = axis.status()
            row = (s.encoder, s.commanded_speed, *limits(s), s.fault)
            now_s = time.monotonic() - t0
            flags_changed = last is None or row[2:] != last[2:]
            if row != last and (
                flags_changed or now_s - printed_at >= args.print_every
            ):
                printed_at = now_s
                print(
                    f"{time.monotonic() - t0:6.2f} enc {s.encoder:7d} "
                    f"cmd {s.commanded:7d} spd {s.commanded_speed:5d} "
                    f"HW+ {limits(s)[0]} HW- {limits(s)[1]} "
                    f"fault 0x{s.fault:04X}"
                )
                last = row
            if abs(s.encoder - start.encoder) > guard:
                axis.stop(immediate=True)
                result = "GUARD: beyond the move, stopped immediately"
                break
            if s.fault:
                axis.stop()
                result = f"fault 0x{s.fault:04X}, stopped"
                break
            if not s.moving and time.monotonic() - t0 > 0.3:
                result = "settled"
                break
            time.sleep(poll_s)
        else:
            axis.stop()
    except BaseException:
        axis.stop(immediate=True)
        raise
    end = axis.status()
    print(
        f"{result}: encoder {start.encoder} -> {end.encoder} "
        f"(moved {end.encoder - start.encoder:+d}), "
        f"HW+ {limits(end)[0]}, HW- {limits(end)[1]}"
    )
