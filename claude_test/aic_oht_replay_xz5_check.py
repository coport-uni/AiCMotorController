# Bench check of issue #39 with both real axes: lerobot-replay where X
# (motor 1, 192.168.1.140, zero at power on) and Z (motor 2, 192.168.1.141,
# home_z on) each make five moves. X must first stand at 30 mm (750
# pulses). Episode, 20 fps, 1.5 s holds: X 30 -> 39 -> 21 -> 39 -> 21 -> 30 mm
# at 4.5 mm/s, Z 5 -> 45 -> 25 -> 45 -> 25 -> 5 mm at 10 mm/s (times
# --speed-scale). Pass: exit 0,
# guard quiet, loop >= 19 Hz, every move ends within 0.5 mm of its hold
# point by the end of the hold and passes it by at most 1 mm, X back at 750
# and Z at the park point (125) within 1 pulse, Z first observation 5 mm.
# Lifetime: OHT bring-up.
#
# Usage: python claude_test/aic_oht_replay_xz5_check.py [--data-root DIR]
import argparse
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

# The Windows console is cp949; the child output may hold other characters.
sys.stdout.reconfigure(errors="replace")

from aic_driver.axis import Axis  # noqa: E402
from aic_driver.connection import Connection  # noqa: E402
from lerobot_robot_aic_oht.config_aic_oht import (  # noqa: E402
    default_pulses_per_mm,
    default_z_min_mm,
    z_home_settings,
)

x_ip = "192.168.1.140"
z_ip = "192.168.1.141"
fps = 20
hold_frames = 30
x_base_mm = 30.0
z_base_mm = default_z_min_mm
# Hold points after each move, and the speed of the moves, mm/s.
x_points_mm, x_speed = [39.0, 21.0, 39.0, 21.0, x_base_mm], 4.5
z_points_mm, z_speed = [45.0, 25.0, 45.0, 25.0, z_base_mm], 10.0
settle_tolerance_mm = 0.5
overshoot_limit_mm = 1.0
# Observations outside these bounds stop both axes at once. X stays clear
# of its -Limit sensor (on below about 15.6 mm) and inside +-40 mm.
guard_x_mm = (17.0, 40.5)
guard_z_mm = (z_base_mm - 1.0, max(z_points_mm) + 2.0)
start_tolerance_mm = 0.5
end_tolerance = 1
repo_id = "local/aic_oht_xz5_20fps"

child_code = """
import json, sys, time
import lerobot_robot_aic_oht.aic_oht as m
log = open(sys.argv[1], "w")
x_low, x_high, z_low, z_high = (float(v) for v in sys.argv[2].split(","))
original_obs = m.AicOHT.get_observation
def logged_obs(self):
    obs = original_obs(self)
    log.write(json.dumps(["obs", time.monotonic(), obs]) + "\\n"); log.flush()
    if not (x_low <= obs["x.pos"] <= x_high and z_low <= obs["z.pos"] <= z_high):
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
# Diagnostics (issue #39): every aic_driver log record and every status
# read (commanded position and speed) on the same clock as obs/act.
import logging
import aic_driver.two_axis as two_axis
class JsonHandler(logging.Handler):
    def emit(self, record):
        log.write(json.dumps(["log", time.monotonic(), record.getMessage()]) + "\\n"); log.flush()
driver_log = logging.getLogger("aic_driver")
driver_log.addHandler(JsonHandler())
driver_log.setLevel(logging.INFO)
original_status = two_axis.TwoAxis.status
def logged_status(self, quick=False):
    statuses = original_status(self, quick)
    log.write(json.dumps(["status", time.monotonic(), [[s.commanded, s.commanded_speed, s.encoder] for s in statuses]]) + "\\n"); log.flush()
    return statuses
two_axis.TwoAxis.status = logged_status
from lerobot.scripts.lerobot_replay import main
sys.argv = ["lerobot-replay", *sys.argv[3:]]
main()
"""


def say(text):
    print(f"  {time.strftime('%H:%M:%S')} {text}", flush=True)


def read(host):
    with Connection(host, keepalive_s=0) as link:
        s = Axis(link, -1, 1).status()
    return s.encoder, s.fault, s.servo_on


def ramp(begin, end, frames):
    return [begin + (end - begin) * (i + 1) / frames for i in range(frames)]


def schedule(base, points, speed):
    """Frames of one axis, and (move start, hold end, from, to) per move."""
    values = [base] * hold_frames
    moves = []
    here = base
    for point in points:
        count = max(1, round(abs(point - here) / speed * fps))
        start = len(values)
        values += ramp(here, point, count) + [point] * hold_frames
        moves.append((start, len(values) - 1, here, point))
        here = point
    return values, moves


def frames():
    x, x_moves = schedule(x_base_mm, x_points_mm, x_speed)
    z, z_moves = schedule(z_base_mm, z_points_mm, z_speed)
    length = max(len(x), len(z))
    x += [x[-1]] * (length - len(x))
    z += [z[-1]] * (length - len(z))
    return list(zip(x, z)), x_moves, z_moves


def judge(name, values, moves):
    """Check every move; return (all good, one text per move)."""
    good = True
    texts = []
    for number, (start, end, here, point) in enumerate(moves, 1):
        window = values[start : end + 1]
        if point > here:
            passed = max(window) - point
        else:
            passed = point - min(window)
        final = values[end] if end < len(values) else values[-1]
        move_ok = (
            abs(final - point) <= settle_tolerance_mm
            and passed <= overshoot_limit_mm
        )
        good = good and move_ok
        texts.append(
            f"{name}{number} {here:g}->{point:g}: end {final:.2f}, "
            f"past {max(passed, 0.0):.2f} mm {'ok' if move_ok else 'BAD'}"
        )
    return good, texts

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
    for x, z in frames()[0]:
        value = np.array([x, z], dtype=np.float32)
        ds.add_frame({"action": value, "observation.state": value, "task": "xz"})
    ds.save_episode()
    ds.finalize()
    say(f"episode: {len(frames()[0])} frames, X {x_points_mm}, Z {z_points_mm} -> {path}")
    return path


parser = argparse.ArgumentParser()
parser.add_argument("--data-root", default=str(Path.home() / "aic_oht_xz_data"))
parser.add_argument(
    "--speed-scale",
    type=float,
    default=1.0,
    help="multiply both axes' move speeds; 2 gives X 9 and Z 20 mm/s",
)
args = parser.parse_args()
x_speed *= args.speed_scale
z_speed *= args.speed_scale
if args.speed_scale != 1.0:
    repo_id = f"{repo_id}_x{args.speed_scale:g}"
say(f"speeds: X {x_speed:g} mm/s, Z {z_speed:g} mm/s")

per_mm = default_pulses_per_mm
say(f"pulses_per_mm = {per_mm} (plugin default)")
path = write_episode(args.data_root)
x_start, x_fault, x_servo = read(x_ip)
z_start, z_fault, z_servo = read(z_ip)
say(f"X before: encoder {x_start}, fault 0x{x_fault:04X}, servo {x_servo}")
say(f"Z before: encoder {z_start}, fault 0x{z_fault:04X}, servo {z_servo}")
if (
    x_fault
    or z_fault
    or not (x_servo and z_servo)
    or abs(x_start / per_mm - x_base_mm) > start_tolerance_mm
):
    say(f"refused: a fault, servo off, or X not at {x_base_mm} mm")
    sys.exit(1)

log = Path(args.data_root) / "xz5_replay.jsonl"
# A child that fails before it opens the log must not leave the last
# run's rows to be read as this run's.
log.write_text("")
command = [
    sys.executable,
    "-c",
    child_code,
    str(log),
    f"{guard_x_mm[0]},{guard_x_mm[1]},{guard_z_mm[0]},{guard_z_mm[1]}",
    "--robot.type=aic_oht",
    f"--robot.x_ip={x_ip}",
    f"--robot.z_ip={z_ip}",
    "--robot.id=xz",
    f"--dataset.repo_id={repo_id}",
    f"--dataset.root={path}",
    "--dataset.episode=0",
    "--play_sounds=false",
]
say("running lerobot-replay (X = real motor 1, Z = real motor 2, home_z on)")
t0 = time.monotonic()
done = subprocess.run(
    command,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    timeout=240,
)
say(f"exit code {done.returncode} after {time.monotonic() - t0:.1f} s")
for line in [x for x in (done.stdout + done.stderr).splitlines() if x.strip()][-6:]:
    say(f"| {line[:180]}")

rows = [json.loads(line) for line in log.read_text().splitlines()]
obs = [(r[1], r[2]) for r in rows if r[0] == "obs"]
guard = [r for r in rows if r[0] == "guard"]
times = [t for t, _ in obs]
gaps = [(b - a) * 1000 for a, b in zip(times, times[1:])]
rate = (len(times) - 1) / (times[-1] - times[0]) if len(times) > 1 else 0.0
x_obs = [o["x.pos"] for _, o in obs]
z_obs = [o["z.pos"] for _, o in obs]
x_end, x_fault, _ = read(x_ip)
z_end, z_fault, _ = read(z_ip)
park = z_home_settings.position_set
x_base = round(x_base_mm * per_mm)
# The replay sends frame i and reads the observation before it, so the
# observation of frame i + 1 shows where frame i left the axis.
_, x_moves, z_moves = frames()
x_seen = x_obs[1:] + x_obs[-1:]
z_seen = z_obs[1:] + z_obs[-1:]
x_good, x_texts = judge("X", x_seen, x_moves)
z_good, z_texts = judge("Z", z_seen, z_moves)
for text in x_texts + z_texts:
    say(text)
ok = (
    done.returncode == 0
    and not guard
    and rate >= 19.0
    and x_good
    and z_good
    and abs(x_end - x_base) <= end_tolerance
    and abs(z_obs[0] * per_mm - park) <= end_tolerance
    and abs(z_end - park) <= end_tolerance
    and not (x_fault or z_fault)
)
say(
    f"[{'PASS' if ok else 'FAIL'}] {len(obs)} frames, loop {rate:.2f} Hz "
    f"(gap median {statistics.median(gaps):.1f} max {max(gaps):.1f} ms); "
    f"X moves {'ok' if x_good else 'BAD'}, Z moves {'ok' if z_good else 'BAD'}; "
    f"X final encoder {x_end} (planned {x_base}); Z first {z_obs[0]:.2f} mm, "
    f"Z final encoder {z_end} (park {park}); faults X 0x{x_fault:04X} "
    f"Z 0x{z_fault:04X}, guard {'TRIPPED' if guard else 'quiet'}"
)
sys.exit(0 if ok else 1)
