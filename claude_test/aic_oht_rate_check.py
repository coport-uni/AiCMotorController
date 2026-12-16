# Control-rate check for issue #31: a LeRobot-style loop (get_observation, then send_action) at a fixed rate on both axes, 0 -> +10 mm -> 0 with a new target every frame. Keep until stage 5.
"""Usage: python claude_test/aic_oht_rate_check.py [--hz 20] [--mode reuse|read|both]

Motion stays within one turn each way (+-500 pulses); soft limit 12 mm.
"""

import argparse
import logging
import statistics
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "packages" / "aic_driver" / "src"))
sys.path.insert(0, str(root / "packages" / "lerobot_robot_aic_oht" / "src"))

from aic_driver import two_axis  # noqa: E402
from lerobot_robot_aic_oht import AicOHT, AicOHTConfig  # noqa: E402

peak_mm = 9.0
ramp_s = 4.0
hold_s = 0.5
# Independent of the driver: stop at once if an axis is seen past this.
guard_mm = 10.5
pulses_per_mm = 50


def pct(values, p):
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * p))]


def trajectory(t):
    """0 -> +peak -> 0 -> -peak -> 0, each leg ramp_s, holds hold_s."""
    legs = [(0.0, peak_mm), (peak_mm, 0.0), (0.0, -peak_mm), (-peak_mm, 0.0)]
    for begin, finish in legs:
        if t < ramp_s:
            return begin + (finish - begin) * t / ramp_s
        t -= ramp_s
        if t < hold_s:
            return finish
        t -= hold_s
    return 0.0


def run(hz, mode):
    two_axis.status_reuse_s = -1.0 if mode == "read" else 0.1
    motion = "track" if mode == "track" else "move"
    config = AicOHTConfig(
        x_ip="192.168.1.140", z_ip="192.168.1.141", soft_limit_mm=12.0, motion=motion
    )
    robot = AicOHT(config)
    robot.connect()
    period = 1.0 / hz
    total_s = 4 * (ramp_s + hold_s) + 0.5
    frames = int(total_s * hz)
    obs_ms, act_ms, busy_ms, starts, peak = [], [], [], [], {"x": 0.0, "z": 0.0}
    lag = []
    prev_target = 0.0
    try:
        start = time.perf_counter()
        for i in range(frames):
            due = start + i * period
            now = time.perf_counter()
            if due > now:
                time.sleep(due - now)
            t0 = time.perf_counter()
            starts.append(t0)
            obs = robot.get_observation()
            if max(abs(obs["x.pos"]), abs(obs["z.pos"])) > guard_mm:
                robot.oht.stop(immediate=True)
                raise RuntimeError(f"guard: {obs} beyond {guard_mm} mm")
            t1 = time.perf_counter()
            target = trajectory(i * period)
            robot.send_action({"x.pos": target, "z.pos": target})
            t2 = time.perf_counter()
            obs_ms.append((t1 - t0) * 1000)
            act_ms.append((t2 - t1) * 1000)
            busy_ms.append((t2 - t0) * 1000)
            for axis in ("x", "z"):
                peak[axis] = max(peak[axis], abs(obs[f"{axis}.pos"]))
                lag.append(abs(prev_target - obs[f"{axis}.pos"]))
            prev_target = target
    finally:
        trips = robot.oht.watchdog_trips
        robot.disconnect()
    gaps = [(b - a) * 1000 for a, b in zip(starts, starts[1:])]
    rate = (len(starts) - 1) / (starts[-1] - starts[0])
    robot.connect()
    x_status, z_status = robot.oht.status()
    robot.disconnect()
    print(
        f"== mode {mode}, asked {hz} Hz, {frames} frames ({time.strftime('%H:%M:%S')})"
    )
    print(
        f"  achieved loop rate {rate:.2f} Hz; frame gap median {statistics.median(gaps):.1f} p95 {pct(gaps, 0.95):.1f} max {max(gaps):.1f} ms"
    )
    print(
        f"  get_observation median {statistics.median(obs_ms):.1f} p95 {pct(obs_ms, 0.95):.1f} max {max(obs_ms):.1f} ms"
    )
    print(
        f"  send_action     median {statistics.median(act_ms):.1f} p95 {pct(act_ms, 0.95):.1f} max {max(act_ms):.1f} ms"
    )
    print(
        f"  busy per frame  median {statistics.median(busy_ms):.1f} p95 {pct(busy_ms, 0.95):.1f} max {max(busy_ms):.1f} ms (max rate ~{1000 / statistics.median(busy_ms):.0f} Hz)"
    )
    print(
        f"  tracking error (last target vs observation) max {max(lag):.2f} mm, median {statistics.median(lag):.2f} mm"
    )
    print(
        f"  observed peak x {peak['x']:.2f} z {peak['z']:.2f} mm (expected about {peak_mm:.2f})"
    )
    print(
        f"  final encoder x {x_status.encoder} z {z_status.encoder} pulses; commanded x {x_status.commanded} z {z_status.commanded}; watchdog trips {trips}"
    )
    ok = abs(x_status.encoder) <= 1 and abs(z_status.encoder) <= 1 and rate >= 0.95 * hz
    print(f"  {'PASS' if ok else 'FAIL'} (final within 1 pulse, rate >= 95 % of asked)")
    return ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hz", type=float, default=20.0)
    parser.add_argument(
        "--mode", choices=["track", "reuse", "read", "both"], default="track"
    )
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.WARNING, format="  log %(levelname)s %(name)s: %(message)s"
    )
    modes = ["read", "reuse"] if args.mode == "both" else [args.mode]
    results = [run(args.hz, mode) for mode in modes]
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
