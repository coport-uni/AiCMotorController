# Unwatched check (issue #31, 2026-12-16 night): lerobot-replay of a 20 fps episode and lerobot-teleoperate with the keyboard teleoperator fed scripted keys through a pipe, both axes within +-9 mm (under one turn each way). Keep until the watched run.
"""Usage: python claude_test/aic_oht_night_check.py [--phases replay teleop] [--data-root DIR]

Each command runs in a child process that logs every observation and
action (with its time) to a JSON lines file; an observation past
``guard_mm`` stops both axes at once and ends the run. Pass criteria:
exit code 0, loop rate at least 19 Hz, both encoders back at 0 within 1
pulse, peak within 1 mm of the planned peak.
"""

import argparse
import json
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

from aic_driver import TwoAxis

x_ip, z_ip = "192.168.1.140", "192.168.1.141"
fps = 20
peak_mm = 9.0
leg_s = 2.0
hold_s = 0.5
guard_mm = 10.5
soft_limit_mm = 10.0
home_tolerance = 1
per_mm = 50.0
repo_id = "local/aic_oht_night_20fps"

child_code = """
import json, sys, time
import lerobot_robot_aic_oht.aic_oht as m
log = open(sys.argv[1], "w")
guard_mm = float(sys.argv[2])
script = sys.argv[3]
original_obs = m.AicOHT.get_observation
def logged_obs(self):
    obs = original_obs(self)
    log.write(json.dumps(["obs", time.monotonic(), obs]) + "\\n"); log.flush()
    if max(abs(v) for v in obs.values()) > guard_mm:
        self.oht.stop(immediate=True)
        log.write(json.dumps(["guard", time.monotonic(), obs]) + "\\n"); log.flush()
        raise RuntimeError(f"guard: {obs}")
    return obs
m.AicOHT.get_observation = logged_obs
original_send = m.AicOHT.send_action
def logged_send(self, action):
    sent = original_send(self, action)
    log.write(json.dumps(["act", time.monotonic(), sent]) + "\\n"); log.flush()
    return sent
m.AicOHT.send_action = logged_send
if script == "replay":
    from lerobot.scripts.lerobot_replay import main
else:
    from lerobot.scripts.lerobot_teleoperate import main
sys.argv = ["lerobot-" + script, *sys.argv[4:]]
main()
"""


def stamp():
    return time.strftime("%H:%M:%S")


def say(text):
    print(f"  {stamp()} {text}", flush=True)


def encoders(label):
    with TwoAxis(x_ip, z_ip, watchdog_s=0) as oht:
        x, z = oht.status()
    say(f"encoders {label}: x {x.encoder}, z {z.encoder}")
    return x.encoder, z.encoder


def legs(sign):
    """0 -> +peak -> 0 -> -peak -> 0 (times sign), frames at fps."""
    points = [
        (0.0, sign * peak_mm),
        (sign * peak_mm, 0.0),
        (0.0, -sign * peak_mm),
        (-sign * peak_mm, 0.0),
    ]
    frames = [0.0] * round(hold_s * fps)
    for begin, end in points:
        steps = round(leg_s * fps)
        frames += [begin + (end - begin) * (i + 1) / steps for i in range(steps)]
        frames += [end] * round(hold_s * fps)
    return frames


def write_episode(root):
    import numpy as np
    from lerobot.datasets import LeRobotDataset

    path = Path(root) / repo_id.split("/")[-1]
    if path.exists():
        say(f"episode already at {path}, reused")
        return path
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
    for x, z in zip(legs(1), legs(-1), strict=True):
        value = np.array([x, z], dtype=np.float32)
        ds.add_frame(
            {"action": value, "observation.state": value, "task": "night check"}
        )
    ds.save_episode()
    ds.finalize()
    say(
        f"episode: {len(legs(1))} frames at {fps} fps, X 0/+{peak_mm}/0/-{peak_mm}/0 mm, Z mirrored -> {path}"
    )
    return path


def robot_args():
    return [
        "--robot.type=aic_oht",
        f"--robot.x_ip={x_ip}",
        f"--robot.z_ip={z_ip}",
        "--robot.id=night",
        f"--robot.soft_limit_mm={soft_limit_mm}",
    ]


def run_child(script, args, log, keys=None):
    command = [sys.executable, "-c", child_code, str(log), str(guard_mm), script, *args]
    say(f"running: lerobot-{script} {' '.join(args)}")
    t0 = time.monotonic()
    child = subprocess.Popen(
        command,
        stdin=subprocess.PIPE if keys else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if keys:
        threading.Thread(target=keys, args=(child.stdin,), daemon=True).start()
    # Not communicate(): it would close stdin, and with it the key pipe.
    chunks = []
    reader = threading.Thread(
        target=lambda: chunks.append(child.stdout.read()), daemon=True
    )
    reader.start()
    child.wait(timeout=180)
    reader.join(timeout=5)
    output = "".join(chunks)
    say(f"exit code {child.returncode} after {time.monotonic() - t0:.1f} s")
    tail = [line for line in output.splitlines() if line.strip()][-6:]
    for line in tail:
        say(f"| {line[:180]}")
    rows = [json.loads(line) for line in Path(log).read_text().splitlines()]
    return child.returncode, rows


def analyse(name, code, rows, planned_peak):
    obs = [(t, o) for kind, t, o in rows if kind == "obs"]
    acts = [(t, a) for kind, t, a in rows if kind == "act"]
    guard = [r for r in rows if r[0] == "guard"]
    times = [t for t, _ in obs]
    gaps = [(b - a) * 1000 for a, b in zip(times, times[1:])]
    rate = (len(times) - 1) / (times[-1] - times[0]) if len(times) > 1 else 0.0
    peak = {axis: max(abs(o[f"{axis}.pos"]) for _, o in obs) for axis in ("x", "z")}
    errors = []
    for (_, o), (_, a) in zip(obs[1:], acts):
        errors += [abs(o[k] - a[k]) for k in a]
    end = encoders(f"after {name}")
    ok = (
        code == 0
        and not guard
        and rate >= 19.0
        and max(abs(v) for v in end) <= home_tolerance
        and all(abs(p - planned_peak) <= 1.0 for p in peak.values())
    )
    say(
        f"[{'PASS' if ok else 'FAIL'}] {name}: exit {code}, {len(obs)} frames, loop {rate:.2f} Hz "
        f"(frame gap median {statistics.median(gaps):.1f} p95 {sorted(gaps)[int(len(gaps) * 0.95)]:.1f} max {max(gaps):.1f} ms), "
        f"error to the action before max {max(errors):.2f} median {statistics.median(errors):.2f} mm, "
        f"peak x {peak['x']:.2f} z {peak['z']:.2f} mm (planned {planned_peak}), final x {end[0]} z {end[1]}, guard {'TRIPPED' if guard else 'quiet'}"
    )
    return ok


def check_home():
    start = encoders("before")
    if max(abs(v) for v in start) > home_tolerance:
        say("refused: axes not at 0")
        return False
    return True


def phase_replay(root):
    print(f"\n== replay {stamp()}: lerobot-replay, {fps} fps episode")
    path = write_episode(root)
    if not check_home():
        return False
    args = [
        *robot_args(),
        f"--dataset.repo_id={repo_id}",
        f"--dataset.root={path}",
        "--dataset.episode=0",
        "--play_sounds=false",
    ]
    code, rows = run_child("replay", args, Path(root) / "night_replay.jsonl")
    return analyse("replay", code, rows, peak_mm)


key_step_mm = 0.2
key_rate_hz = 25.0
key_count = round(peak_mm / key_step_mm)


def scripted_keys(pipe):
    """Like holding keys: X +peak and Z -peak together, back, then mirrored."""
    time.sleep(6.0)  # Imports and both connects.
    period = 1.0 / key_rate_hz
    try:
        for pair, pause in (("ds", 1.0), ("aw", 1.0), ("aw", 1.0), ("ds", 1.0)):
            for _ in range(key_count):
                pipe.write(pair)
                pipe.flush()
                time.sleep(period)
            time.sleep(pause)
        pipe.close()
    except (BrokenPipeError, OSError, ValueError):
        pass


def phase_teleop(root):
    print(
        f"\n== teleop {stamp()}: lerobot-teleoperate, aic_oht_keyboard fed scripted keys through a pipe"
    )
    if not check_home():
        return False
    args = [
        *robot_args(),
        "--teleop.type=aic_oht_keyboard",
        f"--teleop.x_ip={x_ip}",
        f"--teleop.z_ip={z_ip}",
        "--teleop.id=night",
        f"--teleop.step_mm={key_step_mm}",
        f"--fps={fps}",
        "--teleop_time_s=16",
    ]
    say(
        f"keys: {key_count} x 'ds' (X +, Z -), 'aw' back, {key_count} x 'aw', 'ds' back; {key_rate_hz:.0f} keys/s, step {key_step_mm} mm"
    )
    code, rows = run_child(
        "teleoperate", args, Path(root) / "night_teleop.jsonl", keys=scripted_keys
    )
    return analyse("teleop", code, rows, peak_mm)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--phases", nargs="+", default=["replay", "teleop"])
    p.add_argument("--data-root", default=str(Path.home() / "aic_oht_night_data"))
    args = p.parse_args()
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} aic_oht night check {args.phases}, not watched, data root {args.data_root}"
    )
    Path(args.data_root).mkdir(parents=True, exist_ok=True)
    results = {
        phase: globals()[f"phase_{phase}"](args.data_root) for phase in args.phases
    }
    print(
        f"\n{' '.join(f'{k}: {'PASS' if v else 'FAIL'}' for k, v in results.items())}"
    )
    sys.exit(0 if all(results.values()) else 1)


if __name__ == "__main__":
    main()
