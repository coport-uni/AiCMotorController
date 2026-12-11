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
[claude_test/slan_rs485_link_test_20261211_run5_args.log](claude_test/slan_rs485_link_test_20261211_run5_args.log))*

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
python claude_test\slan_rs485_link_test.py 192.168.1.140 192.168.1.123
```

Step 3 should end with `ALL PASS`. If every byte arrives changed (for
example `first_mismatch=0`), the + and − wires are crossed: see
[Wiring](#wiring).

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
| PC moves the motor through a box | Not started |

## Repository layout

| Path | Contents |
|---|---|
| `docs/slan_all/` | The network-to-serial box (sLAN_all): manuals, setup screenshots, package inserts. |
| `docs/aic_d/` | The motor controller used here (AiC-D series): manuals, CAD drawings, the vendor control library. |
| `docs/aic_mt/` | The network version of the same controller (AiC-MT), kept for its full Modbus register list. |
| `utils/` | Vendor Windows programs: SGConfig (set up boxes), COM Redirector (virtual serial port), TestView (send and watch serial data). |
| `claude_test/` | Test scripts and their logs, including the box-to-box link test. See its [README](claude_test/README.md). |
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
