# AiC-D Modbus RTU register map

The register map of the Autonics AiC-D driver used here (set AiC-56LA =
driver AiC-D-56LA + motor Ai-M-56LA), as far as it can be recovered
without the vendor's communication manual, which is not public.

**Nothing in this table has been checked on the real driver yet.** The
"HW" column turns to ✅ only after a read or write on the bench with the
operator present (shared CLAUDE.md §5.1).

## Sources

| Tag | Source | Trust |
|---|---|---|
| **M** | AiC user manual MMD-AiCU1-V3.4 §10.3, [manuals/AiC_User_Manual_MMD-AiCU1-V3.4_EN.pdf](manuals/AiC_User_Manual_MMD-AiCU1-V3.4_EN.pdf) | Vendor document for this driver |
| **D** | Request frames built by the vendor library [software/AiC_Library/x64/AiCLibrary.dll](software/AiC_Library/x64/AiCLibrary.dll) (2019-09), recovered by reading its machine code with [claude_test/aic_dll_frames.py](../../claude_test/aic_dll_frames.py); full list in [claude_test/aic_dll_frames_20261211.csv](../../claude_test/aic_dll_frames_20261211.csv) | Exactly what the vendor library sends; meaning taken from the function name in `Library.h` |
| **T** | AiC-MT (Modbus TCP model) parameter list, ACSMotion library manual MMD-AIC-MTL-V1.2 ch. 7, [../aic_mt/](../aic_mt/) | Sister product; used only to name a register, never alone |

Every row in **M** that the DLL also covers agrees with it. Where **T**
agrees too, it is noted.

## Conventions

- **Addresses are protocol addresses (0-based)**, as they appear in the
  frame. The manual's 6-digit numbers are 1-based with a type prefix:
  `000016` = coil 0x000F, `400009` = holding register 0x0008,
  `405051` = holding register 0x13BA. The AiC-MT manual counts registers
  from 1 without a prefix (its "1003" is 0x03EA here).
- **Frame** (every request in the DLL): `node fc addr_hi addr_lo
  value_hi value_lo` + CRC-16. Node is 1 to 31; 0x81 is the vendor's
  broadcast node (the DLL then sends function code 0x85 instead of 0x05).
- **32-bit values** take two registers, high word at the lower address
  (manual: "Start speed H" at 0x0002, "L" at 0x0003).
- **Coil writes** (FC05) use `FF00` for ON and `0000` for OFF. Command
  coils are written ON only; the driver acts on the write.
- Units follow the manual: speed in pps, time in ms, position in pulses
  (the resolution setting, factory 500 pulses per revolution).

## Command coils (FC05, write ON)

| Addr | Action | DLL function | Src | HW |
|---|---|---|---|---|
| 0x000A | Driver reset | `SetReset` | D | |
| 0x000B | Emergency stop | `SetEmgStop` | D | |
| 0x000C | Alarm reset | `SetALMReset` | D | |
| 0x000D | Clear logical (command) position | `ClrLogicalPos` | D | |
| 0x000E | Clear actual (encoder) position | `ClrActualPos` | D | |
| 0x000F | Run / jog CW (continuous) | `ContPulseCW` | M D | |
| 0x0010 | Run / jog CCW (continuous) | `ContPulseCCW` | M D | |
| 0x0011 | Move to absolute position (holding 0x0008) | `ABSMove` | M D | |
| 0x0012 | Move by relative position (holding 0x0008) | `INCMove` | M D | |
| 0x0013 | Start index mode | `IndexModeRun` | D | |
| 0x0014 | Start program mode | — | M | |
| 0x0015 | Start home search | `HomeModeRun` | M D | |
| 0x0016 | Immediate stop | `InstantStop` | M D | |
| 0x0017 | Decelerating stop | `SlowStop` | M D | |
| 0x0018 | Pause program mode | — | M | |
| 0x0019 | End program mode | — | M | |
| 0x001C | Position override: take the new target in holding 0x0008 while moving | — (not in the 2019 DLL) | M | |

## Setting coils (FC01 read / FC05 write)

| Addr | Setting | Src |
|---|---|---|
| 0x0000–0x0009 | User outputs 0–9 | D |
| 0x001E | Limit stop mode (instant / decelerate) | D |
| 0x001F | S-curve accel/decel enable | D |
| 0x0020 | Input filter | D |
| 0x0021 | Software limit enable | D |
| 0x0022 | Home search at power on | D |
| 0x0023 | Program start at power on | D |
| 0x0024 | Stop current fix | D |
| 0x0025–0x0032 | Active level of inputs Start, Step0–5, Mode0–1, Pause, Stop, EMG, Home, AlarmReset | D |
| 0x0033 | Active level of the Servo On/Off input | D |
| 0x0034 | Limit sensor active level | D |
| 0x0035–0x003D | Active level of general inputs 0–8 | D |
| 0x003E | SD mode | D |
| 0x003F | Control mode | D |
| 0x0040 | Motor direction | D |
| 0x0041 | Output mode (alarm) | D |

## Input status (FC02, read only)

| Addr | Signal | Src |
|---|---|---|
| 0x0000 | Drive start input | D |
| 0x0001–0x0006 | Step select 0–5 | D |
| 0x0007–0x0008 | Mode 0–1 | D |
| 0x0009 | Pause | D |
| 0x000A | Decelerating stop | D |
| 0x000B | Emergency stop | D |
| 0x000C | Home search run | D |
| 0x000D | ORG (home) sensor | D |
| 0x000E | Alarm reset input | D |
| 0x000F | Servo On/Off input | D |
| 0x0010 / 0x0011 | Limit + / Limit − | D |
| 0x0012–0x001B | User inputs 0–9 | D |
| 0x001C | SD mode | D |
| 0x001D | Alarm output | D |
| 0x001E | In-position | D |
| 0x001F / 0x0020 | Compare output 1 / 2 | D |

## Operation registers (FC03 read, FC06/FC16 write)

| Addr | Words | Value | DLL function | Src |
|---|---|---|---|---|
| 0x0002 | 2 | Start speed (pps) | `SetInitStartSpd`, `SetStrSpdChg` | M D T |
| 0x0004 | 2 | Final (max) speed (pps); writable while running | `SetInitMaxSpd`, `SetMaxSpdChg` | M D T |
| 0x0006 | 1 | Acceleration time (ms) | `SetInitAccTime` | M D T |
| 0x0007 | 1 | Deceleration time (ms) | `SetInitDecTime` | M D T |
| 0x0008 | 2 | Target position for ABS/INC/override (pulse, signed) | `SetInitPosition` | M D T |
| 0x000A | 1 | Program start step (0–255) | `SetInitPgmStep` | M D T |
| 0x000B | 1 | Home search type: 0 normal, 1 limit, 2 zero, 3 torque | `SetInitHomeRunMode` | M D T |

`SetInitDrvSet` writes 0x0002–0x0007 in one FC16 request (6 registers).

## Home search registers (FC03 / FC06 / FC16)

| Addr | Words | Value | Src |
|---|---|---|---|
| 0x13BA | 2 | Max speed (pps) | M D T |
| 0x13BC | 2 | Start speed (pps) | M D T |
| 0x13BE | 1 | Acceleration time (ms) | M D T |
| 0x13BF | 1 | Deceleration time (ms) | M D T |
| 0x13C0 | 1 | Direction: 0 CW, 1 CCW | M D T |
| 0x13C1 | 2 | Offset (pulse) | D T |
| 0x13C3 | 2 | Position set after home (pulse) | D T |
| 0x13C5 | 1 | ORG signal level | D T |
| 0x13C6 | 1 | Torque for torque home search | D T |

## Parameter registers (FC03 / FC06 / FC16)

| Addr | Words | Value | Src |
|---|---|---|---|
| 0x13EE–0x13F6 | 2 each | Start speed 1–5 (program/index) | D |
| 0x13F8–0x1400 | 2 each | Max speed 1–5 | D |
| 0x1402–0x1406 | 1 each | Delay time 1–5 | D |
| 0x1407–0x140B | 1 each | Acceleration time 1–5 | D |
| 0x140C–0x1410 | 1 each | Deceleration time 1–5 | D |
| 0x1411 | 1 | S-curve time | D |
| 0x1412 | 2 | Software limit + (pulse) | D |
| 0x1414 | 2 | Software limit − (pulse) | D |
| 0x1416–0x141A | 1 each | Output ON time 1–5 | D |
| 0x141B–0x1426 | — | Compare 1 / 2: mode, pulse width, period, position | D |
| 0x1427 | 1 | Resolution (list index; 42–60 mm motors: 0 = 500 … 9 = 10000 PPR) | D T |
| 0x1428 | 1 | Motor response (gain) | D |
| 0x1429 | 1 | Stop current (%) | D |
| 0x1450 | 1 | Baud rate | D |
| 0x1451 | 1 | Parity | D |
| 0x1452 | 1 | Stop bits | D |
| 0x1453 | 1 | Response wait time | D |

Spot checks against the AiC-MT list (subtract 1 from its numbers) agree:
Start Speed1 5103 = 0x13EE, Software Limit± 5139/5141 = 0x1412/0x1414,
Resolution 5160 = 0x1427, Stop Current 5162 = 0x1429. One difference:
AiC-MT names 5161 (0x1428) "Speed Filter", the DLL "MotorActResp".

## Monitoring registers (FC04, read only)

| Addr | Words | Value | DLL function | Src |
|---|---|---|---|---|
| 0x0064 | 4 | Firmware version (ASCII) | `GetSofVer` | D |
| 0x0068 | 5 | Model name (ASCII) | `GetModName` | D |
| 0x0075–0x007C | 1 each | Start address and size of each Modbus area | `Get*StartAddress`, `Get*Quantity` | D |
| 0x03E7 | 16 | Monitor block 0x03E7–0x03F6 in one read | `MonitorData` | D |
| 0x03E8 | 2 | Logical (command) position (pulse, signed) | `GetLogicalPos` | D T |
| 0x03EA | 2 | Actual (encoder) position (pulse, signed) | `GetActualPos` | D T |
| 0x03EC | 2 | Logical speed (pps) | `GetLogicalDrvSpd` | D T |
| 0x03EE | 2 | Actual speed (pps) | `GetActualDrvSpd` | D T |
| 0x03F0 | 1 | Motor speed (rpm) | `GetMotorRPM` | D |
| 0x03F1 | 1 | Current program step | `GetCurPgmNo` | D, T disagrees |
| 0x03F2 | 1 | Driver mode (running mode) | `GetDriverMode` | D, T disagrees |
| 0x03F3 | 1 | Alarm code (0 = no alarm) | `GetErrorSt` | D T |
| 0x03F4 | 1 | I/O status word 1 (the AiC-MT list calls this address "Warning") | `GetParallelIO1` | D, T disagrees |

`GetBaudrate` reads 0x03EF (1 word), which overlaps the second word of
the actual speed; treat it as unconfirmed.

Where **T disagrees**: the AiC-MT list puts Running Mode at 1000
(0x03E7) and Program Step at 1011 (0x03F2), while the AiC-D DLL reads the
driver mode at 0x03F2 and the program step at 0x03F1. Trust the DLL for
the AiC-D and confirm on the bench.

## Open points

1. **Servo on/off by communication.** The 2019 DLL has no command for it,
   only the active level of the Servo On/Off input pin (coil 0x0033) and
   its state (input 0x000F). The AiC-MT has a servo register (its number
   2, address 0x0001); on the AiC-D the DLL uses 0x0001 for other FC16
   writes, so the AiC-D likely has no such register. Check the atMotion Modbus map
   report, or plan servo on/off on the I/O pin.
2. **Position override coil 0x001C** is in the manual but not in the 2019
   DLL; it may need newer firmware. Read the firmware version (0x0064)
   on the bench.
3. **Alarm codes** for 0x03F3 are named only by the AiC-MT list (1
   over-current … 17 home search error); confirm on the bench.
4. Frames whose address is computed at run time (program-mode steps,
   `GetBitSetGroup`, `GetExInputGroup`, `GetParallelIO2/3`) are left out.

## Bench check plan (read only, no motion)

With the operator present and the motor axis clear, over the sLAN_all:
read 0x0064 (version), 0x0068 (model), 0x0075–0x007C (area sizes),
0x03E7 ×16 (monitor block) and 0x03F3 (alarm). These requests cannot
move the motor. Mark each row ✅ only after its value makes sense.
