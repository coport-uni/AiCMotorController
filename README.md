# AiCMotorController

Drive a motor from a PC over an ordinary office network (Ethernet), using
a small box that turns network traffic into the serial signal the motor
controller understands.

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

## Fixed addresses

Each box drives one motor controller and keeps a fixed IP address.
Scripts take these addresses as arguments.

| Box | Motor controller | IP address | Port |
|---|---|---|---|
| `SLAN_1` | Motor 1 (AiC-D-56LA, ID 1) | `192.168.1.140` | 4001 |
| `SLAN_2` | Motor 2 (AiC-D-56LA, ID 1) | `192.168.1.141` | 4001 |

## Wiring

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

Next: driving both motors from a keyboard over SSH, through LeRobot (an
open-source robot control toolkit). The stages, their pass criteria and
a draft of the commands are in the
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
