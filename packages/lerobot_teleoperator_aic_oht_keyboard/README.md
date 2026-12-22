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

With `--teleop.home_at_start=true` the teleoperator first moves every
axis without a start point (below) to 0 and its target starts at 0 mm.
"0" is the driver's zero: the position at power-on, or the -Limit
sensor edge once that axis has been homed by the robot.
Homing is refused, with no motion, if an axis is more than
`--teleop.home_max_mm` (default 10 mm, half a turn) from 0. Off by default,
so starting the program moves nothing.

When the robot homes an axis on connect (`home_x` and `home_z`, both on
by default), give that axis' start point, `--teleop.x_start_mm=5` and
`--teleop.z_start_mm=5`: the teleoperator then does not move the axis
and starts its target at the 5 mm park point the robot's home search
ends on. It connects before the robot, while the zero is still the old
one, so a position read then would be wrong after homing (issues #42,
#44). `home_at_start` leaves such an axis to the robot.

Checked on both motors on 2026-12-22, with `home_at_start` on:
- Both axes homed by the robot from 100 mm, both start points 5 mm:
  the first action was X 5.00, Z 5.00 mm, no jump
  ([log](../../claude_test/aic_oht_keyboard_home_xz_20261222_both_homed.log)).
- X not homed by the robot (`--robot.home_x=false`, X's zero already
  the sensor edge from an earlier search), Z start point 5 mm: the
  teleoperator drove X from 5 mm to 0 and left Z to the robot
  ([log](../../claude_test/aic_oht_keyboard_home_xz_20261222_x_unhomed.log)).

```powershell
# X and Z homed by the robot at their -Limit sensors (default)
.venv\Scripts\lerobot-teleoperate.exe --robot.type=aic_oht --robot.x_ip=192.168.1.140 --robot.z_ip=192.168.1.141 --robot.id=oht --teleop.type=aic_oht_keyboard --teleop.x_ip=192.168.1.140 --teleop.z_ip=192.168.1.141 --teleop.id=oht --teleop.x_start_mm=5 --teleop.z_start_mm=5 --fps=20

# No homing: both axes back to their power-on position first
.venv\Scripts\lerobot-teleoperate.exe --robot.type=aic_oht --robot.x_ip=192.168.1.140 --robot.z_ip=192.168.1.141 --robot.id=oht --robot.soft_limit_mm=10 --robot.home_x=false --robot.home_z=false --teleop.type=aic_oht_keyboard --teleop.x_ip=192.168.1.140 --teleop.z_ip=192.168.1.141 --teleop.id=oht --fps=20 --teleop.home_at_start=true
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
