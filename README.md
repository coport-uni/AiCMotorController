# AiCMotorController

Control an **Autonics AiC-D series** closed-loop stepper motor controller
from a host PC through a **SystemBase sLAN_all** serial-to-Ethernet
gateway.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | AiC-D datasheet and user manual, sLAN_all spec sheets and manuals (v1.2, v2.0), SGConfig / COM Redirector / TestView manuals, SGConfig setup screenshots. |
| `utils/` | Vendor tools: `SGConfig_V1.2.exe` (sLAN configuration), SystemBase COM Redirector v4.0 (virtual COM port), TestView v3.1 (serial test tool). |
| `external/CommonClaude/` | Shared Claude Code conventions and hooks (git submodule). |

## Clone

The repository uses a submodule, so clone it recursively:

```sh
git clone --recurse-submodules https://github.com/coport-uni/AiCMotorController.git
```

If you already cloned without it:

```sh
git submodule update --init --recursive
```

## Setup outline

1. Install `utils/SGConfig_V1.2.exe` and find the sLAN_all on the network
   (see `docs/20261211_0*_SGConfig_*.png`).
2. Set the serial options of the sLAN_all to match the AiC-D
   communication settings (see the AiC-D user manual in `docs/`).
3. Install the COM Redirector to map the sLAN_all to a virtual COM port,
   or connect over TCP directly.

## Vendor material

The manuals and tools in `docs/` and `utils/` belong to their vendors,
SystemBase (<https://www.sysbas.com>) and Autonics
(<https://www.autonics.com>). Check the vendor sites for the latest
versions.

## Claude Code

This repository follows the shared conventions in
[external/CommonClaude](external/CommonClaude). See
[CLAUDE.md](CLAUDE.md).
