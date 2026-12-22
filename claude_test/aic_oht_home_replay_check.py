# Bench check of issue #37 (Z homed at -Limit): lerobot-replay on the real Z
# axis (motor 2, 192.168.1.141) with home_z on, while X is a FakeAiC on
# 127.0.0.1 (motor 1 has alarm 0x0020 and no limit sensors). connect runs the
# limit home search, so Z starts wherever it is. Episode: X stays 0, Z
# 5 -> 45 -> 5 mm at 10 mm/s with 1.5 s holds, 20 fps. Pass: exit 0, guard quiet, loop >= 19
# Hz, first Z observation 5 mm (homed, 125 pulses), Z peak 45 mm within 1
# mm, Z back at 125 pulses within 1. Lifetime: limit home search bring-up.
#
# Usage: python claude_test/aic_oht_home_replay_check.py [--data-root DIR]
import argparse
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

# The Windows console is cp949; the child output may hold other characters.
sys.stdout.reconfigure(errors="replace")
repo_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo_root / "packages" / "aic_driver" / "tests"))

from fake_aic import FakeAiC  # noqa: E402

from aic_driver.axis import Axis  # noqa: E402
from aic_driver.connection import Connection  # noqa: E402
from lerobot_robot_aic_oht.config_aic_oht import (  # noqa: E402
    default_pulses_per_mm,
    default_z_min_mm,
    z_home_settings,
)

z_ip = "192.168.1.141"
fps = 20
base_mm = default_z_min_mm
peak_mm = 45.0
leg_s = 4.0
# Track mode lags 7-9 mm behind a 10 mm/s ramp; with 0.5 s holds Z
# peaked at 43.6 mm in run 2 (2026-12-22), so the holds are 1.5 s.
hold_s = 1.5
# Observations outside these bounds stop Z at once.
guard_x_mm = 1.0
guard_z_mm = (base_mm - 1.0, peak_mm + 2.0)
home_tolerance = 1
repo_id = "local/aic_oht_home_20fps_hold15"

child_code = """
import json, sys, time
import lerobot_robot_aic_oht.aic_oht as m
log = open(sys.argv[1], "w")
guard_x, guard_low, guard_high = (float(v) for v in sys.argv[2].split(","))
original_obs = m.AicOHT.get_observation
def logged_obs(self):
    obs = original_obs(self)
    log.write(json.dumps(["obs", time.monotonic(), obs]) + "\\n"); log.flush()
    if abs(obs["x.pos"]) > guard_x or not guard_low <= obs["z.pos"] <= guard_high:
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
# Diagnostics (issue #39): every Modbus exchange with its function code,
# address, duration and error, and every aic_driver log record.
import logging
import aic_driver.connection as connection
original_exchange = connection.Connection._exchange
def timed_exchange(self, request):
    started = time.monotonic()
    error = None
    try:
        return original_exchange(self, request)
    except Exception as caught:
        error = type(caught).__name__ + ": " + str(caught)
        raise
    finally:
        row = ["ex", started, self.host + ":" + str(self.port), request[1], int.from_bytes(request[2:4], "big"), round((time.monotonic() - started) * 1000, 1), error]
        log.write(json.dumps(row) + "\\n"); log.flush()
connection.Connection._exchange = timed_exchange
class JsonHandler(logging.Handler):
    def emit(self, record):
        log.write(json.dumps(["log", time.monotonic(), record.getMessage()]) + "\\n"); log.flush()
driver_log = logging.getLogger("aic_driver")
driver_log.addHandler(JsonHandler())
driver_log.setLevel(logging.INFO)
from lerobot.scripts.lerobot_replay import main
sys.argv = ["lerobot-replay", *sys.argv[3:]]
main()
"""


def say(text):
    print(f"  {time.strftime('%H:%M:%S')} {text}", flush=True)


def z_encoder():
    with Connection(z_ip, keepalive_s=0) as link:
        s = Axis(link, -1, 1).status()
    return s.encoder, s.fault, s.servo_on


def z_frames():
    points = [(base_mm, peak_mm), (peak_mm, base_mm)]
    frames = [base_mm] * round(hold_s * fps)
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
    for z in z_frames():
        value = np.array([0.0, z], dtype=np.float32)
        ds.add_frame({"action": value, "observation.state": value, "task": "z homed"})
    ds.save_episode()
    ds.finalize()
    say(
        f"episode: {len(z_frames())} frames, X 0, Z {base_mm}/{peak_mm}/{base_mm} mm -> {path}"
    )
    return path


parser = argparse.ArgumentParser()
parser.add_argument("--data-root", default=str(Path.home() / "aic_oht_home_data"))
args = parser.parse_args()

say(f"pulses_per_mm = {default_pulses_per_mm} (plugin default)")
path = write_episode(args.data_root)
start, fault, servo = z_encoder()
say(f"Z before: encoder {start}, fault 0x{fault:04X}, servo {servo}")
if fault or not servo:
    say("refused: Z faulted or servo off")
    sys.exit(1)

fake_x = FakeAiC()
fake_x.timed_motion = True
fake_x.answer_delay_s = 0.015
log = Path(args.data_root) / "home_replay.jsonl"
# A child that fails before it opens the log must not leave the last
# run's rows to be read as this run's.
log.write_text("")
command = [
    sys.executable,
    "-c",
    child_code,
    str(log),
    f"{guard_x_mm},{guard_z_mm[0]},{guard_z_mm[1]}",
    "--robot.type=aic_oht",
    "--robot.x_ip=127.0.0.1",
    f"--robot.x_port={fake_x.port}",
    f"--robot.z_ip={z_ip}",
    "--robot.id=z_homed",
    f"--dataset.repo_id={repo_id}",
    f"--dataset.root={path}",
    "--dataset.episode=0",
    "--play_sounds=false",
]
say("running lerobot-replay (X = FakeAiC on 127.0.0.1, Z = real motor 2, home_z on)")
t0 = time.monotonic()
done = subprocess.run(
    command,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    timeout=180,
)
say(f"exit code {done.returncode} after {time.monotonic() - t0:.1f} s")
# The whole child output, for a failure deep in connect (track rep 8).
(Path(args.data_root) / "home_replay_child.txt").write_text(
    done.stdout + done.stderr, encoding="utf-8"
)
for line in [x for x in (done.stdout + done.stderr).splitlines() if x.strip()][-6:]:
    say(f"| {line[:180]}")
fake_x.close()

rows = [json.loads(line) for line in log.read_text().splitlines()]
obs = [(t, o) for kind, t, o, *_ in rows if kind == "obs"]
acts = [a for kind, _, a, *_ in rows if kind == "act"]
guard = [r for r in rows if r[0] == "guard"]
times = [t for t, _ in obs]
gaps = [(b - a) * 1000 for a, b in zip(times, times[1:])]
rate = (len(times) - 1) / (times[-1] - times[0]) if len(times) > 1 else 0.0
z_obs = [o["z.pos"] for _, o in obs]
peak = max(z_obs)
first_z = z_obs[0] if z_obs else float("nan")
park = z_home_settings.position_set
errors = [abs(o["z.pos"] - a["z.pos"]) for (_, o), a in zip(obs[1:], acts)]
end, fault, _ = z_encoder()
per_mm = default_pulses_per_mm
ok = (
    done.returncode == 0
    and not guard
    and rate >= 19.0
    and abs(first_z * default_pulses_per_mm - park) <= home_tolerance
    and abs(peak - peak_mm) <= 1.0
    and abs(end - park) <= home_tolerance
    and not fault
)
say(
    f"[{'PASS' if ok else 'FAIL'}] {len(obs)} frames, loop {rate:.2f} Hz "
    f"(gap median {statistics.median(gaps):.1f} p95 "
    f"{sorted(gaps)[int(len(gaps) * 0.95)]:.1f} max {max(gaps):.1f} ms), "
    f"Z error to the action before max {max(errors):.2f} mm, "
    f"Z first observation {first_z:.2f} mm (homed park {park} pulses), "
    f"Z peak {peak:.2f} mm = {round(peak * per_mm)} pulses "
    f"(planned {peak_mm} mm = {round(peak_mm * per_mm)} pulses), "
    f"Z final encoder {end} (park {park}), fault 0x{fault:04X}, guard "
    f"{'TRIPPED' if guard else 'quiet'}"
)
sys.exit(0 if ok else 1)
