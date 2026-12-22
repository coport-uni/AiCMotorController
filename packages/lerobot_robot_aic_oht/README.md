# lerobot_robot_aic_oht

[LeRobot](https://github.com/huggingface/lerobot) robot plugin for the
two-axis OHT (overhead hoist transport): X travels, Z hoists. Each axis
is an Autonics AiC-D motor behind its own sLAN_all network box, driven
through [`aic_driver`](../aic_driver/README.md).

LeRobot finds the plugin by its package name; LeRobot itself is not
changed. Once installed, every LeRobot command accepts
`--robot.type=aic_oht`.

## Install

From the repository root, with LeRobot 0.7.0 from the submodule:

```sh
git submodule update --init external/lerobot
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python \
  -e "external/lerobot[core_scripts]" \
  -e packages/aic_driver \
  -e packages/lerobot_robot_aic_oht
```

On Windows the interpreter is `.venv/Scripts/python.exe`.

## Use

```python
from lerobot_robot_aic_oht import AicOHT, AicOHTConfig

robot = AicOHT(AicOHTConfig(x_ip="192.168.1.140", z_ip="192.168.1.141"))
robot.connect()                      # homes Z at its -Limit sensor
print(robot.get_observation())       # {'x.pos': 0.0, 'z.pos': 5.0}
robot.send_action({"x.pos": 10.0, "z.pos": 5.0})   # mm, absolute
robot.disconnect()                   # waits for the last target
```

Observation and action are `x.pos` and `z.pos`, absolute positions in
mm from each driver's zero. With `home_x` and `home_z` on (the
default), `connect` first runs the driver's limit home search on X,
then on Z (issues #44, #37): the axis moves toward -Limit at 10 mm/s,
finds the sensor edge, and parks 5 mm off it, while the other axis
stays put. Its 0 is then the sensor edge, whatever the position at
power on. Each driver must hold the settings in `x_home_settings` or
`z_home_settings` (the same values); `connect` only reads them, and
refuses with no motion if they differ. Pass `home_x=False` or
`home_z=False` to keep the old behaviour for that axis: no motion on
`connect` and the power-on zero. The stage is an LSM4-NK235630-1620 with a
20 mm lead, so one motor turn (500 pulses) is 20 mm
(`pulses_per_mm = 25`, issue #35).

## Limits

| Check | Default | What happens |
|---|---|---|
| X range with `home_x` | 5 to 445 mm | The target is clipped; +Limit is about 460 mm from the -Limit edge |
| Z range with `home_z` | 5 to 445 mm | The target is clipped; +Limit is about 458 mm from the -Limit edge |
| Soft limit of an axis not homed | ±40 mm (±1000 pulses) | The target is clipped |
| Home search | 60 s per axis | `connect` stops the axis and fails if the search takes longer |
| Step per action | 10 mm | The target is clipped against the previous command |
| First action | within 10 mm of the measured position | Otherwise `StartPoseError`, nothing is sent |
| Watchdog | 0.25 s | No action for that long while moving: `aic_driver` stops both axes |

Both axes have +Limit and -Limit sensors wired (2026-12-22); the
driver stops an axis that reaches one.
Z (motor 2) has both, and each stops the driver by itself (2026-12-21).
With a 10 mm limit and a 15 mm target, every axis and direction stopped
at exactly 500 pulses, through Python and `lerobot-replay` (2026-12-16).

## Motion modes

`motion="track"` (default) sends every action to `TwoAxis.track`, so
`send_action` returns at once and the loop runs at 20 Hz (19.0-20.0 Hz
on the bench). `motion="move"` starts one absolute move per action, the
stage 4 behaviour, at about 3 Hz. On `disconnect` the robot settles on
the last action; while an exception propagates (a lost box, or Ctrl-C
in `lerobot-replay`) it sends an immediate stop instead.

## Tests

```sh
cd packages/lerobot_robot_aic_oht
../../.venv/bin/python -m pytest
```

The tests use the fake box from `packages/aic_driver/tests`. The bench
check on the real motors is `claude_test/aic_oht_stage3_check.py`.
