# Probe for issue #39: can one AiC-D axis follow a steady ramp with position
# overrides alone, at one fixed move speed, so that no restart is ever needed?
# Starts one move at --speed with Axis.steer, then every 50 ms moves the
# target --rate pps further and overrides the goal to target + --lead. After
# --ramp-s the target holds for --hold-s. Logs target, commanded position and
# speed, encoder; prints lag during the ramp, the largest commanded speed
# change and the overshoot past the final target. Stops at once if the
# encoder leaves start..end + 100. Lifetime: issue #39 bring-up.
#
# --strategy override (A, tried on Z): the move speed stays --speed and only
# the goal changes. --strategy speed (B, tried on X): one move, the goal
# target + --lead, and the speed register 0x0004 rewritten every cycle to
# rate + 4 * (target - commanded), within 20..--speed; the #31 bench run
# (2026-12-16) saw speed changes mixed with overrides overshoot.
#
# Usage: python claude_test/aic_d_override_track_probe.py 192.168.1.141 --lead 20
import argparse
import time

from aic_driver import axis as axis_module
from aic_driver import modbus
from aic_driver.axis import Axis
from aic_driver.connection import Connection

parser = argparse.ArgumentParser()
parser.add_argument("host")
parser.add_argument("--speed", type=int, default=500, help="fixed move speed")
parser.add_argument("--rate", type=float, default=250.0, help="ramp pps")
parser.add_argument("--ramp-s", type=float, default=4.0)
parser.add_argument("--hold-s", type=float, default=1.5)
parser.add_argument("--lead", type=int, default=20, help="goal past target")
parser.add_argument("--period", type=float, default=0.05)
parser.add_argument("--strategy", choices=("override", "speed"), default="override")
parser.add_argument("--accel", type=int, default=None, help="start pps^2")
parser.add_argument(
    "--adaptive-lead",
    action="store_true",
    help="lead = stopping distance at the commanded speed + --lead",
)
args = parser.parse_args()

margin = 100
if args.accel:
    axis_module.steer_accel_pps2 = args.accel
with Connection(args.host, keepalive_s=0) as link:
    first = Axis(link, -(10**9), 10**9, name="probe").status()
    start = first.encoder
    end = start + round(args.rate * args.ramp_s)
    axis = Axis(link, start - margin, end + margin, name="z")
    print(
        f"start {start}, ramp to {end} at {args.rate} pps, move speed "
        f"{args.speed}, lead {args.lead}, strategy {args.strategy}"
    )
    gain = 4.0
    started = False
    rows = []
    t0 = time.monotonic()
    result = "done"
    try:
        while True:
            now_s = time.monotonic() - t0
            if now_s > args.ramp_s + args.hold_s:
                break
            target = start + round(args.rate * min(now_s, args.ramp_s))
            lead = args.lead
            if args.adaptive_lead and rows:
                v = rows[-1][3]
                lead += round(v * v / (2 * axis_module.steer_decel_pps2))
            goal = target if now_s >= args.ramp_s else target + lead
            goal = min(goal, end)
            s = axis.status()
            rows.append((now_s, target, s.commanded, s.commanded_speed, s.encoder))
            if not start - margin <= s.encoder <= end + margin:
                axis.stop(immediate=True)
                result = "GUARD: left the range, stopped"
                break
            if s.fault:
                axis.stop()
                result = f"fault 0x{s.fault:04X}"
                break
            if args.strategy == "override":
                axis.steer(goal, args.speed, s)
            else:
                wanted = args.rate if now_s < args.ramp_s else 0.0
                speed = wanted + gain * (target - s.commanded)
                speed = round(max(20, min(args.speed, abs(speed))))
                if not started:
                    axis.steer(goal, speed, s)
                    started = True
                else:
                    link.write_repeatable(
                        modbus.build_write_registers(
                            link.node, 0x0004, modbus.split32(speed)
                        )
                    )
                    axis.steer(goal, speed, axis.status())
            time.sleep(max(0.0, args.period - (time.monotonic() - t0 - now_s)))
    except BaseException:
        axis.stop(immediate=True)
        raise
    time.sleep(0.5)
    final = axis.status()
for t, target, cmd, spd, enc in rows[::4]:
    print(
        f"{t:5.2f} target {target:6d} cmd {cmd:6d} spd {spd:4d} enc {enc:6d} lag {target - enc:5d}"
    )
ramp = [r for r in rows if 1.0 <= r[0] <= args.ramp_s]
lags = [r[1] - r[4] for r in ramp]
speeds = [r[3] for r in ramp]
peak = max(r[4] for r in rows + [(0, 0, 0, 0, final.encoder)])
print(
    f"{result}: ramp lag {min(lags)}..{max(lags)} pulses "
    f"({min(lags) / 25:.2f}..{max(lags) / 25:.2f} mm), ramp speed "
    f"{min(speeds)}..{max(speeds)} pps, peak encoder {peak} "
    f"(overshoot {peak - end:+d}), final encoder {final.encoder} "
    f"(target {end}), stalls (speed 0 in ramp) "
    f"{sum(1 for v in speeds if v == 0)} reads"
)
