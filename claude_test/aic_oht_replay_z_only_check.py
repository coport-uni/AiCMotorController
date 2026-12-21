# Bench check of issue #35 (pulses_per_mm 25): lerobot-replay on the real Z
# axis (motor 2, 192.168.1.141) while X is a FakeAiC on 127.0.0.1, because
# motor 1 is not available. Episode: X stays 0, Z 0 -> +9 -> 0 -> -9 -> 0 mm
# at 20 fps. Pass: exit 0, guard quiet, loop >= 19 Hz, Z peak 9 mm = 225
# pulses within 1 mm, Z back at 0 within 1 pulse. Lifetime: until both
# motors are back on the bench.
#
# Usage: python claude_test/aic_oht_replay_z_only_check.py [--data-root DIR]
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
)

z_ip = "192.168.1.141"
fps = 20
peak_mm = 9.0
leg_s = 2.0
hold_s = 0.5
guard_mm = 10.5
soft_limit_mm = 10.0
home_tolerance = 1
repo_id = "local/aic_oht_z_only_20fps"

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
original_send = m.AicOHT.send_action
def logged_send(self, action):
    sent = original_send(self, action)
    log.write(json.dumps(["act", time.monotonic(), sent]) + "\\n"); log.flush()
    return sent
m.AicOHT.send_action = logged_send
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
    points = [(0.0, peak_mm), (peak_mm, 0.0), (0.0, -peak_mm), (-peak_mm, 0.0)]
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
    for z in z_frames():
        value = np.array([0.0, z], dtype=np.float32)
        ds.add_frame({"action": value, "observation.state": value, "task": "z only"})
    ds.save_episode()
    ds.finalize()
    say(f"episode: {len(z_frames())} frames, X 0, Z 0/+9/0/-9/0 mm -> {path}")
    return path


parser = argparse.ArgumentParser()
parser.add_argument("--data-root", default=str(Path.home() / "aic_oht_z_only_data"))
args = parser.parse_args()

say(f"pulses_per_mm = {default_pulses_per_mm} (plugin default)")
path = write_episode(args.data_root)
start, fault, servo = z_encoder()
say(f"Z before: encoder {start}, fault 0x{fault:04X}, servo {servo}")
if abs(start) > home_tolerance or fault or not servo:
    say("refused: Z not at 0, faulted or servo off")
    sys.exit(1)

fake_x = FakeAiC()
fake_x.timed_motion = True
fake_x.answer_delay_s = 0.015
log = Path(args.data_root) / "z_only_replay.jsonl"
command = [
    sys.executable,
    "-c",
    child_code,
    str(log),
    str(guard_mm),
    "--robot.type=aic_oht",
    "--robot.x_ip=127.0.0.1",
    f"--robot.x_port={fake_x.port}",
    f"--robot.z_ip={z_ip}",
    "--robot.id=z_only",
    f"--robot.soft_limit_mm={soft_limit_mm}",
    f"--dataset.repo_id={repo_id}",
    f"--dataset.root={path}",
    "--dataset.episode=0",
    "--play_sounds=false",
]
say("running lerobot-replay (X = FakeAiC on 127.0.0.1, Z = real motor 2)")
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
for line in [x for x in (done.stdout + done.stderr).splitlines() if x.strip()][-6:]:
    say(f"| {line[:180]}")
fake_x.close()

rows = [json.loads(line) for line in log.read_text().splitlines()]
obs = [(t, o) for kind, t, o in rows if kind == "obs"]
acts = [a for kind, _, a in rows if kind == "act"]
guard = [r for r in rows if r[0] == "guard"]
times = [t for t, _ in obs]
gaps = [(b - a) * 1000 for a, b in zip(times, times[1:])]
rate = (len(times) - 1) / (times[-1] - times[0]) if len(times) > 1 else 0.0
z_obs = [o["z.pos"] for _, o in obs]
peak_plus, peak_minus = max(z_obs), min(z_obs)
errors = [abs(o["z.pos"] - a["z.pos"]) for (_, o), a in zip(obs[1:], acts)]
end, fault, _ = z_encoder()
per_mm = default_pulses_per_mm
ok = (
    done.returncode == 0
    and not guard
    and rate >= 19.0
    and abs(peak_plus - peak_mm) <= 1.0
    and abs(peak_minus + peak_mm) <= 1.0
    and abs(end) <= home_tolerance
    and not fault
)
say(
    f"[{'PASS' if ok else 'FAIL'}] {len(obs)} frames, loop {rate:.2f} Hz "
    f"(gap median {statistics.median(gaps):.1f} p95 "
    f"{sorted(gaps)[int(len(gaps) * 0.95)]:.1f} max {max(gaps):.1f} ms), "
    f"Z error to the action before max {max(errors):.2f} mm, "
    f"Z peak +{peak_plus:.2f} / {peak_minus:.2f} mm = "
    f"{round(peak_plus * per_mm)} / {round(peak_minus * per_mm)} pulses "
    f"(planned +-{peak_mm} mm = +-{round(peak_mm * per_mm)} pulses), "
    f"Z final encoder {end}, fault 0x{fault:04X}, guard "
    f"{'TRIPPED' if guard else 'quiet'}"
)
sys.exit(0 if ok else 1)
