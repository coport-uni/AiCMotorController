"""Bench check of the stage 3 criteria for the aic_oht LeRobot plugin (issue #27).

Run with the repository's .venv (LeRobot 0.7.0 from external/lerobot and
the plugin installed editable). Phases, each judged by the encoders read
through aic_driver directly, before and after:
  type     `lerobot-calibrate --robot.type=aic_oht ...` (LeRobot unmodified)
           runs to the end; encoder change 0.
  observe  connect() and 60 s of get_observation() at 10 Hz; encoder
           change 0 and every observation equal to the first.
  move     send_action to x +10 mm and back, then z, each followed by
           observations until at rest; the observation at rest matches
           the encoder within 1 pulse (10.00 mm = 500 pulses).
  refuse   first action 20 mm away: StartPoseError, encoder change 0.
Both axes must start within 10 pulses of 0. Without --execute only the
status is read.

Usage:
    .venv/Scripts/python.exe claude_test/aic_oht_stage3_check.py --phases type observe move refuse --execute
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path

from aic_driver import TwoAxis
from lerobot_robot_aic_oht import AicOHT, AicOHTConfig, StartPoseError

x_ip, z_ip = "192.168.1.140", "192.168.1.141"
observe_s = 60.0
observe_period_s = 0.1
move_mm = 10.0
refuse_mm = 20.0
home_tolerance = 10
settle_timeout_s = 10.0
per_mm = AicOHTConfig(x_ip=x_ip, z_ip=z_ip).pulses_per_mm


def stamp():
    return time.strftime("%H:%M:%S")


def say(text):
    print(f"  {stamp()} {text}", flush=True)


def encoders(label):
    """Read both encoders over a short connection of their own."""
    with TwoAxis(x_ip, z_ip, watchdog_s=0) as oht:
        x, z = oht.status()
    say(f"encoders {label}: x {x.encoder}, z {z.encoder}")
    return x.encoder, z.encoder


def make_robot():
    return AicOHT(AicOHTConfig(x_ip=x_ip, z_ip=z_ip, id="bench"))


def phase_type():
    print(f"\n== type {stamp()}: lerobot-calibrate --robot.type=aic_oht")
    before = encoders("before")
    exe = Path(sys.executable).with_name("lerobot-calibrate.exe")
    if not exe.exists():
        exe = Path(sys.executable).with_name("lerobot-calibrate")
    command = [
        str(exe),
        "--robot.type=aic_oht",
        f"--robot.x_ip={x_ip}",
        f"--robot.z_ip={z_ip}",
        "--robot.id=bench",
    ]
    say("running: " + " ".join(command[1:]))
    done = subprocess.run(command, capture_output=True, text=True, timeout=120)
    for line in (done.stdout + done.stderr).strip().splitlines()[-8:]:
        say(f"| {line}")
    after = encoders("after")
    ok = done.returncode == 0 and before == after
    say(
        f"[{'PASS' if ok else 'FAIL'}] exit code {done.returncode}; encoder change x {after[0] - before[0]:+d}, z {after[1] - before[1]:+d}"
    )
    return ok


def phase_observe():
    print(
        f"\n== observe {stamp()}: connect() and {observe_s:.0f} s of get_observation()"
    )
    before = encoders("before")
    robot = make_robot()
    robot.connect()
    try:
        first = robot.get_observation()
        say(f"first observation {first}")
        count, changed = 1, 0
        end = time.monotonic() + observe_s
        while time.monotonic() < end:
            time.sleep(observe_period_s)
            obs = robot.get_observation()
            count += 1
            changed += obs != first
    finally:
        robot.disconnect()
    after = encoders("after")
    ok = changed == 0 and before == after
    say(
        f"[{'PASS' if ok else 'FAIL'}] {count} observations, {changed} differed from the first; encoder change x {after[0] - before[0]:+d}, z {after[1] - before[1]:+d}"
    )
    return ok


def wait_rest(robot, target):
    """Observe until the observation stays at target for 0.5 s."""
    end = time.monotonic() + settle_timeout_s
    steady_since = None
    while time.monotonic() < end:
        robot.send_action(target)  # Same target: only feeds the watchdog.
        obs = robot.get_observation()
        if obs == target:
            steady_since = steady_since or time.monotonic()
            if time.monotonic() - steady_since >= 0.5:
                return obs
        else:
            steady_since = None
        time.sleep(0.05)
    return robot.get_observation()


def phase_move():
    print(f"\n== move {stamp()}: send_action x then z to +{move_mm:.0f} mm and back")
    start = encoders("before")
    if max(abs(v) for v in start) > home_tolerance:
        say("refused: axes not near 0")
        return False
    robot = make_robot()
    robot.connect()
    ok = True
    try:
        for axis in ("x", "z"):
            for value in (move_mm, 0.0):
                target = {"x.pos": 0.0, "z.pos": 0.0}
                target[f"{axis}.pos"] = value
                sent = robot.send_action(target)
                obs = wait_rest(robot, target)
                x, z = robot.oht.status()
                raw = {"x.pos": x.encoder, "z.pos": z.encoder}
                good = all(
                    abs(obs[k] * per_mm - raw[k]) <= 1
                    and abs(raw[k] - target[k] * per_mm) <= 1
                    for k in target
                )
                ok &= good and sent == target
                say(
                    f"[{'PASS' if good else 'FAIL'}] {axis} -> {value:+.0f} mm: sent {sent}, observation {obs}, encoder x {x.encoder} z {z.encoder}"
                )
    finally:
        robot.disconnect()
    end = encoders("after")
    ok &= end == (0, 0)
    return ok


def phase_refuse():
    print(f"\n== refuse {stamp()}: first action {refuse_mm:.0f} mm away")
    before = encoders("before")
    robot = make_robot()
    robot.connect()
    refused = False
    try:
        try:
            robot.send_action({"x.pos": refuse_mm, "z.pos": 0.0})
        except StartPoseError as error:
            refused = True
            say(f"StartPoseError: {error}")
        time.sleep(1.0)
    finally:
        robot.disconnect()
    after = encoders("after")
    ok = refused and before == after
    say(
        f"[{'PASS' if ok else 'FAIL'}] refused: {refused}; encoder change x {after[0] - before[0]:+d}, z {after[1] - before[1]:+d}"
    )
    return ok


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--phases",
        nargs="+",
        default=["type"],
        choices=["type", "observe", "move", "refuse"],
    )
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} aic_oht stage 3 check {args.phases}")
    if not args.execute:
        encoders("dry")
        return 0
    results = {}
    phases = {
        "type": phase_type,
        "observe": phase_observe,
        "move": phase_move,
        "refuse": phase_refuse,
    }
    for phase in args.phases:
        try:
            results[phase] = phases[phase]()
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
