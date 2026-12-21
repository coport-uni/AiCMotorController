# OHT development plan: SSH keyboard first

Goal: drive a two-axis overhead hoist transport (OHT: a carriage that
travels along X and lifts along Z) from a keyboard over SSH, through
[LeRobot](https://github.com/huggingface/lerobot). The Xbox gamepad
comes last.

Written 2026-12-15. Numbers marked *proposed* are starting values, to be
corrected by what the bench shows.

## Where we are

| Fact | Evidence |
|---|---|
| Both drivers answer reads; registers are known | [aic_d_modbus_map.md](aic_d/aic_d_modbus_map.md) |
| Both motors turn one revolution and back; encoder equals command, error 0 | Same document, "First motion" |
| A Linux container on this PC opens TCP 4001 on both sLAN boxes | [slan_tcp_open_check_20261215.log](../claude_test/slan_tcp_open_check_20261215.log) |
| SLAN_2 refuses the first connection after a long idle | [Known problem](#known-problem-slan_2-drops-out-when-idle) |
| Stop commands, position override and the real control rate | Not tested yet |
| Limit and home sensors, Z-axis brake | Not fitted |

## Stages

| Stage | Work | Who moves the motors | Verified by |
|---|---|---|---|
| 0 | Clean up, prepare the Linux environment | Nobody | - |
| 1 | Motor primitives: stop, chained moves, override, timing | Claude | Encoder |
| 2 | `aic_driver`: plain Python driver for both axes | Claude | Encoder |
| 3 | `aic_oht`: LeRobot Robot plugin | Claude | Encoder |
| **4** | **Motion through LeRobot commands, no keyboard** | Claude | Encoder |
| 5 | `aic_keyboard`: keyboard over SSH | Claude types into a terminal, then the user | Encoder |
| 6 | Record and replay, unloaded | Claude | Encoder |
| 7 | Mechanism: sensors, homing, load | User and Claude | Encoder and ruler |
| 8 | Xbox gamepad | User | Encoder |

A stage starts only when the one before it has passed on both motors.

## Autonomous runs (stages 1 to 6)

In these stages Claude runs the motors, reads the encoder and judges the
result itself, without asking before every move. CLAUDE.md §5.1 still
holds: the operator is at the bench, and an unattended run does not
count as verification.

**Once per session** the user confirms all of these. The confirmation
ends when the user leaves or the setup changes:

1. Nothing is attached to either shaft and the area around it is clear.
2. The user is at the bench and can cut the 24 V supply at once.

**Limits enforced in code** (*proposed*):

| Limit | Value |
|---|---|
| Distance from the session's start position | ±2000 pulses (4 turns) |
| Speed | 500 pps (60 rpm) |
| Registers written | 0x0002 to 0x0009 only |
| Coils written | Absolute and relative move, override, the stops, alarm reset |
| Never | Stored settings (0x1388 and up), 0x14BA, 0x14BB |

**Stop and ask the user** on any alarm the test did not cause, an
encoder error above 1 pulse after settling, motion that was not
commanded, or a lost connection that does not come back.

### How the encoder verifies a move

- The commanded position (0x03E8) and the encoder position (0x03EA) are
  read before, during and after each move and saved to a log.
- A move passes when, after In-position, the encoder change equals the
  requested change within ±1 pulse (500 pulses = 1 turn).
- For LeRobot runs (stages 4 to 6) the final position is read again
  **after the LeRobot process has exited**, by a separate script on a
  new connection. The plugin does not grade itself.
- The encoder proves that the shaft turned. It cannot prove that a
  carriage or a load moved; stage 7 measures that.

## Stage details and pass criteria

### Stage 0: clean up

- The read, motion and SLAN_2 branches are merged into `main`.
- A Linux container with Python 3.12, `uv` and LeRobot 0.7.0 (the
  version the UR7e project uses) reaches both boxes.

### Stage 1: motor primitives (250 pps)

| Test | Pass |
|---|---|
| Decelerating stop 0x0017, 5 times | Commanded speed 0 within 0.5 s, stops before the target, the next move works |
| Immediate stop 0x0016, 5 times | Same, with a shorter stopping distance |
| Emergency stop 0x000B, 3 times | Stops, its alarm bit turns on, **servo stays on**, moves again after an alarm reset |
| 20 short absolute moves in a row | Final encoder error ±1 pulse |
| A new absolute move sent while moving | Record what the driver does |
| Override 0x001C: extend and shorten, 10 times each | Speed never drops to 0, final error ±1 pulse |
| 1000 reads | 0 errors; record median, p95 and maximum |
| Reconnect 20 times; connect after 10 min idle, 3 times | Every connection succeeds within 20 s |
| Open a second connection while one is in use | Record whether the box refuses it |

Override is useful but not required: if it fails, short moves are
chained instead. One control cycle needs up to three exchanges, so the
p95 of one exchange sets the rate: up to 16 ms gives 20 Hz, up to 33 ms
gives 10 Hz, up to 66 ms gives 5 Hz.

### Stage 2: `aic_driver`

| Test | Pass |
|---|---|
| Unit tests | Unit conversion, negative and 32-bit values, CRC errors, missing answers |
| Both axes together, 20 round trips | ±1 pulse on both; starts within 50 ms of each other |
| Target outside the soft limit | Refused before anything is sent |
| Caller stops sending commands | Watchdog (0.25 s) sends an immediate stop; within 0.5 s the commanded speed is 0 and each encoder is within 2 pulses of rest |
| Network cable pulled during a move | Stops at the last target; no motion by itself after reconnecting |
| A second program starts | Refused while the first one holds the motors |
| 30 min of motion, including a 10 min pause | No unrecovered communication error |

Stage 2 results (2026-12-15, both motors, user at the bench; logs
`claude_test/aic_driver_hw_check_*` and `claude_test/aic_driver_stage2b_*`):

| Test | Result |
|---|---|
| Both axes together, 20 round trips | Error 0 on all 40 moves; start gap median 4.4 ms, max 18.3 ms |
| Caller stops sending commands | Watchdog fired after 0.25-0.28 s quiet; motion ended and within 2 pulses of rest 0.20-0.23 s later |
| Network link cut during a move | Tested with a software relay, not a cable: X finished its last target and did not move after the link came back; a 30 s cut gave the caller `ConnectionLost`, a 10 s cut was bridged by the reconnect |
| A second program starts | Refused with `BoxBusy`; the first kept moving |
| 30 min with a 10 min pause | 242 moves, no exception, 0 reconnects |

The criterion for "caller stops sending commands" was changed on the
bench. A decelerating stop left the axes moving 0.52-0.60 s after the
watchdog fired, so the user chose the immediate stop (servo stays on,
no alarm) and the "motion ended and near rest" criterion. Revisit the
stop once the hoist carries a load.

Real cable pull (2026-12-16, user at the bench, `track` path, logs
`claude_test/aic_oht_cable_pull_20261216_watched*.log`): the first pull
left the program hanging until Ctrl-C. The box refused new connections
for over 20 s (it still held the old one), and the watchdog and the
failure stop waited for the 20 s connect retry. Since then every stop
after a failure, and the watchdog's own read, never reconnect and wait
at most 0.5 s for another exchange. Second pull: the watchdog stopped Z
0.28 s after the last command, X stopped by itself at its last target
(under one turn), the program ended by itself with `ConnectionLost`
after the 20 s budget, and nothing moved after re-plugging.

### Stage 3: `aic_oht` plugin

Actions and observations are `x.pos` and `z.pos` in mm. Until the
mechanism exists, 1 turn counts as 10 mm (1 mm = 50 pulses). Since
2026-12-21 (issue #35) it is the stage's real 20 mm per turn (1 mm = 25
pulses).

| Test | Pass |
|---|---|
| LeRobot finds the plugin | `--robot.type=aic_oht` is accepted, LeRobot unmodified |
| `connect()` and 60 s of observation | Encoder change 0 |
| Observation during a move | Matches the encoder log within 1 pulse at rest |
| First target too far from the current position | Refused, encoder change 0 |

Stage 3 results (2026-12-15 21:18-21:20, both motors, user at the bench,
`claude_test/aic_oht_stage3_20261215.log`): unmodified LeRobot 0.7.0
(submodule `external/lerobot`) lists and runs `--robot.type=aic_oht`
(`lerobot-calibrate`, exit 0, encoder change 0); 266 observations in
60 s, all equal, encoder change 0; X and then Z to +10 mm and back
through `send_action`, observation and encoder equal at rest (500
pulses); a 20 mm first action refused with `StartPoseError`, encoder
change 0. The 10 mm per turn is still a placeholder: there are no limit
sensors and no mechanism yet. Open for stage 4: the watchdog stays
armed after a move has ended and stops an axis that is already at rest
(harmless, but it logs a warning).

### Stage 4: motion through LeRobot commands

This separates "LeRobot can move the motors" from "the keyboard works":
if stage 5 fails, the fault is in the keyboard part. No teleoperator is
involved.

| Test | How | Pass |
|---|---|---|
| 4a. Python API | `make_robot_from_config()`, then `send_action()` | X +10 mm and back, then Z, then both: encoder +500 and back to 0, ±1 pulse; the idle axis stays at 0 |
| 4b. Command line | `lerobot-replay` with a generated episode (a +10 mm and back trajectory) | Exit code 0; encoder peak +500 and final 0, ±1 pulse |
| 4c. Limit | Target beyond the soft limit through both paths | Both stop at the same position, ±1 pulse |
| 4d. Interrupt | Ctrl-C during 4b | Commanded speed 0 within 0.5 s |

`lerobot-replay` is used because it is the LeRobot command that drives a
robot without a teleoperator.

Stage 4 results (2026-12-15 22:10-22:16, both motors, 250 pps = 30 rpm,
user at the bench; `claude_test/aic_oht_stage4_*.log`):

| Test | Result |
|---|---|
| 4a. Python API | X, Z, then both +500 pulses and back to 0, error 0; the idle axis stayed at 0 |
| 4b. Command line | `lerobot-replay` exit 0, final 0; peak 500 on X and Z (logged run); the loop runs at about 3 Hz, `send_action` mean 285 ms |
| 4c. Limit | 50 mm target: 2000 pulses through the API and through `lerobot-replay` |
| 4d. Interrupt | Commanded speed 0 0.14 s after the interrupt |

Found on the way: while the AiC-D finishes a move it refuses both start
coils with Modbus exception 4 and does nothing; the driver now retries
the start for up to 1 s. An override whose target lies behind a running
move decelerates, reverses and ends at the new target. Speed registers
have no sign. The replay loop is far below 10 Hz: one `send_action` is a
status read, a target write and a start coil per axis.

#### Stage 4 follow-up: 20 Hz (issue #31, 2026-12-16)

| Step | Result |
|---|---|
| Where the 61 ms per exchange went | Answers over about 21 bytes came in two TCP pieces 50 ms apart; sLAN "Nodelay" on (set by the user): monitor read 15 ms median, p95 20 ms |
| One read per cycle | `TwoAxis.move_to` and `track` reuse the status read for the observation (less than 0.1 s old) |
| Small absolute moves one after the other | Stop-and-go: the driver finishes each move and refuses new starts (exception 4) for 40-480 ms |
| Continuous run 0x000F/0x0010 with 0x0004 | Works, but unbounded: a box that stopped answering let its axis run on, and once an axis ran 23 turns after the program ended. Dropped |
| 0x0004 changed during a move | Single changes end exactly on the target; changes mixed with overrides carried both axes far past their targets (up to about 5 turns). Not used |
| Kept: `TwoAxis.track` | An absolute target about 0.3 s ahead of the caller's target, refreshed by an override; speed set when a move starts; a move far off the wanted speed is stopped and started again. If calls stop, an axis stops at its last target (bench probe: exactly) |
| Lost answers | A box sometimes drops one answer; the driver now waits 0.2 s instead of 0.5 s and sends a repeatable request once more on the same connection before reconnecting |

Night run with the final code, both motors within +-9 mm (under one
turn), twice each, not watched (`claude_test/aic_oht_rate_check_20261216_final_run*.log`,
`claude_test/aic_oht_night_check_20261216_final_run*.log`):

| Path | Rate | Largest error to the command | Peak | Final |
|---|---|---|---|---|
| Python loop, `get_observation` + `send_action` | 20.00 / 20.00 Hz | 1.6 / 2.0 mm | 9.6 / 9.6 mm | 0 / 0 on both axes |
| `lerobot-replay`, 20 fps episode | 19.44 / 19.27 Hz | 4.0 / 3.9 mm | 10.0 / 10.0 mm | 0 / 0 |
| `lerobot-teleoperate` + `aic_oht_keyboard`, keys through a pipe | 19.44 / 19.69 Hz | 3.2 / 4.3 mm | 9.0 / 10.0 mm | 0 / 0 |

Watched runs the next morning (user at the bench; logs
`claude_test/*_20261216_watched*.log`):

| Path | Rate | Largest error to the command | Peak | Final |
|---|---|---|---|---|
| Python loop, 10:07 | 20.00 Hz | 1.32 mm | 9.4 mm | 0 / 0 |
| `lerobot-replay`, 10:10 | 19.03 Hz | 3.22 mm | 10.0 mm | 0 / 0 |
| `lerobot-teleoperate` + `aic_oht_keyboard`, SSH, 10:14 / 10:16 | 19.82 / 19.93 Hz | not measured | not measured | started at 0 (`--teleop.home_at_start`) |
| Python loop after the cable-pull fix, 10:43 | 20.00 Hz | 1.91 mm | 9.5 mm | 0 / 0 |
| Python loop with the two-message start, 11:16 | 20.00 Hz | 1.35 mm | 9.4 mm | 0 / 0 |
| Keyboard with the two-message start, 11:24 | 19.83 Hz | not measured | not measured | — |

- A start now writes profile and target in one message (holding
  0x0002-0x0009) plus the coil: cycles over 50 ms dropped from 4.1-4.3 %
  to 2.3 % with the keyboard, frame gap p95 55.5 -> 50.4 ms in the loop.
- Keyboard control still restarts moves when a key is pressed or
  released (21 times in 94 s); those cycles take 55-110 ms and LeRobot
  warns "running slower". Waiting 0.3 s before a restart was tried and
  dropped: the move then ran to its lead target, X reached -10.76 mm
  and the 10.5 mm guard tripped (unwatched, bare shafts).
- Ctrl-C in `lerobot-teleoperate` is caught by LeRobot, which then
  closes the robot normally: each axis finishes its last target (2 s in
  the 10:44 run). The immediate stop is used when the program ends with
  an error.
- 4c with `track`, limit 10 mm, target 15 mm, X+, X-, Z+, Z- through
  the API and `lerobot-replay` (unwatched, bare shafts): all 8 at
  exactly +/-500 pulses, the other axis at 0
  (`claude_test/aic_oht_limit_check_20261216_*.log`).
- Characteristics so far, all at 0.45-2 % of the rated 3000 rpm: the
  axes follow about 0.2 s behind the command, pass a reversal by 0.3-1
  mm, and rest exactly (0 pulses) on the final target. The 500 pps
  (60 rpm) limit is a bench safety choice, not a motor limit.
- Open: one immediate stop took 0.94 s to bring X to rest during the
  dropped 0.3 s experiment; not seen again.

### Stage 5: `aic_keyboard` over SSH

Status 2026-12-16: built as `aic_oht_keyboard`
(`packages/lerobot_teleoperator_aic_oht_keyboard/`), keys `a`/`d`,
`w`/`s`, `[`/`]` as below, steps 0.05-2 mm (default 0.2 mm); no
`space` key yet. `--teleop.home_at_start=true` first moves both axes
to 0. Run by the user in an SSH session on 2026-12-16 (above).

SSH sends characters, not key releases, so one key press moves one step.
Surplus key repeats are dropped so the target never runs far ahead.

| Key | Action |
|---|---|
| `a` / `d` | X − / + one step |
| `s` / `w` | Z down / up one step |
| `[` / `]` | Smaller / larger step: 0.1, 0.5, 1, 2, 5 mm (default 1) |
| `space` | Drop pending input and stop |
| Ctrl-C | Stop and quit |

Claude first types the keys into a pseudo-terminal, the same condition
as SSH. The user then repeats the first two tests in a real SSH session.

| Test | Pass |
|---|---|
| `d` ×10, `a` ×20, `d` ×10 | Encoder +500, −500, 0, ±1 pulse; Z stays at 0 |
| `w` / `s`, same pattern | Same on Z; X stays at 0 |
| Key held for 5 s, then released | Commanded speed 0 within 0.5 s |
| `space`; Ctrl-C | Commanded speed 0 within 0.5 s; the terminal works normally afterwards |
| SSH session killed during a move | Stops at or before the last target; no motion on the next login |
| 10 min of use | No unrecovered communication error |

### Stage 6: record and replay, unloaded

| Test | Pass |
|---|---|
| Record 5 episodes | Under 1 % of frames missing |
| Replay one episode 3 times | Final encoder position equals the recorded one, ±1 pulse, each time |

### Stage 7: mechanism

Starts only with a Z-axis brake (or another fall guard), limit sensors
and an emergency stop switch within reach. A keyboard over SSH cannot
offer a hold-to-run button. Accuracy limits wait for the mechanism data
below.

- Limit sensors: 10 stops per direction, each before the hard end.
- Scale: measure pulses per mm on each axis and set `pulses_per_mm`
  and `soft_limit_mm` of `aic_oht` to the measured travel (today 1 turn
  counts as 10 mm, a placeholder).
- Homing: 10 repeats within the allowed spread.
- Load: 25, 50, then 100 %, 20 round trips each, no overload alarm.

### Stage 8: Xbox gamepad

LeRobot's own `gamepad` teleoperator plus a step that turns its stick
deltas into `x.pos` and `z.pos`. Releasing the hold-to-run button or
losing the pad stops both axes within 0.5 s.

### Later: integration with an agent

The UR7e project's "C" checks (C01 to C04) test two ways of driving one
robot: run one after the other, refuse the second while the first is
running, same limits, same observations. They apply here once an agent
also drives the OHT.

## Quick Start draft: drive the OHT from an SSH keyboard

> These commands describe the finished stage 5. The packages do not
> exist yet, so **they do not work today**. They move into the README
> Quick Start when stage 5 passes, after a run on a fresh clone.

You need: both motors powered and wired as in the [README](../README.md),
and a Linux computer (or container) on the same network that you can
reach by SSH. Keep the area around both axes clear and a hand near the
24 V switch.

```bash
# 1. From your own computer, log in to the Linux computer
ssh USER@LINUX_HOST

# 2. First time only: get the code and install it
#    (uv: https://docs.astral.sh/uv/)
git clone --recurse-submodules https://github.com/coport-uni/AiCMotorController.git
cd AiCMotorController
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python "lerobot[core_scripts]==0.7.0" \
  -e packages/aic_driver \
  -e packages/lerobot_robot_aic_oht \
  -e packages/lerobot_teleoperator_aic_keyboard
source .venv/bin/activate

# 3. Check both motors. This only reads; nothing moves.
aic-check --x-ip 192.168.1.140 --z-ip 192.168.1.141

# 4. Drive with the keyboard
lerobot-teleoperate \
  --robot.type=aic_oht --robot.id=bench \
  --robot.x_ip=192.168.1.140 --robot.z_ip=192.168.1.141 \
  --teleop.type=aic_keyboard \
  --teleop.x_ip=192.168.1.140 --teleop.z_ip=192.168.1.141 \
  --fps=10
```

Press `d` once: the X motor turns a tenth of a turn (1 mm). `a` brings
it back, `w` and `s` move Z, `space` stops, Ctrl-C quits. `--fps` takes
the rate measured in stage 1.

## Design notes

- **One connection per box.** `lerobot-teleoperate` connects the
  teleoperator first and the robot second. The keyboard plugin therefore
  reads the start position over a short connection and closes it before
  the robot connects.
- **Every move has an end.** The driver only gets targets a short
  distance ahead, never "run until told to stop". If the program, SSH or
  the network dies, the motor finishes the last short move and stops.
- **Linux only.** The terminal keyboard code uses `termios`, which
  Windows does not have.

## Known problem: SLAN_2 drops out when idle

On 2026-12-15 SLAN_2 (192.168.1.141) did not answer for roughly 10 s
after each long pause in traffic. SLAN_1 never did this.

| Idle before contact | Result |
|---|---|
| 90 s, 300 s | Answered at once |
| About 6 min, 14 min, 18 min | First connections failed, then normal |

The last case happened without any change in SGConfig, so a reboot after
a settings change does not explain it. The cause is not known. Until it
is found, the driver must:

- keep retrying the first connection for 20 s, and
- read each box at least once a minute while it is connected.

Narrowed down on the same day (logs
`claude_test/aic_d_stage1_20261215_idle_reconnect_*`): after 10 min
idle SLAN_2 needed 7.9-8.8 s every time, SLAN_1 0.16-0.18 s.

| Change | SLAN_2 after 10 min idle | Ruled out |
|---|---|---|
| None (.141) | 8.8 s | - |
| Address moved to .142 | 7.9 s | The IP address |
| Cables and router ports swapped | 7.9 s | Cable and router port |
| PC ARP entry checked during the failure | Right MAC | This PC's ARP cache |

A router DHCP entry for SLAN_2's MAC at its old address .123 expired by
itself and changed nothing. The fault follows the SLAN_2 box, or the
way the router treats its MAC; a direct PC link without the router
would separate the two. SLAN_2 is back on .141.

## Needed from the user

| Decision | Before |
|---|---|
| Which Linux computer to use: a container on this PC works for the tests; name another one if the OHT will run elsewhere | Stage 3 |
| Drive type and travel per turn for X and Z | Stage 7 |
| Required accuracy in mm, maximum load | Stage 7 |
| Z-axis brake or other fall guard, sensor types | Stage 7 |
