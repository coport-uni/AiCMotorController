# Bench check of issue #44 with both real axes: lerobot-teleoperate with the
# keyboard teleoperator fed scripted keys through a pipe and home_at_start on.
# Mode "both-homed": the robot's home_x and home_z on, the keyboard's
# x_start_mm and z_start_mm at the park point (5 mm); X 5 -> 14 -> 5 -> 14 -> 5
# mm and Z the same. Mode "x-unhomed" (the PR #43 path): home_x off, home_z
# on, z_start_mm 5, so the keyboard homes X to encoder 0, which must already
# be X's -Limit edge (an X home search since power on); X must stand within
# 10 mm of it; X 0 -> 9 -> 0 -> 9 -> 0 mm. Keys 0.2 mm each, only + and back,
# so X never goes below its start. Pass: exit 0, guard quiet, loop >= 19 Hz,
# first observation and first action at the start points (no jump), peaks
# within 1 mm, both axes back at their start within 1 pulse, no fault.
# Lifetime: OHT bring-up.
#
# Usage: python claude_test/aic_oht_keyboard_home_xz_check.py both-homed
import argparse
import json
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

# The Windows console is cp949; the child output may hold other characters.
sys.stdout.reconfigure(errors="replace")

from aic_driver.axis import Axis  # noqa: E402
from aic_driver.connection import Connection  # noqa: E402
from lerobot_robot_aic_oht.config_aic_oht import (  # noqa: E402
    default_pulses_per_mm,
    default_x_min_mm,
    default_z_min_mm,
    x_home_settings,
    z_home_settings,
)

x_ip = "192.168.1.140"
z_ip = "192.168.1.141"
fps = 20
travel_mm = 9.0
step_mm = 0.2
key_rate_hz = 25.0
key_count = round(travel_mm / step_mm)
pause_s = 1.0
# X's -Limit input comes on about 16 pulses (0.64 mm) below the edge.
x_unhomed_guard_low_mm = -0.5
home_max_mm = 10.0
end_tolerance = 1
teleop_time_s = 22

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
from lerobot.scripts.lerobot_teleoperate import main
sys.argv = ["lerobot-teleoperate", *sys.argv[3:]]
main()
"""


def say(text):
    print(f"  {time.strftime('%H:%M:%S')} {text}", flush=True)


def read(host):
    with Connection(host, keepalive_s=0) as link:
        s = Axis(link, -1, 1).status()
    return s.encoder, s.fault, s.servo_on


def send_keys(pipe, log):
    """Wait for the first action, then hold key pairs like a person."""
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        if log.exists() and '"act"' in log.read_text():
            break
        time.sleep(0.1)
    time.sleep(pause_s)
    period = 1.0 / key_rate_hz
    try:
        # X +, Z + together; both back; twice.
        for pair in ("dw", "as", "dw", "as"):
            for _ in range(key_count):
                pipe.write(pair)
                pipe.flush()
                time.sleep(period)
            time.sleep(pause_s)
    except (BrokenPipeError, OSError, ValueError):
        pass


parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=("both-homed", "x-unhomed"))
parser.add_argument("--data-root", default=str(Path.home() / "aic_oht_keyboard_data"))
args = parser.parse_args()
per_mm = default_pulses_per_mm
x_homed = args.mode == "both-homed"
x_base_mm = default_x_min_mm if x_homed else 0.0
z_base_mm = default_z_min_mm
# Observations outside these bounds stop both axes at once.
guard_x_mm = (
    (x_base_mm - 1.0) if x_homed else x_unhomed_guard_low_mm,
    x_base_mm + travel_mm + 2.0,
)
guard_z_mm = (z_base_mm - 1.0, z_base_mm + travel_mm + 2.0)
root = Path(args.data_root)
root.mkdir(parents=True, exist_ok=True)

x_start, x_fault, x_servo = read(x_ip)
z_start, z_fault, z_servo = read(z_ip)
say(f"X before: encoder {x_start}, fault 0x{x_fault:04X}, servo {x_servo}")
say(f"Z before: encoder {z_start}, fault 0x{z_fault:04X}, servo {z_servo}")
if (
    x_fault
    or z_fault
    or not (x_servo and z_servo)
    or not (x_homed or 0 < x_start <= round(home_max_mm * per_mm))
):
    say("refused: a fault, servo off, or X not within 10 mm above 0")
    sys.exit(1)

log = root / f"keyboard_home_{args.mode}.jsonl"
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
    "--robot.id=kb",
    "--teleop.type=aic_oht_keyboard",
    f"--teleop.x_ip={x_ip}",
    f"--teleop.z_ip={z_ip}",
    "--teleop.id=kb",
    f"--teleop.step_mm={step_mm}",
    f"--robot.home_x={str(x_homed).lower()}",
    "--teleop.home_at_start=true",
    f"--teleop.home_max_mm={home_max_mm}",
    f"--teleop.z_start_mm={z_base_mm}",
    *([f"--teleop.x_start_mm={x_base_mm}"] if x_homed else []),
    f"--fps={fps}",
    f"--teleop_time_s={teleop_time_s}",
]
say(
    f"running lerobot-teleoperate ({args.mode}, home_at_start on, "
    f"home_x {x_homed}); keys: {key_count} x 'dw', 'as', 'dw', 'as', "
    f"{key_rate_hz:.0f} keys/s, step {step_mm} mm"
)
t0 = time.monotonic()
child = subprocess.Popen(
    command,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
    errors="replace",
)
threading.Thread(target=send_keys, args=(child.stdin, log), daemon=True).start()
# Not communicate(): it would close stdin, and with it the key pipe.
chunks = []
reader = threading.Thread(
    target=lambda: chunks.append(child.stdout.read()), daemon=True
)
reader.start()
child.wait(timeout=240)
reader.join(timeout=5)
output = "".join(chunks)
(root / f"keyboard_home_{args.mode}_child.txt").write_text(output, encoding="utf-8")
say(f"exit code {child.returncode} after {time.monotonic() - t0:.1f} s")
for line in [x for x in output.splitlines() if x.strip()][-6:]:
    say(f"| {line[:180]}")

rows = [json.loads(line) for line in log.read_text().splitlines()]
obs = [(r[1], r[2]) for r in rows if r[0] == "obs"]
acts = [r[2] for r in rows if r[0] == "act"]
guard = [r for r in rows if r[0] == "guard"]
times = [t for t, _ in obs]
gaps = [(b - a) * 1000 for a, b in zip(times, times[1:])]
rate = (len(times) - 1) / (times[-1] - times[0]) if len(times) > 1 else 0.0
x_obs = [o["x.pos"] for _, o in obs]
z_obs = [o["z.pos"] for _, o in obs]
x_end, x_fault, _ = read(x_ip)
z_end, z_fault, _ = read(z_ip)
park = z_home_settings.position_set
x_base = x_home_settings.position_set if x_homed else 0
lags = [
    abs(a[k] - o[k]) for a, (_, o) in zip(acts, obs[1:]) for k in ("x.pos", "z.pos")
]
ok = (
    child.returncode == 0
    and not guard
    and rate >= 19.0
    and abs(z_obs[0] - z_base_mm) <= 0.04
    and abs(x_obs[0] - x_base_mm) <= 0.04
    and abs(acts[0]["z.pos"] - z_base_mm) <= 0.04
    and abs(acts[0]["x.pos"] - x_base_mm) <= 0.04
    and abs(max(x_obs) - (x_base_mm + travel_mm)) <= 1.0
    and min(x_obs) >= guard_x_mm[0]
    and abs(max(z_obs) - (z_base_mm + travel_mm)) <= 1.0
    and abs(x_end - x_base) <= end_tolerance
    and abs(z_end - park) <= end_tolerance
    and not (x_fault or z_fault)
)
say(
    f"[{'PASS' if ok else 'FAIL'}] {len(obs)} frames, loop {rate:.2f} Hz "
    f"(gap median {statistics.median(gaps):.1f} max {max(gaps):.1f} ms); "
    f"first action X {acts[0]['x.pos']:.2f} Z {acts[0]['z.pos']:.2f} mm, "
    f"first observation X {x_obs[0]:.2f} Z {z_obs[0]:.2f} mm; X "
    f"{min(x_obs):.2f}..{max(x_obs):.2f} mm (planned "
    f"{x_base_mm:g}..{x_base_mm + travel_mm:g}), Z "
    f"peak {max(z_obs):.2f} mm (planned {z_base_mm + travel_mm:g}); largest "
    f"lag {max(lags):.2f} mm; X final encoder {x_end} (planned {x_base}), Z "
    f"final encoder {z_end} (park {park}); faults X 0x{x_fault:04X} Z "
    f"0x{z_fault:04X}, guard {'TRIPPED' if guard else 'quiet'}"
)
sys.exit(0 if ok else 1)
