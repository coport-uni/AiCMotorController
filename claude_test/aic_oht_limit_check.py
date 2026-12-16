# Stage 4c with the track path (issue #31, ToDo 18): a target beyond the soft limit, X+, X-, Z+, Z-, through the Python API and lerobot-replay; soft limit 10 mm (one turn), target 15 mm, guard 10.5 mm. Keep until the PR is merged.
"""Usage: python claude_test/aic_oht_limit_check.py [--paths api replay] [--cases x+ x- z+ z-] [--data-root DIR]

Each case ramps one axis from 0 towards 15 mm at 5 mm/s (250 pps), holds
1.5 s, and lets the robot settle on its last action. Pass: the moved
axis rests at +/-500 pulses within 1 pulse, the other axis at 0 within
1 pulse, no guard trip. Both axes go back to 0 after every case. The
script also counts frames over 50 ms and the driver's "restarting"
lines, to compare with runs before ToDo 17.
"""

import argparse
import json
import logging
import subprocess
import sys
import time
from pathlib import Path

from aic_driver import TwoAxis

x_ip, z_ip = "192.168.1.140", "192.168.1.141"
fps = 20
soft_limit_mm = 10.0
target_mm = 15.0
speed_mm_s = 5.0
hold_s = 1.5
guard_mm = 10.5
per_mm = 50.0
limit_pulses = round(soft_limit_mm * per_mm)
tolerance = 1
cases = {"x+": ("x", 1), "x-": ("x", -1), "z+": ("z", 1), "z-": ("z", -1)}

child_code = """
import json, sys, time
import lerobot_robot_aic_oht.aic_oht as m
log = open(sys.argv[1], "w")
guard_mm = float(sys.argv[2])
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
from lerobot.scripts.lerobot_replay import main
sys.argv = ["lerobot-replay", *sys.argv[3:]]
main()
"""


def stamp():
    return time.strftime("%H:%M:%S")


def say(text):
    print(f"  {stamp()} {text}", flush=True)


def frames(axis, sign):
    ramp = round(target_mm / speed_mm_s * fps)
    values = [0.0] * 5
    values += [sign * target_mm * (i + 1) / ramp for i in range(ramp)]
    values += [sign * target_mm] * round(hold_s * fps)
    return [(v, 0.0) if axis == "x" else (0.0, v) for v in values]


def status(label):
    with TwoAxis(x_ip, z_ip, watchdog_s=0) as oht:
        x, z = oht.status()
    say(
        f"{label}: x encoder {x.encoder} commanded {x.commanded}, z encoder {z.encoder} commanded {z.commanded}"
    )
    return x, z


def home():
    with TwoAxis(x_ip, z_ip) as oht:
        x, z = oht.settle_at(0, 0, 10.0)
    say(f"back at 0: x {x.encoder}, z {z.encoder}")
    return x.encoder == 0 and z.encoder == 0


def judge(name, axis, sign, guard, slow, restarts, rate):
    x, z = status(f"rest after {name}")
    moved, other = (x, z) if axis == "x" else (z, x)
    ok = (
        not guard
        and abs(moved.encoder - sign * limit_pulses) <= tolerance
        and abs(other.encoder) <= tolerance
        and moved.commanded_speed == 0
    )
    say(
        f"[{'PASS' if ok else 'FAIL'}] {name}: {axis} at {moved.encoder} (limit {sign * limit_pulses}), "
        f"other axis {other.encoder}, guard {'TRIPPED' if guard else 'quiet'}, "
        f"loop {rate:.2f} Hz, frames over 50 ms {slow}, restarts {restarts}"
    )
    return ok


class RestartCounter(logging.Handler):
    def __init__(self):
        super().__init__(logging.INFO)
        self.count = 0

    def emit(self, record):
        if "restarting" in record.getMessage():
            self.count += 1


def run_api(name, axis, sign):
    from lerobot_robot_aic_oht import AicOHT, AicOHTConfig

    counter = RestartCounter()
    driver_log = logging.getLogger("aic_driver.two_axis")
    driver_log.setLevel(logging.INFO)
    driver_log.addHandler(counter)
    robot = AicOHT(AicOHTConfig(x_ip=x_ip, z_ip=z_ip, soft_limit_mm=soft_limit_mm))
    robot.connect()
    period = 1.0 / fps
    starts, guard = [], False
    try:
        start = time.perf_counter()
        for i, (x, z) in enumerate(frames(axis, sign)):
            due = start + i * period
            now = time.perf_counter()
            if due > now:
                time.sleep(due - now)
            starts.append(time.perf_counter())
            obs = robot.get_observation()
            if max(abs(v) for v in obs.values()) > guard_mm:
                robot.oht.stop(immediate=True)
                guard = True
                break
            robot.send_action({"x.pos": x, "z.pos": z})
    finally:
        robot.disconnect()
        driver_log.removeHandler(counter)
    gaps = [b - a for a, b in zip(starts, starts[1:])]
    slow = sum(1 for g in gaps if g > 0.055)
    rate = (len(starts) - 1) / (starts[-1] - starts[0])
    return judge(name, axis, sign, guard, slow, counter.count, rate)


def write_episode(root, axis, sign):
    import numpy as np
    from lerobot.datasets import LeRobotDataset

    repo = f"local/aic_oht_limit_{axis}{'p' if sign > 0 else 'm'}"
    path = Path(root) / repo.split("/")[-1]
    if path.exists():
        return repo, path
    names = ["x.pos", "z.pos"]
    features = {
        "action": {"dtype": "float32", "shape": (2,), "names": names},
        "observation.state": {"dtype": "float32", "shape": (2,), "names": names},
    }
    ds = LeRobotDataset.create(
        repo,
        fps=fps,
        features=features,
        root=path,
        robot_type="aic_oht",
        use_videos=False,
    )
    for x, z in frames(axis, sign):
        value = np.array([x, z], dtype=np.float32)
        ds.add_frame(
            {"action": value, "observation.state": value, "task": "limit check"}
        )
    ds.save_episode()
    ds.finalize()
    return repo, path


def run_replay(name, axis, sign, root):
    repo, path = write_episode(root, axis, sign)
    log = Path(root) / f"{name.replace(' ', '_')}.jsonl"
    args = [
        "--robot.type=aic_oht",
        f"--robot.x_ip={x_ip}",
        f"--robot.z_ip={z_ip}",
        "--robot.id=limit",
        f"--robot.soft_limit_mm={soft_limit_mm}",
        f"--dataset.repo_id={repo}",
        f"--dataset.root={path}",
        "--dataset.episode=0",
        "--play_sounds=false",
    ]
    child = subprocess.run(
        [sys.executable, "-c", child_code, str(log), str(guard_mm), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    output = child.stdout + child.stderr
    warnings = output.count("running slower")
    restarts = output.count("restarting")
    say(
        f"lerobot-replay exit {child.returncode}; LeRobot 'running slower' warnings {warnings}"
    )
    rows = [json.loads(line) for line in log.read_text().splitlines()]
    times = [t for kind, t, _ in rows if kind == "obs"]
    guard = any(kind == "guard" for kind, _, _ in rows)
    gaps = [b - a for a, b in zip(times, times[1:])]
    slow = sum(1 for g in gaps if g > 0.055)
    rate = (len(times) - 1) / (times[-1] - times[0])
    ok = judge(name, axis, sign, guard, slow, restarts, rate)
    return ok and child.returncode == 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--paths", nargs="+", default=["api", "replay"])
    p.add_argument("--cases", nargs="+", default=list(cases))
    p.add_argument("--data-root", default=str(Path.home() / "aic_oht_limit_data"))
    args = p.parse_args()
    Path(args.data_root).mkdir(parents=True, exist_ok=True)
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} aic_oht limit check, soft limit {soft_limit_mm} mm, target {target_mm} mm, paths {args.paths}, cases {args.cases}"
    )
    x, z = status("start")
    if max(abs(x.encoder), abs(z.encoder)) > tolerance:
        say("refused: axes not at 0")
        sys.exit(1)
    results = {}
    for path in args.paths:
        for case in args.cases:
            axis, sign = cases[case]
            name = f"{path} {case}"
            print(f"\n== {name} {stamp()}")
            try:
                if path == "api":
                    ok = run_api(name, axis, sign)
                else:
                    ok = run_replay(name, axis, sign, args.data_root)
            finally:
                at_home = home()
            results[name] = ok and at_home
            if not at_home:
                say("not back at 0: stopping")
                break
    print(
        "\n" + "  ".join(f"{k}: {'PASS' if v else 'FAIL'}" for k, v in results.items())
    )
    sys.exit(0 if all(results.values()) else 1)


if __name__ == "__main__":
    main()
