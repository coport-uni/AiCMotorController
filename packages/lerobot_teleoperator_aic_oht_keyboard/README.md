# lerobot_teleoperator_aic_oht_keyboard

LeRobot teleoperator `aic_oht_keyboard`: moves the two-axis OHT
(overhead hoist transport, robot type `aic_oht`) from a terminal
keyboard. Keys are read from standard input, so it works in an SSH
session, a Windows console and from a pipe. Modelled on
`ur7e_keyboard` in LerobotUR7eAgent.

| Key | Action |
|---|---|
| `d` / `a` | X target + / − one step |
| `w` / `s` | Z target + / − one step |
| `]` / `[` | Larger / smaller step: 0.05, 0.1, 0.2, 0.5, 1, 2 mm |
| Ctrl-C | End the program; `lerobot-teleoperate` catches it and closes the robot normally, so each axis finishes its last target and stops |

A key held down repeats about 30 times a second, so the default step of
0.2 mm moves about 6 mm/s. The output is an absolute target in mm; the
robot (`aic_oht`) applies the soft limit and the largest step per
action.

At connect the teleoperator reads both positions from the boxes and
closes them again, so its first action is where the OHT already is.
`lerobot-teleoperate` connects the teleoperator before the robot, which
this relies on: each box takes one client at a time.

With `--teleop.home_at_start=true` the teleoperator first moves both
axes to 0 and the targets start at 0 mm. "0" is the encoder zero, the
position at power-on or at the last reset; there is no home sensor.
Homing is refused, with no motion, if an axis is more than
`--teleop.home_max_mm` (default 10 mm, half a turn) from 0. Off by default,
so starting the program moves nothing. Checked on fake boxes only so
far.

When the robot homes Z on connect (`home_z`, its default), give
`--teleop.z_start_mm=5`: the teleoperator then neither reads nor moves
Z and starts Z's target at the 5 mm park point the robot's home search
ends on. It connects before the robot, while Z's zero is still the old
one, so a Z position read then would be wrong after homing (issue #42).
`home_at_start` then homes X only. Checked on both motors on
2026-12-22 (without `home_at_start`): the first action left Z at 5 mm,
also after homing Z from 100 mm
([log](../../claude_test/aic_oht_keyboard_home_20261222_run2.log)).

```powershell
# Z homed by the robot at its -Limit sensor (default)
.venv\Scripts\lerobot-teleoperate.exe --robot.type=aic_oht --robot.x_ip=192.168.1.140 --robot.z_ip=192.168.1.141 --robot.id=oht --teleop.type=aic_oht_keyboard --teleop.x_ip=192.168.1.140 --teleop.z_ip=192.168.1.141 --teleop.id=oht --teleop.z_start_mm=5 --fps=20

# No Z homing: both axes back to their power-on position first
.venv\Scripts\lerobot-teleoperate.exe --robot.type=aic_oht --robot.x_ip=192.168.1.140 --robot.z_ip=192.168.1.141 --robot.id=oht --robot.soft_limit_mm=10 --robot.home_z=false --teleop.type=aic_oht_keyboard --teleop.x_ip=192.168.1.140 --teleop.z_ip=192.168.1.141 --teleop.id=oht --fps=20 --teleop.home_at_start=true
```

`lerobot-record` reads keys of its own when standard input is a
terminal; that case is not handled yet (the UR7e package pipes keys in
with a small `ur7e-keys` program).

## Status

Unit tests: `python -m pytest` in this folder (fake boxes, no hardware).
On 2026-12-16 at night, with nobody watching, `lerobot-teleoperate` with
keys sent through a pipe ran twice within one motor turn either way:
19.44 and 19.69 commands per second, both axes back at exactly 0
([log](../../claude_test/aic_oht_night_check_20261216_final_run1.log)).
Typing at a real Windows console or SSH terminal has not been tried yet.
