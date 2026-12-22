# AiCMotorController

Drive a motor from a PC over an ordinary office network (Ethernet), using
a small box that turns network traffic into the serial signal the motor
controller understands.

![A hand presses keys on a laptop and the two motor shafts, marked with orange tape, turn to follow](docs/media/oht_keyboard_20261216.gif)

*Driving both motors from the laptop keyboard, 20 commands per second
(2026-12-16; [full video](docs/media/oht_keyboard_20261216.mp4),
[log](claude_test/aic_oht_teleop_20261216_watched.log)). How to do this
yourself: [Move the OHT from the keyboard](#move-the-oht-from-the-keyboard).*

![SGConfig finds both network-to-serial boxes on the network](docs/slan_all/setup_screenshots/20261211_04_SGConfig_Search_list.png)

*Both boxes (`SLAN_1`, `SLAN_2`) answer on the local network and show
their addresses.*

And this is the two boxes passing messages to each other over the
serial cable, checked by the test in this repository:

```text
[PASS] TCP connect SLAN_1 192.168.1.140 & SLAN_2 192.168.1.123 :4001
[PASS] text SLAN_1 -> SLAN_2 sent=19B recv=19B
[PASS] bulk 8KB SLAN_2 -> SLAN_1 sent=8192B recv=8192B
[PASS] Modbus RTU frame round trip x100 ok=100/100 err=0 min=13.3 avg=17.6 p95=25.2 max=31.3 ms
ALL PASS
```

*(shortened; the full output is in
[claude_test/slan_rs485_link_test_20261211_run5_args.log](claude_test/slan_rs485_link_test_20261211_run5_args.log).
That run was on 2026-12-11, before `SLAN_2` got its fixed address, so
it shows `192.168.1.123`; see [Fixed addresses](#fixed-addresses).)*

> [!WARNING]
> **Wire RS-485 straight: + to +, − to −. Do not cross the wires.**
> Crossing send and receive is a rule for a different cable type
> (RS-232). Here it makes every bit arrive flipped (`00` arrives as
> `ff`), and nothing works. This happened in our first test. See
> [Wiring](#wiring).

## Quick Start (Windows)

You need a Windows PC with Python 3, and two sLAN_all boxes on the same
network as the PC. Before step 3, set both boxes up as shown in
[Box settings](#box-settings) and connect them as shown in
[Wiring](#wiring).

```powershell
# 1. Get the repository, including the shared submodule
git clone --recurse-submodules https://github.com/coport-uni/AiCMotorController.git
cd AiCMotorController

# 2. Start SGConfig, then click "Search": your boxes and their IP addresses appear
.\utils\SGConfig_V1.2.exe

# 3. Check that the two boxes talk over the serial cable
#    (put your two IP addresses from step 2; needs no extra Python packages)
python claude_test\slan_rs485_link_test.py 192.168.1.140 192.168.1.141
```

Step 3 should end with `ALL PASS`. If every byte arrives changed (for
example `first_mismatch=0`), the + and − wires are crossed: see
[Wiring](#wiring).

### Move the OHT from the keyboard

With both motors connected and their shafts free to turn, install the
packages into a Python 3.12 environment and start LeRobot's
teleoperation loop (steps 4 and 5 below). Steps 1 to 3 are not needed
for this.

```powershell
# 4. Python 3.12 environment with LeRobot and the three local packages
uv venv --python 3.12 .venv
uv pip install --python .venv\Scripts\python.exe -e external\lerobot -e packages\aic_driver -e packages\lerobot_robot_aic_oht -e packages\lerobot_teleoperator_aic_oht_keyboard

# 5. Keyboard control at 20 Hz; X, then Z, first find their 0 at the -Limit sensors
.venv\Scripts\lerobot-teleoperate.exe --robot.type=aic_oht --robot.x_ip=192.168.1.140 --robot.z_ip=192.168.1.141 --robot.id=oht --teleop.type=aic_oht_keyboard --teleop.x_ip=192.168.1.140 --teleop.z_ip=192.168.1.141 --teleop.id=oht --teleop.x_start_mm=5 --teleop.z_start_mm=5 --fps=20
```

![The front carriage, X, then the rear carriage, Z, drive to their limit sensors and back to 5 mm, then both follow held keys](docs/media/oht_keyboard_home_xz_20261222.gif)

*Step 5 on 2026-12-22 at 3× speed: X and Z home from 100 mm, one after
the other, then keys move both 5 → 14 → 5 mm twice (keys sent by a
script; [video](docs/media/oht_keyboard_home_xz_20261222.mp4),
[log](claude_test/aic_oht_keyboard_home_xz_20261222_both_homed.log)).*

When the program starts, X and then Z drive to their −Limit sensors,
take the sensor edge as their 0 and stop at 5 mm (see
[Limit sensors](#limit-sensors)). `--teleop.x_start_mm=5` and
`--teleop.z_start_mm=5` tell the keyboard that both start at that 5 mm
point: the keyboard connects before the robot, so it cannot read the
new positions itself (issues #42, #44).

For an axis without a −Limit sensor, turn its homing off and drop its
start point, for example `--robot.home_x=false` without
`--teleop.x_start_mm=5`. That axis then keeps its power-on 0 and stays
within ±40 mm of it. With `--teleop.home_at_start=true` the keyboard
first moves such an axis to its 0 (see the
[keyboard README](packages/lerobot_teleoperator_aic_oht_keyboard/README.md)).

Once `aic_oht_keyboard: a/d X -/+ ...` is printed, click the terminal
window so it has the keyboard, and use these keys:

| Key | What it does |
|---|---|
| `d` / `a` | X axis (motor 1, `192.168.1.140`) forward / back |
| `w` / `s` | Z axis (motor 2, `192.168.1.141`) up / down |
| `]` / `[` | Bigger / smaller step per key press: 0.05, 0.1, **0.2** (start), 0.5, 1, 2 mm |
| `Ctrl-C` | Quit; each motor finishes its last key press and stops there |

- One press moves the target by one step. At 0.2 mm, that is 1/100 of a
  turn, so a single press is hard to see. Hold a key down and it
  repeats: about 6 mm, a third of a turn, per second.
- One motor turn is 20 mm (the stage's ball screw has a 20 mm lead,
  issue #35). X and Z targets stay within 5 to 445 mm, so holding a key
  longer does not take a motor further.
- Upper case works the same; other keys are ignored.
- On Ctrl-C, `lerobot-teleoperate` closes the robot normally, so each
  motor finishes the last step it was given (a few mm at most) and
  stops there; in the 10:44 run that took 2 s. An immediate stop is
  sent only when the program ends with an error, for example a lost
  box.

Checked on 2026-12-22 with the operator at the bench and keys sent by
a script: X and Z homed from 100 mm, the first command left both at
5 mm, and both followed the keys exactly to 14 mm and back at 19.98
commands per second
([log](claude_test/aic_oht_keyboard_home_xz_20261222_both_homed.log)).
With X not homed and `--teleop.home_at_start=true`, the keyboard first
drove X to 0, 20.00 commands per second
([log](claude_test/aic_oht_keyboard_home_xz_20261222_x_unhomed.log)).
With a person at the keyboard, homing to the power-on position, all
keys and Ctrl-C were checked on 2026-12-16 (the video at the top).

## Fixed addresses

Each box drives one motor controller and keeps a fixed IP address.
Scripts take these addresses as arguments.

| Box | Motor controller | IP address | Port |
|---|---|---|---|
| `SLAN_1` | Motor 1 (AiC-D-56LA, ID 1) | `192.168.1.140` | 4001 |
| `SLAN_2` | Motor 2 (AiC-D-56LA, ID 1) | `192.168.1.141` | 4001 |

## Wiring

### One axis at a glance

Each axis is one box, one motor controller (AiC-D driver) and one
motor. The driver has four sockets: CN1 for 24 V power, CN2 for the
motor cable, CN4 for the two RS-485 wires from the box, and CN3 for the
limit sensors.

![Wiring of one axis: PC over Ethernet to the sLAN_all box, box RS-485 pins 2 and 1 to driver CN4 pins 3 and 6, 24 V supply to CN1 and to CN3 pins 24 and 25, motor to CN2, limit sensors to CN3 pins 19 and 20, CN3 pin 16 left empty](docs/media/wiring_one_axis.svg)

*One axis. The second axis is a copy: `SLAN_1` with motor 1 (X),
`SLAN_2` with motor 2 (Z). Dashed boxes are optional or unused.*

| Driver socket | Goes to | Pins | Watch out |
|---|---|---|---|
| CN1 power | 24 VDC supply | 1 = +24 V, 2 = 0 V | AWG18 wire. Outside 24 V ±10 % the driver stops with an input voltage alarm. |
| CN2 motor + encoder | Ai-M-56LA motor | Vendor cable C1D14M (C1DF14M if the cable moves) | Plug in with the power off. |
| CN4 RS-485 | sLAN_all DB9 | DB9 pin 2 → CN4 pin 3 (DATA+), DB9 pin 1 → CN4 pin 6 (DATA−) | Looks like a network socket but is not: never plug it into a switch or a PC. |
| CN3 I/O | Limit sensors, I/O supply | 24 VEX, 25 GEX, 19 +Limit, 20 −Limit | Leave the other pins empty (optional ones below), above all pin 16. |

> [!CAUTION]
> **Leave CN3 pin 16 (Servo On/Off) empty.** When this input turns on,
> the driver cuts the motor current. The Ai-M-56LA has no brake, so the
> Z axis would drop. With pin 16 empty the motor stays powered.

Two more CN3 inputs are optional: pin 6 (EMG) can take an emergency
stop switch, and pin 21 (ORG) a home sensor. ORG is not needed here:
X and Z find their zero at the −Limit sensor edge (issues #37 and #44,
see
[Limit sensors](#limit-sensors)).

### RS-485: straight, not crossed

The boxes and the motor controller use **RS-485**: one pair of wires
carries messages in both directions, and every device on the pair
takes turns talking. So the rule is simple:

**Connect + to + and − to −. Never cross them.**

This is different from **RS-232**, the older serial cable, which has a
separate wire for sending and one for receiving, so those two are
crossed. Do not carry that habit over to RS-485.

| Cable type | Wires that carry data | How to connect |
|---|---|---|
| RS-232 | One for sending, one for receiving | **Crossed**: send → receive |
| **RS-485 (used here)** | **One pair, shared for both directions** | **Straight**: + → +, − → − |

### Box to box (for the test in Quick Start)

Both ends are the 9-pin serial port (DB9) of an sLAN_all.

| SLAN_1 pin | | SLAN_2 pin | Signal |
|---|---|---|---|
| 2 | → | 2 | + (TRXD+) |
| 1 | → | 1 | − (TRXD−) |
| 5 | → | 5 | Ground |

### Box to motor controller

**The pin numbers differ on the two sides.** Match the signal, not the
number.

| sLAN_all pin (DB9) | | AiC-D pin (CN4) | Signal |
|---|---|---|---|
| 2 | → | 3 | + (DATA+) |
| 1 | → | 6 | − (DATA−) |

The motor controller's CN4 socket looks like a network socket but is
not one: never plug it into a network switch or a PC.

### What a crossed cable looks like

The boxes still pass the right number of bytes, but every value is
wrong, the same way in both directions:

```text
sent 00 -> got ff
sent ff -> got 00
sent 01 -> got 7f
```

If you see this, swap the + and − wires at one end.

### Limit sensors

A limit sensor tells the driver that the stage has reached the end of
its travel, so the driver stops the motor there. Each axis takes two:
+Limit at the end the stage reaches when it moves in +, −Limit at the
other end. Ours are SN04-N inductive sensors: they switch when a piece
of steel on the carriage comes within about 3 mm.

The sensors are **NPN**: when they detect metal they connect their
output to 0 V. The driver's input turns on exactly when the pin is
pulled to 0 V, so NPN sensors connect directly. A PNP sensor (which
outputs +24 V) would never turn the input on.

![Two NPN limit sensors: their brown wires and CN3 pin 24 VEX on the +24 V rail, their blue wires and CN3 pin 25 GEX on the 0 V rail, the +Limit sensor's black wire to CN3 pin 19 and the -Limit sensor's black wire to CN3 pin 20](docs/media/wiring_limit_sensors.svg)

| From | To | CN3 cable mark |
|---|---|---|
| Supply +24 V | CN3 24 (VEX) | Red-2 |
| Supply 0 V | CN3 25 (GEX) | Black-3 |
| Both sensors, brown wire | Supply +24 V | |
| Both sensors, blue wire | Supply 0 V | |
| +Limit sensor, black wire | CN3 19 (+Limit) | Black-5 |
| −Limit sensor, black wire | CN3 20 (−Limit) | Red-5 |

*The CN3 cable (CO50-MP-R) marks each wire with a colour and a number
of dots: Red-2 is the wire with two red dots (AiC-D datasheet).*

- **Join the 0 V lines.** The sensors' blue wires and GEX must share
  the same 0 V, or no current flows and the input never turns on.
- **Mind the direction.** A +Limit sensor fitted at the − end does not
  stop the motor when the stage reaches it.
- **Check before moving.** Hold a piece of steel within 3 mm of each
  sensor: its LED lights, and the input register `0x03F5` shows it
  (bit 0 = +Limit, bit 1 = −Limit). With nothing in front, both bits
  must be off.

What is wired today (2026-12-22):

| Axis | +Limit (19) | −Limit (20) | Where 0 is |
|---|---|---|---|
| X, motor 1 (`.140`) | Wired, about 460 mm from the −Limit edge | Wired | The −Limit sensor edge, found by the home search when the robot connects (#44) |
| Z, motor 2 (`.141`) | Wired, about 458 mm from the −Limit edge | Wired | The −Limit sensor edge, found by the home search when the robot connects (#37) |

## Box settings

Set both boxes in SGConfig ("Configure" button), then click "Apply". The
screenshots `docs/slan_all/setup_screenshots/20261211_0*_SGConfig_*.png`
show each screen, in order.

| Setting | Value | Why |
|---|---|---|
| Interface | RS485NE | RS-485, and "NE" (no echo) so a box does not hand its own messages back to the PC |
| Baudrate, data bits, stop bits, parity | 115200, 8, 1, None | The motor controller's factory setting |
| Flow control | None | Not used on RS-485 |
| Operation | TCP_Server, port 4001 | The PC connects to each box on this port |
| Nodelay (Operation Mode tab) | On | Without it a box sends a long answer in two pieces and waits about 50 ms for the PC before sending the second; one status read took 61 ms instead of 15 ms (2026-12-15, issue #31) |

## Talking to the motor controller

The vendor does not publish the AiC-D's communication manual. The list
of everything the controller can be asked over Modbus (its "register
map") was put together from the vendor's own sources instead:
[docs/aic_d/aic_d_modbus_map.md](docs/aic_d/aic_d_modbus_map.md).

| Source | What it gave |
|---|---|
| The vendor's setup program atMotion, "Modbus memory map" report for the AiC Series ([PDF](docs/aic_d/ModbusMemoryAiC.pdf)) | The main list: commands, settings and status values with their numbers |
| The AiC user manual, §10.3 | A short list of the main commands, which agrees |
| The vendor's control library (a Windows DLL), read without running it | The exact messages it sends; every number agrees with the report |

What this means in practice. Numbers such as `0x0011` are addresses
inside the controller, written in hexadecimal (base 16), the way the
map lists them. A "coil" is an on/off switch at such an address:
turning it on makes the controller act.

- **Moving**: write the target position, then send "go to position"
  (coil 0x0011). Stop with "stop" (0x0016) or "slow down and stop"
  (0x0017).
- **Watching**: one request reads position, speed, alarms, inputs and
  outputs at once (16 values in a row, starting at address 0x03E7).
- **The motor holds by itself.** The controller powers the motor
  ("servo on") whenever the Servo On/Off input pin is not active
  (manual §9.1.2.12). There is no "servo on" command, only ways to
  switch it off: that input pin, or the "Servo Off" setting (bit 5 of
  0x138A). Our two controllers come set so that an unwired pin is
  inactive (bit 5 of 0x1389 = 1): with the I/O cable unplugged, both
  report the servo on (bench read, 2026-12-15).
- **No brake.** The motor used here (Ai-M-56LA) has no brake, so
  switching the servo off lets a hanging load fall. To stop in an
  emergency use the emergency-stop command (0x000B): it stops at once
  and keeps the motor powered.

> [!NOTE]
> Checked on both real controllers on 2026-12-15: reading works, and a
> slow one-turn move there and back lands exactly on target. Other
> commands (continuous run, home search, settings) have not been tried
> yet.

## What is in the setup

| Part | What it is, in plain words |
|---|---|
| **Autonics AiC-D** | A motor controller: it powers a stepper motor and moves it to the position it is told. It only speaks over a serial cable. |
| **SystemBase sLAN_all** | A network-to-serial adapter: a small box with a network port on one side and a serial port on the other. It lets a PC reach the motor controller over the network. |
| **RS-485** | The kind of serial cable used between the box and the controller. It works over long distances in noisy factory settings. Its two signal wires (+ and −) are wired straight, never crossed. |
| **Modbus RTU** | The message format the motor controller understands: short numbered commands such as "move to position X". |
| **SGConfig** | SystemBase's Windows program that finds the boxes on the network and sets them up. |
| **COM Redirector** | SystemBase's Windows program that makes a network box look like a local serial port (`COM5` and so on), so ordinary serial software can use it. |

## Current status

| Step | State |
|---|---|
| PC finds both boxes on the network | Done |
| Two boxes talk to each other over the RS-485 cable | Verified on 2026-12-11: [passing log](claude_test/slan_rs485_link_test_20261211_run5_args.log) |
| Register map of the motor controller | Done from vendor sources: [map](docs/aic_d/aic_d_modbus_map.md) |
| PC reads the motor controller through a box (read only) | Verified on 2026-12-15 on both controllers (`192.168.1.140`, `192.168.1.141`): [results](docs/aic_d/aic_d_modbus_map.md#bench-results-2026-12-15) |
| PC moves the motor through a box | Verified on 2026-12-15: both motors turned one revolution and back, and each controller's encoder counted exactly one turn ([results](docs/aic_d/aic_d_modbus_map.md#first-motion-one-revolution-and-back)) |
| LeRobot (an open-source robot control toolkit) moves both motors | Verified with a person watching on 2026-12-15, at about 3 commands per second (stage 4 in the [plan](docs/OHT_development_plan.md)) |
| 20 commands per second, keyboard control and replay of a recording | Verified with a person watching on 2026-12-16 morning, after unwatched night runs (each motor within one turn either way). Results below. |
| Z finds the same 0 at every power-on, at its −Limit sensor | Verified on 2026-12-22: the driver's home search ends on the sensor edge within one pulse (0.04 mm), also after a power cycle (issue #37) |
| X finds its 0 the same way | Verified on 2026-12-22: in three home searches X met its −Limit sensor at the same point within two pulses (0.08 mm); +Limit stops X 460 mm further (issue #44) |
| Both motors follow LeRobot replays closely, five moves each | Verified on 2026-12-22 on video: 20 replays, 200 moves, each stopped exactly on its point (issue #39). Results below. |

**Runs on 2026-12-22.** `lerobot-replay` played a recording in which
each motor makes five moves with a 1.5 s pause after each: X (motor 1)
30 → 39 → 21 → 39 → 21 → 30 mm and Z (motor 2) 5 → 45 → 25 → 45 → 25 →
5 mm. Each recording was played ten times at normal speed (X 4.5 mm/s,
Z 10 mm/s) and ten times at twice that speed. When the program
connects, Z first finds its 0 at the −Limit sensor.

![Both carriages of the stage move back and forth at twice the normal speed and stop at their points](docs/media/oht_two_axis_2x_20261222.gif)

*Twice the normal speed, the front carriage is X and the rear one is Z
(2026-12-22; [video](docs/media/oht_two_axis_2x_20261222.mp4),
[log](claude_test/aic_oht_replay_xz5_20261222_lead0x2_rep01.log)).*

| Speed | Moves | Stopped exactly on the point | Furthest past a point | Commands per second |
|---|---|---|---|---|
| Normal ([logs](claude_test/aic_oht_replay_xz5_20261222_lead0x1_rep01.log)) | 100 | all | 0.00 mm | 19.19 to 19.97 |
| Twice ([logs](claude_test/aic_oht_replay_xz5_20261222_lead0x2_rep01.log)) | 100 | all | 0.00 mm | 19.05 to 19.98 |

All 20 runs passed every check. In earlier runs that day a few dropped
below 19 commands per second: single messages to the boxes then took
up to 0.5 s while this PC moved other bulk data, most likely Windows
Update sharing, over the same network adapter. That was not pursued
further.

How the moves changed with the fix of issue #39, at normal speed.
*Overshoot* is how far a motor runs past the point where it should
stop; *settling time* is how long it takes, after the point stops
changing, to come within 0.1 mm of it and stay there.

![Overshoot per move: before the fix mostly 0 but up to 1.9 mm, after the fix 0 on every move of both motors](docs/media/oht_track_overshoot_20261222.png)

![Settling time per move: before the fix 0.6 to 0.9 s, after the fix about 0.2 s on X and 0.3 s on Z](docs/media/oht_track_settling_20261222.png)

- **Before**, the PC picked a speed for each move and stopped and
  restarted the motor when the speed had to change. A motor then stood
  still for up to half a second, fell up to 7 mm behind, and sometimes
  ran 1.5 to 1.9 mm past a point while catching up.
- **After**, each motor runs one move at its top speed, and only the
  point it heads for is moved, to the wanted position. The motor
  controller's own braking then stops it on the point. No move passed
  its point, and the median settling time fell from about 0.7 s to
  0.17 s on X and 0.33 s on Z.
- On the way there, keeping the point 10 motor steps (0.4 mm) ahead
  was tried first: it cut the largest overshoot to 0.4 mm but made
  most moves pass their point by about 0.3 mm, so it was dropped.
- At the end of every pause, before and after, the motors stood exactly
  on the point: the motor controller corrects its position by itself.

Graphs made by [claude_test/aic_oht_step_metrics_plot.py](claude_test/aic_oht_step_metrics_plot.py)
from the frame logs; the "before" side has one run with a frame log
and 11 more with only the highest Z position.

**Runs on 2026-12-16.** The direct loop and the replay follow a path of
0 → +9 mm → 0 → −9 mm → 0 (one motor turn then counted as 10 mm; with the
real 20 mm lead these mm values are half the real travel, issue #35). Rows
not marked "watched" are the night runs, with nobody watching.

| Test | Commands per second | Largest gap to the command | Furthest position | Back at 0 |
|---|---|---|---|---|
| Direct loop in Python, twice | 20.00, 20.00 | 1.6 mm, 2.0 mm | 9.6 mm, 9.6 mm | exactly, both motors |
| Direct loop in Python, **watched** 2026-12-16 10:07 ([log](claude_test/aic_oht_rate_check_20261216_watched.log), [video](docs/media/oht_20hz_track_20261216.mp4)) | 20.00 | 1.3 mm | 9.4 mm | exactly, both motors |
| `lerobot-replay` of a recording made at 20 per second, twice | 19.44, 19.27 | 4.0 mm, 3.9 mm | 10.0 mm, 10.0 mm | exactly |
| `lerobot-replay`, **watched** 2026-12-16 10:10 ([log](claude_test/aic_oht_night_check_20261216_watched_replay.log), [video](docs/media/oht_replay_20261216.mp4)) | 19.03 | 3.2 mm | 10.0 mm | exactly |
| `lerobot-teleoperate`, a person at the keyboard, **watched** 2026-12-16 10:14 and 10:16 ([log](claude_test/aic_oht_teleop_20261216_watched.log), [video](docs/media/oht_keyboard_20261216.mp4)) | 19.82, 19.93 | not measured | not measured | homed to 0 at start, both times |
| `lerobot-teleoperate` with the keyboard teleoperator, keys sent by a script, twice | 19.44, 19.69 | 3.2 mm, 4.3 mm | 9.0 mm, 10.0 mm | exactly |

Logs: [direct loop](claude_test/aic_oht_rate_check_20261216_final_run1.log),
[replay and keyboard, run 1](claude_test/aic_oht_night_check_20261216_final_run1.log),
[run 2](claude_test/aic_oht_night_check_20261216_final_run2.log).

What it took to get from 3 to 20 commands per second:

- **Box setting "Nodelay" turned on** (see [Box settings](#box-settings)):
  each status read dropped from 61 ms to 15 ms.
- **One read per command instead of three.** The position LeRobot just
  read is reused to decide the next command.
- **Each motor is sent a target a short way ahead**, about 0.3 s at its
  speed, and the target is moved on before the motor gets there. The
  motor controller only knows "go to this point"; given points that
  close in one after another it stopped and started at every point. If
  commands stop coming, for example when the network fails, each motor
  still stops by itself at its last target.

Two ways of doing this were tried and dropped because they were unsafe,
both found in the unwatched runs and both on bare motor shafts:

- **Continuous running with a speed set by the PC.** When a box stopped
  answering for a second, its motor kept going; once a motor kept
  turning after the program had ended (stopped by hand, 23 turns out).
- **Changing a motor's speed while it moves.** Mixed with new targets,
  this carried both motors far past their targets (up to 5 turns while
  the limit was about 1). Speeds are now set only when a move starts.

**Why LeRobot warns "Control loop is running slower than the target
FPS" during keyboard control.** LeRobot warns as soon as one command
takes longer than 1/20 s. With a person at the keyboard, pressing,
holding and releasing keys changes the wanted speed a lot. A move whose
speed is too far off (40 % or more) is stopped and started again, since
changing the speed while it moves was unsafe (above). Those frames take
55-95 ms, so a few commands come late and the motor pauses briefly.
Over the whole run it still averaged 19.8-19.9 commands per second. The
direct loop and the replay change speed smoothly and do this less (the
night runs had the same slow cycles; the test script did not show
LeRobot's warnings). Since 2026-12-16 11:00 a new move is started with
two messages instead of three, which cut the slow cycles of the direct
loop; waiting before a restart was tried and dropped, because the motor
then ran past its target by up to 1.8 mm. Since 2026-12-22 (issue #39)
a move is no longer stopped to change its speed: it runs at the top
speed and only its target moves, so these restarts are gone; the
keyboard runs of 2026-12-22 (Quick Start step 5) held 19.97 and 19.98
commands per second.

**Soft limit** (stage 4c, 2026-12-16, not watched,
[API log](claude_test/aic_oht_limit_check_20261216_api.log),
[replay log](claude_test/aic_oht_limit_check_20261216_replay.log)): with
the limit set to 10 mm, a target of 15 mm on X+, X−, Z+ and Z−, through
Python and through `lerobot-replay`, stopped each motor at exactly 10 mm
(500 pulses; 20 mm of real travel, as one turn then counted as 10 mm,
issue #35) while the other stayed at 0.

**Network cable pulled while both motors move** (2026-12-16, watched,
[log](claude_test/aic_oht_cable_pull_20261216_watched_run2.log)): the
motor whose cable was pulled stops by itself at the last point it was
sent, a short way ahead (under one turn). The other motor is stopped
0.3 s later. The program ends by itself with an error after 20 s, the
time it keeps trying to reconnect. After the cable goes back in,
nothing moves until a new command.

Next: typing at the keyboard by a person with both axes homed. The stages, their pass
criteria and the commands are in the
[development plan](docs/OHT_development_plan.md).

## Repository layout

| Path | Contents |
|---|---|
| `docs/slan_all/` | The network-to-serial box (sLAN_all): manuals, setup screenshots, package inserts. |
| `docs/aic_d/` | The motor controller used here (AiC-D series): manuals, CAD drawings, the vendor control library, its register map and the atMotion map report. |
| `docs/OHT_development_plan.md` | What is built next, in which order, and how each step is checked. |
| `packages/aic_driver/` | Python driver for the motors: moves, stops and status over the network, and it rides out the boxes' short drop-outs by itself. See its [README](packages/aic_driver/README.md). |
| `docs/aic_mt/` | The network version of the same controller (AiC-MT). Its register numbers differ; kept for reference only. |
| `utils/` | Vendor Windows programs: SGConfig (set up boxes), COM Redirector (virtual serial port), TestView (send and watch serial data). |
| `claude_test/` | Test scripts and their logs, including the box-to-box link test. See its [README](claude_test/README.md). |
| `packages/lerobot_robot_aic_oht/` | LeRobot plugin `aic_oht`: lets LeRobot read and move the OHT (overhead hoist transport) in mm. See its [README](packages/lerobot_robot_aic_oht/README.md). |
| `packages/lerobot_teleoperator_aic_oht_keyboard/` | LeRobot plugin `aic_oht_keyboard`: moves the OHT from the keyboard, also over SSH. See its [README](packages/lerobot_teleoperator_aic_oht_keyboard/README.md). |
| `external/lerobot/` | LeRobot 0.7.0, the robot-learning framework the plugin plugs into (git submodule). |
| `external/CommonClaude/` | Shared rules for Claude Code sessions (git submodule). |

If you cloned without `--recurse-submodules`, run
`git submodule update --init --recursive`.

## Vendor material

The manuals and programs in `docs/` and `utils/` belong to their
makers, SystemBase (<https://www.sysbas.com>) and Autonics
(<https://www.autonics.com>). Check their sites for newer versions.

## Claude Code

This repository follows the shared conventions in
[external/CommonClaude](external/CommonClaude). See
[CLAUDE.md](CLAUDE.md).
