# AiCMotorController

Drive a motor from a PC over an ordinary office network (Ethernet), using
a small box that turns network traffic into the serial signal the motor
controller understands.

![SGConfig finds both network-to-serial boxes on the network](docs/20261211_04_SGConfig_Search_list.png)

*Both boxes (`SLAN_1`, `SLAN_2`) answer on the local network and show
their addresses. This is the first working step of the setup.*

## What is in the setup

| Part | What it is, in plain words |
|---|---|
| **Autonics AiC-D** | A motor controller: it powers a stepper motor and moves it to the position it is told. It only speaks over a serial cable. |
| **SystemBase sLAN_all** | A network-to-serial adapter: a small box with a network port on one side and a serial port on the other. It lets a PC reach the motor controller over the network. |
| **RS-485** | The kind of serial cable used between the adapter and the controller. It works over long distances in noisy factory settings. Its two signal wires (+ and −) must not be swapped. |
| **Modbus RTU** | The message format the motor controller understands: short numbered commands such as "move to position X". |
| **SGConfig** | SystemBase's Windows program that finds the adapters on the network and sets them up. |
| **COM Redirector** | SystemBase's Windows program that makes a network adapter look like a local serial port (`COM5` and so on), so ordinary serial software can use it. |

## Quick Start (Windows)

You need a Windows PC and at least one sLAN_all on the same network.

```powershell
# 1. Get the repository, including the shared submodule
git clone --recurse-submodules https://github.com/coport-uni/AiCMotorController.git
cd AiCMotorController

# 2. Start SGConfig, then click "Search": your adapters appear in the list
.\utils\SGConfig_V1.2.exe
```

If the list shows your adapters with their IP addresses, the PC can
reach them. The screenshots `docs/20261211_0*_SGConfig_*.png` show the
settings used here, in order.

## Current status

| Step | State |
|---|---|
| PC finds both adapters on the network | Done |
| Two adapters talk to each other over the RS-485 cable | Verified on 2026-12-11 (scripts are being added) |
| PC moves the motor through an adapter | Not started |

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Manuals and data sheets for the adapter and the motor controller, plus setup screenshots. |
| `utils/` | Vendor Windows programs: SGConfig (set up adapters), COM Redirector (virtual serial port), TestView (send and watch serial data). |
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
