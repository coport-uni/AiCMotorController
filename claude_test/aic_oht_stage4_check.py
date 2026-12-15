"""Bench check of the stage 4 criteria: motion through LeRobot commands (issue #29).

Run with the repository's .venv. Episodes are generated with
LeRobotDataset.create into --data-root (an English path). Phases:
  episodes   Write the episodes only; no hardware.
  api        4a: make_robot_from_config() + send_action(): X +10 mm and back,
             then Z, then both. Encoder +500 and back to 0 within 1 pulse; the
             idle axis stays at 0.
  replay     4b: the real `lerobot-replay` command on the round-trip episode
             (X then Z +10 mm and back). Exit code 0, final encoder 0. Then
             the same entry point (lerobot_replay.main) in a child process
             with get_observation logged, for the peak: +500 within 1 pulse.
  limit      4c: target 50 mm, beyond the 40 mm soft limit, through the API
             and through lerobot-replay. Both rest at 2000 pulses within 1.
  interrupt  4d: KeyboardInterrupt in the replay's main thread (what Ctrl-C
             raises) 6 s after the first send_action. Commanded speed 0 within 0.5 s
             of the interrupt.
Both axes must start within 10 pulses of 0. Speed: the driver profile,
250 pps (30 rpm).

Usage:
    .venv/Scripts/python.exe claude_test/aic_oht_stage4_check.py --phases episodes api replay limit interrupt --execute
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from aic_driver import TwoAxis
from lerobot.robots.utils import make_robot_from_config
from lerobot_robot_aic_oht import AicOHTConfig

x_ip, z_ip = "192.168.1.140", "192.168.1.141"
fps = 10
# 4 mm/s, below the 5 mm/s of 250 pps at 50 pulses per mm.
ramp_mm_per_frame = 0.4
hold_frames = 10
move_mm = 10.0
beyond_mm = 50.0
home_tolerance = 10
settle_timeout_s = 20.0
# Counted from the first send_action: the 22:15 run counted from the child's
# start and fired during the imports. The episode holds 10 frames at 0 and
# runs at about 3 Hz, so 6 s lands in the X ramp.
interrupt_after_s = 6.0
stop_limit_s = 0.5
per_mm = AicOHTConfig(x_ip=x_ip, z_ip=z_ip).pulses_per_mm
limit_pulses = round(AicOHTConfig(x_ip=x_ip, z_ip=z_ip).soft_limit_mm * per_mm)
round_trip_id = "local/aic_oht_round_trip"
limit_id = "local/aic_oht_limit"
here = Path(__file__).resolve().parent


def stamp():
    return time.strftime("%H:%M:%S")


def say(text):
    print(f"  {stamp()} {text}", flush=True)


def encoders(label):
    with TwoAxis(x_ip, z_ip, watchdog_s=0) as oht:
        x, z = oht.status()
    say(f"encoders {label}: x {x.encoder}, z {z.encoder}")
    return x.encoder, z.encoder


def ramp(start, end):
    steps = max(1, round(abs(end - start) / ramp_mm_per_frame))
    return [start + (end - start) * (i + 1) / steps for i in range(steps)]


def round_trip_frames():
    frames = [(0.0, 0.0)] * hold_frames
    for axis in ("x", "z"):
        for a, b in ((0.0, move_mm), (move_mm, 0.0)):
            for v in ramp(a, b):
                frames.append((v, 0.0) if axis == "x" else (0.0, v))
            frames += [frames[-1]] * hold_frames
    return frames


def limit_frames():
    frames = [(0.0, 0.0)] * hold_frames
    frames += [(v, 0.0) for v in ramp(0.0, beyond_mm)]
    return frames + [frames[-1]] * hold_frames


def write_episode(root, repo_id, frames):
    import numpy as np
    from lerobot.datasets import LeRobotDataset

    path = Path(root) / repo_id.split("/")[-1]
    if path.exists():
        say(f"episode {repo_id} already at {path}, reused")
        return
    names = ["x.pos", "z.pos"]
    features = {
        "action": {"dtype": "float32", "shape": (2,), "names": names},
        "observation.state": {"dtype": "float32", "shape": (2,), "names": names},
    }
    ds = LeRobotDataset.create(
        repo_id,
        fps=fps,
        features=features,
        root=path,
        robot_type="aic_oht",
        use_videos=False,
    )
    for x, z in frames:
        value = np.array([x, z], dtype=np.float32)
        ds.add_frame(
            {"action": value, "observation.state": value, "task": "stage 4 check"}
        )
    ds.save_episode()
    ds.finalize()
    say(f"episode {repo_id}: {len(frames)} frames at {fps} fps -> {path}")


def phase_episodes(root):
    print(f"\n== episodes {stamp()}")
    write_episode(root, round_trip_id, round_trip_frames())
    write_episode(root, limit_id, limit_frames())
    return True


def check_home():
    start = encoders("before")
    if max(abs(v) for v in start) > home_tolerance:
        say("refused: axes not near 0")
        return False
    return True


def drive(robot, target):
    """Send target until both observations rest there; return the trace."""
    trace = []
    end = time.monotonic() + settle_timeout_s
    steady = None
    while time.monotonic() < end:
        robot.send_action(target)
        obs = robot.get_observation()
        trace.append(obs)
        if all(abs(obs[k] - target[k]) * per_mm <= 1 for k in target):
            steady = steady or time.monotonic()
            if time.monotonic() - steady > 0.5:
                break
        else:
            steady = None
        time.sleep(0.05)
    return trace


def phase_api():
    print(f"\n== api {stamp()}: make_robot_from_config + send_action")
    if not check_home():
        return False
    robot = make_robot_from_config(AicOHTConfig(x_ip=x_ip, z_ip=z_ip, id="bench"))
    robot.connect()
    ok = True
    try:
        plan = [
            ("x", (move_mm, 0.0)),
            ("x", (0.0, 0.0)),
            ("z", (0.0, move_mm)),
            ("z", (0.0, 0.0)),
            ("both", (move_mm, move_mm)),
            ("both", (0.0, 0.0)),
        ]
        for moving, (x, z) in plan:
            target = {"x.pos": x, "z.pos": z}
            trace = drive(robot, target)
            sx, sz = robot.oht.status()
            idle_peak = None
            if moving == "x":
                idle_peak = max(abs(o["z.pos"]) for o in trace) * per_mm
            elif moving == "z":
                idle_peak = max(abs(o["x.pos"]) for o in trace) * per_mm
            good = (
                abs(sx.encoder - x * per_mm) <= 1
                and abs(sz.encoder - z * per_mm) <= 1
                and (idle_peak is None or idle_peak <= 1)
            )
            ok &= good
            idle = (
                "" if idle_peak is None else f", idle axis peak {idle_peak:.0f} pulses"
            )
            say(
                f"[{'PASS' if good else 'FAIL'}] {moving} -> x {x:+.0f} z {z:+.0f} mm: encoder x {sx.encoder} z {sz.encoder}{idle}"
            )
    finally:
        robot.disconnect()
    return ok and encoders("after") == (0, 0)


def replay_args(root, repo_id):
    return [
        "--robot.type=aic_oht",
        f"--robot.x_ip={x_ip}",
        f"--robot.z_ip={z_ip}",
        "--robot.id=bench",
        f"--dataset.repo_id={repo_id}",
        f"--dataset.root={Path(root) / repo_id.split('/')[-1]}",
        "--dataset.episode=0",
        f"--dataset.fps={fps}",
        "--play_sounds=false",
    ]


def run_cli(root, repo_id):
    exe = Path(sys.executable).with_name("lerobot-replay.exe")
    if not exe.exists():
        exe = Path(sys.executable).with_name("lerobot-replay")
    say(f"running: lerobot-replay {' '.join(replay_args(root, repo_id))}")
    t0 = time.monotonic()
    done = subprocess.run(
        [str(exe), *replay_args(root, repo_id)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    say(f"exit code {done.returncode} after {time.monotonic() - t0:.1f} s")
    for line in (done.stdout + done.stderr).strip().splitlines()[-4:]:
        say(f"| {line[:200]}")
    return done.returncode


child_code = """
import _thread, json, sys, threading, time
import lerobot_robot_aic_oht.aic_oht as m
log = open(sys.argv[1], "w")
interrupt_after = float(sys.argv[2])
original_obs = m.AicOHT.get_observation
def logged_obs(self):
    obs = original_obs(self)
    log.write(json.dumps([time.monotonic(), obs]) + "\\n"); log.flush()
    return obs
m.AicOHT.get_observation = logged_obs
original_stop = m.AicOHT._stop_on_interrupt
def timed_stop(self, reason):
    entered = time.monotonic()
    original_stop(self, reason)
    log.write(json.dumps(["stop", entered, self.last_interrupt_stop_s]) + "\\n"); log.flush()
m.AicOHT._stop_on_interrupt = timed_stop
def fire():
    time.sleep(interrupt_after)
    log.write(json.dumps(["interrupt", time.monotonic()]) + "\\n"); log.flush()
    _thread.interrupt_main()
original_send = m.AicOHT.send_action
started = []
def timed_send(self, action):
    if interrupt_after > 0 and not started:
        started.append(True)
        threading.Thread(target=fire, daemon=True).start()
    return original_send(self, action)
m.AicOHT.send_action = timed_send
from lerobot.scripts.lerobot_replay import main
sys.argv = ["lerobot-replay", *sys.argv[3:]]
main()
"""


def run_logged(root, repo_id, interrupt_after=0.0):
    log = Path(root) / "replay_observations.jsonl"
    command = [
        sys.executable,
        "-c",
        child_code,
        str(log),
        str(interrupt_after),
        *replay_args(root, repo_id),
    ]
    t0 = time.monotonic()
    done = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    say(
        f"logged replay exit code {done.returncode} after {time.monotonic() - t0:.1f} s"
    )
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    obs = [r for r in rows if isinstance(r[1], dict)]
    stop = next((r for r in rows if r[0] == "stop"), None)
    interrupt = next((r for r in rows if r[0] == "interrupt"), None)
    return done, obs, stop, interrupt


def phase_replay(root):
    print(f"\n== replay {stamp()}: lerobot-replay, round trip X then Z +10 mm")
    if not check_home():
        return False
    code = run_cli(root, round_trip_id)
    end = encoders("after the command")
    ok_cli = code == 0 and max(abs(v) for v in end) <= 1
    say(
        f"[{'PASS' if ok_cli else 'FAIL'}] command: exit code {code}, final encoder x {end[0]} z {end[1]}"
    )
    done, obs, _, _ = run_logged(root, round_trip_id)
    peak_x = max(o["x.pos"] for _, o in obs) * per_mm
    peak_z = max(o["z.pos"] for _, o in obs) * per_mm
    end = encoders("after the logged run")
    ok_log = (
        done.returncode == 0
        and abs(peak_x - move_mm * per_mm) <= 1
        and abs(peak_z - move_mm * per_mm) <= 1
        and max(abs(v) for v in end) <= 1
    )
    say(
        f"[{'PASS' if ok_log else 'FAIL'}] logged run: {len(obs)} observations, peak x {peak_x:.0f} z {peak_z:.0f} pulses, final x {end[0]} z {end[1]}"
    )
    return ok_cli and ok_log


def return_home():
    robot = make_robot_from_config(AicOHTConfig(x_ip=x_ip, z_ip=z_ip, id="bench"))
    robot.connect()
    try:
        obs = robot.get_observation()
        x, z = obs["x.pos"], obs["z.pos"]
        while abs(x) > 0 or abs(z) > 0:
            step = AicOHTConfig(x_ip=x_ip, z_ip=z_ip).max_step_mm
            x = max(0.0, x - step) if x > 0 else min(0.0, x + step)
            z = max(0.0, z - step) if z > 0 else min(0.0, z + step)
            drive(robot, {"x.pos": x, "z.pos": z})
    finally:
        robot.disconnect()
    return encoders("returned")


def phase_limit(root):
    print(
        f"\n== limit {stamp()}: target {beyond_mm:.0f} mm, soft limit {limit_pulses} pulses"
    )
    if not check_home():
        return False
    robot = make_robot_from_config(AicOHTConfig(x_ip=x_ip, z_ip=z_ip, id="bench"))
    robot.connect()
    try:
        x = 0.0
        while x < beyond_mm:
            x = min(beyond_mm, x + AicOHTConfig(x_ip=x_ip, z_ip=z_ip).max_step_mm)
            drive(robot, {"x.pos": x, "z.pos": 0.0})
    finally:
        robot.disconnect()
    api_end = encoders("API path")
    back = return_home()
    code = run_cli(root, limit_id)
    cli_end = encoders("replay path")
    back2 = return_home()
    ok = (
        abs(api_end[0] - limit_pulses) <= 1
        and abs(cli_end[0] - limit_pulses) <= 1
        and abs(api_end[0] - cli_end[0]) <= 1
        and code == 0
        and back == (0, 0)
        and back2 == (0, 0)
    )
    say(
        f"[{'PASS' if ok else 'FAIL'}] API rests at x {api_end[0]}, replay at x {cli_end[0]} (soft limit {limit_pulses}); replay exit {code}"
    )
    return ok


def phase_interrupt(root):
    print(
        f"\n== interrupt {stamp()}: KeyboardInterrupt {interrupt_after_s:.0f} s after the first send_action"
    )
    if not check_home():
        return False
    done, obs, stop, interrupt = run_logged(root, round_trip_id, interrupt_after_s)
    tail = (done.stdout + done.stderr).strip().splitlines()[-3:]
    for line in tail:
        say(f"| {line[:200]}")
    at = encoders("after the interrupt")
    if stop is None or interrupt is None or stop[2] is None:
        say(f"[FAIL] no confirmed stop (interrupt {interrupt}, stop {stop})")
        ok = False
    else:
        total = stop[1] - interrupt[1] + stop[2]
        ok = total <= stop_limit_s and 0 < at[0] < move_mm * per_mm
        say(
            f"[{'PASS' if ok else 'FAIL'}] commanded speed 0 {total:.2f} s after the interrupt (stop sent {stop[1] - interrupt[1]:.2f} s after it); X rests at {at[0]} of {move_mm * per_mm:.0f}"
        )
    back = return_home()
    return ok and back == (0, 0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--phases",
        nargs="+",
        default=["episodes"],
        choices=["episodes", "api", "replay", "limit", "interrupt"],
    )
    p.add_argument("--data-root", default=str(Path.home() / "aic_oht_stage4_data"))
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} aic_oht stage 4 check {args.phases}, data root {args.data_root}"
    )
    results = {}
    for phase in args.phases:
        if phase != "episodes" and not args.execute:
            say(f"{phase}: dry run, skipped")
            continue
        try:
            if phase == "episodes":
                results[phase] = phase_episodes(args.data_root)
            elif phase == "api":
                results[phase] = phase_api()
            elif phase == "replay":
                results[phase] = phase_replay(args.data_root)
            elif phase == "limit":
                results[phase] = phase_limit(args.data_root)
            else:
                results[phase] = phase_interrupt(args.data_root)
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
