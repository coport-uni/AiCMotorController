# AiC-D Modbus RTU register map

The register map of the Autonics AiC-D driver used here (set AiC-56LA =
driver AiC-D-56LA + motor Ai-M-56LA). The vendor's communication manual
is not public, so the map is assembled from the vendor's own tools and
library.

**Checked on two real drivers on 2026-12-15: the reads, and a relative
move (profile 0x0002–0x0007, distance 0x0008, coil 0x0012).** Other
writes have not been tried yet. See [Bench results](#bench-results-2026-12-15). The
"HW" column turns to ✅ only after a read or write on the bench with the
operator present (shared CLAUDE.md §5.1).

## Sources

| Tag | Source | Trust |
|---|---|---|
| **A** | atMotion 2.0.5 "ModBus Memory Map Table" report for **Device Name: AiC Series**, exported 2026-12-11, [ModbusMemoryAiC.pdf](ModbusMemoryAiC.pdf) | Vendor tool, this driver series; the primary reference |
| **M** | AiC user manual MMD-AiCU1-V3.4 §10.3, [manuals/AiC_User_Manual_MMD-AiCU1-V3.4_EN.pdf](manuals/AiC_User_Manual_MMD-AiCU1-V3.4_EN.pdf) | Vendor document for this driver |
| **D** | Request frames built by the vendor library [software/AiC_Library/x64/AiCLibrary.dll](software/AiC_Library/x64/AiCLibrary.dll) (2019-09), recovered by reading its machine code with [claude_test/aic_dll_frames.py](../../claude_test/aic_dll_frames.py); full list in [claude_test/aic_dll_frames_20261211.csv](../../claude_test/aic_dll_frames_20261211.csv) | Exactly what the vendor library sends; meaning taken from the function name in `Library.h` |
| **T** | AiC-MT (Modbus TCP model): ACSMotion library manual MMD-AIC-MTL-V1.2 ch. 7 and the atMotion report for **AiC-MT Series**, [../aic_mt/ModbusMemoryMT.pdf](../aic_mt/ModbusMemoryMT.pdf) | Sister product with a different layout; never used for the AiC-D |

Every address that **A** and **D** (or **M**) both cover agrees. **A**
corrected two meanings that the DLL function names had suggested
(0x03F2 and 0x03F3, see below). **T** differs from the AiC-D in the
command coils (AiC-MT: 0x0064–0x0075), in 0x1388–0x13B5 and from input
register 0x03F0 on, so it is no longer used here.

## Conventions

- **Addresses are protocol addresses (0-based)**, as they appear in the
  frame. **A** and **M** also give 6-digit numbers that are 1-based with
  a type prefix: `0` coil, `1` input, `3` input register, `4` holding
  register. So `000016` = coil 0x000F, `301011` = input register 0x03F2,
  `405051` = holding register 0x13BA.
- **Frame** (every request in the DLL): `node fc addr_hi addr_lo
  value_hi value_lo` + CRC-16. Node is 1 to 31; 0x81 is the vendor's
  broadcast node (the DLL then sends function code 0x85 instead of 0x05).
- **32-bit values** take two registers, high word at the lower address
  (manual: "Start speed H" at 0x0002, "L" at 0x0003).
- **Coil writes** (FC05) use `FF00` for ON and `0000` for OFF. Command
  coils are written ON only; the driver acts on the write.
- **Bit fields** ("bit n") are bits of one 16-bit register, bit 0 the
  least significant.
- Units follow the manual: speed in pps, time in ms, position in pulses
  (the resolution setting, factory 500 pulses per revolution).

## Command coils (FC05, write ON)

| Addr | Action | atMotion name | DLL function | Src | HW |
|---|---|---|---|---|---|
| 0x000A | Driver reset | Reset | `SetReset` | A D | |
| 0x000B | Emergency stop | EMG | `SetEmgStop` | A D | ✅ |
| 0x000C | Alarm reset | Alarm Reset | `SetALMReset` | A D | ✅ servo off ≈ 1.5 s |
| 0x000D | Clear logical (command) position | Clear Logic Position | `ClrLogicalPos` | A D | |
| 0x000E | Clear actual (encoder) position | Clear Real Position | `ClrActualPos` | A D | |
| 0x000F | Run / jog CW (continuous) | Run CW | `ContPulseCW` | A M D | |
| 0x0010 | Run / jog CCW (continuous) | Run CCW | `ContPulseCCW` | A M D | |
| 0x0011 | Move to absolute position (holding 0x0008) | Go ABS Position | `ABSMove` | A M D | ✅ |
| 0x0012 | Move by relative position (holding 0x0008) | Go Relative Position | `INCMove` | A M D | ✅ |
| 0x0013 | Start index mode | Start Index Mode | `IndexModeRun` | A D | |
| 0x0014 | Start program mode | Start Program Mode | — | A M | |
| 0x0015 | Start home search | Home Search | `HomeModeRun` | A M D | ✅ limit search, motor 2, 2026-12-22 |
| 0x0016 | Immediate stop | Stop Direct | `InstantStop` | A M D | ✅ |
| 0x0017 | Decelerating stop | Stop Slow | `SlowStop` | A M D | ✅ |
| 0x0018 | Pause program mode | Pause | — | A M | |
| 0x0019 | End program mode | Stop Program Mode | — | A M | |
| 0x001A | Delete the stored program | Delete Program Mode | — | A | |
| 0x001C | Position override: take a new 0x0008 while moving. During an absolute move 0x0008 is the new absolute target; during a relative move it is **added to the current target** | PositionOverride | — (not in the 2019 DLL) | A M | ✅ |
| 0x14BB | Memory initialize (factory reset). **Never write.** | Memory Initialize | — | A | |

There is **no servo-on command coil**. Servo off is a setting bit, see
holding register 0x138A below.

## Output coils (FC01 read / FC05 write)

| Addr | Setting | Src |
|---|---|---|
| 0x0000–0x0009 | User outputs 0–9 (atMotion "Output0"–"Output9") | A D |

## Setting bits: holding registers 0x1388–0x138A

**A** lists these settings as bits of three holding registers. **D**
writes the same settings as coils 0x001E–0x0041, in the same order and
the same count (36), so each coil is very likely a single-bit view of
the register bit beside it. That the two are the same storage is not
confirmed yet.

| Register.bit | DLL coil | Setting | Src |
|---|---|---|---|
| 0x1388.0 | 0x001E | Limit stop mode (instant / decelerate) | A D |
| 0x1388.1 | 0x001F | S-curve accel/decel enable | A D |
| 0x1388.2 | 0x0020 | Input filter select | A D |
| 0x1388.3 | 0x0021 | Software limit enable | A D |
| 0x1388.4 | 0x0022 | Home search at power on | A D |
| 0x1388.5 | 0x0023 | Program start at power on | A D |
| 0x1388.6 | 0x0024 | Stop current fix | A D |
| 0x1388.7–15 | 0x0025–0x002D | Active level of inputs Start, Step0/+Run/+Jog, Step1/−Run/−Jog, Step2/SSP0, Step3/SSP1, Step4/MSP0, Step5/MSP1, MD0/HMD0, MD1/HMD1 | A D |
| 0x1389.0–4 | 0x002E–0x0032 | Active level of inputs Pause, Stop, EMG, Home, Alarm Reset | A D |
| 0x1389.5 | 0x0033 | Active level of the Servo On/Off input | A D |
| 0x1389.6 | 0x0034 | Active level of the ± limit inputs | A D |
| 0x1389.7–15 | 0x0035–0x003D | Active level of general inputs IN0–IN8 | A D |
| 0x138A.0 | 0x003E | SD | A D |
| 0x138A.1 | 0x003F | Control mode | A D |
| 0x138A.2 | 0x0040 | Motor direction | A D |
| 0x138A.3 | 0x0041 | Output mode (alarm) | A D |
| 0x138A.4 | — | IN8 / brake output select | A |
| 0x138A.5 | — | **Servo Off** | A |
| 0x138A.6 | — | Brake Off | A |

To change one bit, read the register, change the bit and write it back
with FC06: the same word holds the motor direction and other settings.

## Input status (FC02, read only)

Not in **A**; from the DLL only.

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
| 0x0002 | 2 | Start speed (pps) | `SetInitStartSpd`, `SetStrSpdChg` | M D |
| 0x0004 | 2 | Final (max) speed (pps); writable while running | `SetInitMaxSpd`, `SetMaxSpdChg` | M D |
| 0x0006 | 1 | Acceleration time (ms) | `SetInitAccTime` | M D |
| 0x0007 | 1 | Deceleration time (ms) | `SetInitDecTime` | M D |
| 0x0008 | 2 | Target position for ABS/INC/override (pulse, signed) | `SetInitPosition` | M D |
| 0x000A | 1 | Program start step (0–255) | `SetInitPgmStep` | M D |
| 0x000B | 1 | Home search method: 0 normal, 1 limit, 2 zero, 3 torque (factory 0; motor 2 set to 1 on 2026-12-22) | `SetInitHomeRunMode` | A M D |

`SetInitDrvSet` writes 0x0002–0x0007 in one FC16 request (6 registers).
**A** lists only 0x000B of this block; the rest is confirmed by **M**
and **D**.

## Home search registers (FC03 / FC06 / FC16)

| Addr | Words | Value | Src |
|---|---|---|---|
| 0x13BA | 2 | Max speed (pps) | A M D |
| 0x13BC | 2 | Start speed (pps) | A M D |
| 0x13BE | 1 | Acceleration time (ms) | A M D |
| 0x13BF | 1 | Deceleration time (ms) | A M D |
| 0x13C0 | 1 | Direction: 0 CW, 1 CCW | A M D |
| 0x13C1 | 2 | Offset (pulse) | A D |
| 0x13C3 | 2 | Position set after home (pulse) | A D |
| 0x13C5 | 1 | ORG signal level | A D |
| 0x13C6 | 1 | Torque for torque home search | A D |
| 0x13C7 | 1 | Home search complete; **stayed 0 through five finished searches** on motor 2 | A |

Bench, motor 2, 2026-12-22 (issue #37,
[claude_test/aic_d_limit_home_run.py](../../claude_test/aic_d_limit_home_run.py)):

- Factory values: method 0, max 10000 pps, start 500 pps, accel and
  decel 10 ms, direction 0, offset 0, position set 0.
- Limit search (method 1), direction 1 (CCW) runs toward -Limit. The
  axis stops about 25 pulses past the sensor edge, comes back at the
  start speed and stops on the edge. Five searches from +1000 to +5700
  pulses away all ended on the same edge within 1 pulse.
- **Offset** moves on from the edge by that many pulses, and that point
  becomes the new 0. **Position set** is the value the position takes
  at the end. Offset 125 with position set 125 parks the axis 5 mm off
  the sensor, reading 125, so 0 stays on the sensor edge.
- Neither 0x13C7 nor 0x03F3 bit 0 turns on in a search that ends
  normally. The end shows in the running mode 0x03E7 (5 during the
  search, 6 at rest) and the In-position output (0x03F6 bit 1).
- **0x03F3 bit 0 is the home search error.** A stop during a search
  sets it (manual 8.1.1.1): one search on motor 2 was stopped near the
  sensor after a status read was answered with exception 4, and stayed
  at 29 pulses with in-position off. While the bit is set the driver
  refuses moves and the home search coil with exception 4; an alarm
  reset (coil 0x000C) clears it, with the servo off for about 1.5 s.
- The settings written with FC16 read back at once. Whether they
  survive a power cycle is not checked yet.

## Parameter registers (FC03 / FC06 / FC16)

| Addr | Words | Value | Src |
|---|---|---|---|
| 0x13EE–0x13F6 | 2 each | Start speed 1–5 (program/index) | A D |
| 0x13F8–0x1400 | 2 each | Max speed 1–5 | A D |
| 0x1402–0x1406 | 1 each | Delay time 1–5 | A D |
| 0x1407–0x140B | 1 each | Acceleration time 1–5 | A D |
| 0x140C–0x1410 | 1 each | Deceleration time 1–5 | A D |
| 0x1411 | 1 | S-curve time | A D |
| 0x1412 | 2 | Software limit + (pulse) | A D |
| 0x1414 | 2 | Software limit − (pulse) | A D |
| 0x1416–0x141A | 1 each | Output ON time 1–5 | A D |
| 0x141B / 0x1421 | 1 | Compare 1 / 2 mode | A D |
| 0x141C / 0x1422 | 1 | Compare 1 / 2 pulse width | A D |
| 0x141D / 0x1423 | 2 | Compare 1 / 2 period | A D |
| 0x141F / 0x1425 | 2 | Compare 1 / 2 position | A D |
| 0x1427 | 1 | Resolution (list index; 42–60 mm motors: 0 = 500 … 9 = 10000 PPR) | A D |
| 0x1428 | 1 | Speed filter (DLL: "MotorActResp", motor response) | A D |
| 0x1429 | 1 | Stop current (%) | A D |
| 0x142A | 1 | PI gain | A |
| 0x142B | 1 | In-position | A |
| 0x142C | 1 | P gain | A |
| 0x142D | 1 | I gain | A |
| 0x1450 | 1 | Baud rate | A D |
| 0x1451 | 1 | Parity | A D |
| 0x1452 | 1 | Stop bits | A D |
| 0x1453 | 1 | Response wait time | A D |
| 0x14BA | 1 | Select model. **Do not write.** | A |

## Monitoring registers (FC04, read only)

| Addr | Words | Value | DLL function | Src |
|---|---|---|---|---|
| 0x0064 | 4 | Firmware version (ASCII) | `GetSofVer` | D |
| 0x0068 | 5 | Model name (ASCII) | `GetModName` | D |
| 0x0075–0x007C | 1 each | Start address and size of each Modbus area | `Get*StartAddress`, `Get*Quantity` | D |
| 0x03E7 | 1 | Running mode (6 at rest, 5 during a home search; bench 2026-12-22); also the start of the 16-word block 0x03E7–0x03F6 that `MonitorData` reads at once | `MonitorData` | A D |
| 0x03E8 | 2 | Logical (command) position (pulse, signed) | `GetLogicalPos` | A D |
| 0x03EA | 2 | Actual (encoder) position (pulse, signed) | `GetActualPos` | A D |
| 0x03EC | 2 | Logical speed (pps) | `GetLogicalDrvSpd` | A D |
| 0x03EE | 2 | Actual speed (pps) | `GetActualDrvSpd` | A D |
| 0x03F0 | 1 | Motor speed (rpm) | `GetMotorRPM` | A D |
| 0x03F1 | 1 | Current program step | `GetCurPgmNo` | A D |
| 0x03F2 | 1 | Alarm and state bits, table below | `GetDriverMode` | A D |
| 0x03F3 | 1 | Limit and home bits, table below | `GetErrorSt` | A D |
| 0x03F4 | 1 | Input bits 1, table below | `GetParallelIO1` | A D |
| 0x03F5 | 1 | Input bits 2, table below | — | A |
| 0x03F6 | 1 | Output bits, table below | — | A |

`GetBaudrate` reads 0x03EF (1 word), which overlaps the second word of
the actual speed; treat it as unconfirmed.

The DLL names suggested a driver mode at 0x03F2 and an alarm code at
0x03F3. **A** shows both are bit fields, so read them bit by bit.

### Bits of 0x03F2 (alarms and state)

| Bit | Meaning | Bit | Meaning |
|---|---|---|---|
| 0 | Over-current | 8 | Motor alignment |
| 1 | Over-speed | 9 | Command speed |
| 2 | Position following | 10 | Input voltage |
| 3 | Overload | 11 | In-position |
| 4 | Overheating | 12 | EEPROM |
| 5 | Motor connection | 13 | Emergency stop |
| 6 | Encoder connection | 14 | Program mode |
| 7 | Regenerative voltage | 15 | Index mode |

### Bits of 0x03F3 (limits and home)

| Bit | Meaning |
|---|---|
| 0 | Home search error (bench, motor 2, 2026-12-22: set by a stop during a search, cleared by alarm reset) |
| 1 / 2 | Software limit + / − |
| 3 / 4 | Hardware limit + / − |
| 5 | Overload |

### Bits of 0x03F4 (inputs 1)

| Bit | Input | Bit | Input |
|---|---|---|---|
| 0 | Start | 8 | MD1/HMD1 |
| 1 | Step0/+Run/+Jog | 9 | Pause |
| 2 | Step1/−Run/−Jog | 10 | Stop |
| 3 | Step2/SSP0 | 11 | EMG |
| 4 | Step3/SSP1 | 12 | Home |
| 5 | Step4/MSP0 | 13 | Alarm Reset |
| 6 | Step5/MSP1 | 14 | Servo On/Off |
| 7 | MD0/HMD0 | 15 | ORG |

### Bits of 0x03F5 (inputs 2)

| Bit | Input |
|---|---|
| 0 / 1 | +Limit / −Limit |
| 2–10 | IN0–IN8 (IN8 doubles as brake) |
| 11 | SD |

### Bits of 0x03F6 (outputs)

| Bit | Output |
|---|---|
| 0 | Alarm |
| 1 | In-position |
| 2 / 3 | Compare 1 / 2 |
| 4 | **Servo On** (state) |

## Open points

1. **Servo on/off.** The AiC needs no servo-on command: the driver
   powers the motor whenever the Servo On/Off input (CN pin 16) is not
   active, and cuts it while that input is active (manual §9.1.2.12).
   The "Servo Off" parameter, holding register 0x138A bit 5 (**A**),
   does the same by communication: Enable cuts the phase current,
   Disable restores it, and it cannot be changed while the motor runs
   (manual §12.3.7). The servo state is 0x03F6 bit 4. Still unknown:
   the factory active level of the input (0x1389 bit 5), which decides
   whether an unwired pin means servo off, and whether 0x138A bit 5
   survives a power cycle. The EMG command stops the motor without
   servo off (manual §9.1.2.4). **The Ai-M-56LA has no brake**: on the
   hoist (Z) axis a servo off drops the load, so test this bit only
   with the load set down.
2. **Position override coil 0x001C** is confirmed by **A** and **M** but
   absent from the 2019 DLL; read the firmware version (0x0064) to see
   whether the driver is newer.
3. **0x1388–0x138A versus coils 0x001E–0x0041**: same order and count,
   storage not confirmed. Reading both on the bench settles it.
4. **Not in A**: operation registers 0x0002–0x000A, FC02 inputs, and the
   FC04 identity registers 0x0064–0x007C. They rest on **M** and **D**.
5. Frames whose address the DLL computes at run time (program-mode steps,
   `GetBitSetGroup`, `GetExInputGroup`, `GetParallelIO2/3`) are left out.

## Bench check plan (read only, no motion)

With the operator present and the motor axis clear, over the sLAN_all,
read:

- FC04: 0x0064 (version), 0x0068 (model), 0x0075–0x007C (area sizes),
  0x03E7 ×16 (monitor block, including the bit fields 0x03F2–0x03F6).
- FC03: 0x1388–0x138A (setting bits) and 0x13C7 (home complete).
- FC01: coils 0x001E–0x0041, to compare with 0x1388–0x138A.

These requests cannot move the motor. Mark each row ✅ only after its
value makes sense. Never write 0x14BA or 0x14BB.

## Bench results 2026-12-15

Two AiC-D-56LA drivers, node 1 each, one per sLAN_all (motor 1 on
SLAN_1 at 192.168.1.140, motor 2 on SLAN_2 at 192.168.1.141, port 4001), motors idle, **I/O cable not connected**
(only power, motor and RS-485), run by
[claude_test/aic_d_readonly_probe.py](../../claude_test/aic_d_readonly_probe.py).
Both answered all 9 reads with valid CRC and gave identical values (two
new, idle units); logs:
[motor 1](../../claude_test/aic_d_readonly_probe_20261215_motor1.log),
[motor 2](../../claude_test/aic_d_readonly_probe_20261215_motor2.log).

| Read | Value | Meaning |
|---|---|---|
| FC04 0x0064 ×4 | `180508A5` | Firmware version (ASCII) ✅ |
| FC04 0x0068 ×5 | `AiC-D-56LA` | Model name (ASCII) ✅ |
| FC04 0x0075 ×8 | 0, 0, 0, 0, 2, 0, 0x64, 0 | Area info answers; meaning of each word not known yet |
| FC04 0x03E7 ×16 | all 0 except 0x03F6 = 0x0012 | Idle at position 0, no alarm, outputs In-position + **Servo On** ✅ |
| FC03 0x1388–0x138A | 0xFF80, 0xFFFF, 0x0003 | All input levels [H]; SD = 1, control mode = 1; motor direction 0; Servo Off 0 ✅ |
| FC01 0x001E ×36 | same bits as 0x1388–0x138A | Setting coils and register bits hold the same values ✅ |
| FC03 0x13C7 | 0 | Home search not done ✅ |
| FC03 0x1427 | 0 | Resolution 500 PPR, the factory value ✅ |
| FC03 0x1450 ×4 | 4, 0, 1, 2 | Baud index 4 (115200, the factory value), parity 0 (none); the stop-bit and wait codes are not decoded yet |

What this settles:

- **Servo on at power-up, confirmed.** The Servo On/Off input level is
  [H] (0x1389 bit 5 = 1). With the I/O cable unplugged the pin is
  inactive, and the servo is on (0x03F6 bit 4 = 1) without any command.
  All input bits (0x03F4, 0x03F5) read 0, as expected with no cable.
- **Setting coils = register bits**, at least in value (open point 3).
- **Firmware 180508A5** is older than the 2019 DLL, yet it supports
  override coil 0x001C (stage 1, below).
- Reads cannot tell the two drivers apart: their values are identical.

### First motion: one revolution and back

Same setup. The user approved the run ("좋아 1,2 번 순서대로 기동해줘")
in answer to the question whether the axes were clear and the operator
at the bench, and saw both motors turn ("둘다 움직이긴하네"). Run by
[claude_test/aic_d_one_rev_test.py](../../claude_test/aic_d_one_rev_test.py):
FC16 0x0002 ×6 (start 100 pps, max 250 pps, accel 200 ms, decel 200 ms),
FC16 0x0008 ×2 (distance), FC05 0x0012 `FF00`, then the monitor block
read about every 0.17 s. Logs:
[motor 1](../../claude_test/aic_d_one_rev_test_20261215_motor1.log),
[motor 2](../../claude_test/aic_d_one_rev_test_20261215_motor2.log).

| Motor | Move | Commanded (0x03E8) | Encoder (0x03EA) | Error | Time to in-position |
|---|---|---|---|---|---|
| 1 | +500 | +500 | +500 (1.000 turn) | 0 | ≈ 2.7 s |
| 1 | −500 | −500 | −500 | 0 | ≈ 2.7 s |
| 2 | +500 | +500 | +500 (1.000 turn) | 0 | ≈ 2.7 s |
| 2 | −500 | −500 | −500 | 0 | ≈ 2.7 s |

A second run of both motors later the same day gave the same result
(logs `aic_d_one_rev_test_20261215_motor{1,2}_run2.log` in
`claude_test/`).

What this settles:

- The drivers accept FC16 and FC05 writes; each answer echoes the
  request header, as Modbus specifies.
- The distance is a signed 32-bit value, high word first: −500 was sent
  as `FF FF FE 0C` and moved backwards.
- **The encoder sees the turn:** 0x03EA follows 0x03E8 with a lag of
  about 15 pulses at 250 pps and ends exactly on the target, and 500
  encoder pulses are one revolution at the factory resolution.
- 0x03F6 bit 1 (In-position) drops when the move starts and comes back
  about 0.5 s after the commanded position reaches the target, once the
  encoder has settled. No alarm bit was set at any time.
- 0x03EE (actual speed) is noisy at this speed (140–316 pps while the
  command is a steady 249 pps); use positions, not speeds, to judge a
  move.

### Stage 1: motor primitives

Same setup, shafts bare, 2026-12-15 from 16:46. The user allowed Claude
to run these tests without asking before each one ("축이 비어 있고
모터만 놓여져 있는 상태이니 확인없이 진행하면 될 것 같아"). Run by
[claude_test/aic_d_stage1_test.py](../../claude_test/aic_d_stage1_test.py),
profile 100-250 pps with 200 ms ramps; logs
`claude_test/aic_d_stage1_20261215_*_motor{1,2}.log`. Both motors gave
the same results. The full runs (16:46-17:06) were not watched; a
shortened rerun of the stops, EMG, chained moves and override (17:18-17:21,
`*_watched_*` logs) was made with the user watching the motors and the
24 V switch at hand, and gave the same results. The user saw both
motors move with no noise or anything unusual. A second watched
rerun (19:10-19:16) repeated the override probe, the 1000 reads,
the 20 reconnects and the second connection on both motors with the
same results, so every stage 1 result now has a watched run.
The full-length stops, EMG, chained moves and override were then
repeated with the user watching (19:21-19:31, `*_watched_full_*`
logs) and passed on both motors. After an alarm reset the servo
comes back before the axis has settled: wait for In-position and
zero speed (about 1.9 s after the reset) before the next move, or
the move is refused as "moving".

| Test | Result |
|---|---|
| Decelerating stop 0x0017, 5 times | Pass. Commanded speed 0 within 0.41-0.45 s; encoder = command after settling |
| Immediate stop 0x0016, 5 times | Pass. Speed 0 within 0.25 s, about half the stopping distance |
| EMG 0x000B, 3 times | Pass. Speed 0 within 0.25 s, 0x03F2 bit 13 on, servo stays on |
| Alarm reset 0x000C after EMG | Clears the alarm, but the **servo turns off for about 1.5 s** (0x03F6 = 0x0003) and the position shifts 0-3 pulses when it comes back |
| 20 absolute moves 0x0011 in a row | Pass, every error 0 |
| New absolute move while moving | Ignored: the driver finishes the first target |
| Override 0x001C, 10 extend + 10 shorten | Pass 20/20: new absolute target, no stop in between, error 0 |
| Override during a relative move | Value is added to the current target (+800, then 1000, ended at +2300) |
| 1000 monitor reads (FC04 ×16) | 0 errors; median 61 ms, p95 67-71 ms, max 106-136 ms |
| 20 reconnects | 20/20; SLAN_2 needed 5.2 s on the first one after about 10 min idle (#18) |
| Second TCP connection | Refused by the box; the first keeps working |

Consequences for the driver:

- **Never send alarm reset with a load on the Z axis.** The motor has
  no brake, so the 1.5 s servo off after the reset would drop it. Use
  the decelerating or immediate stop for routine stops; keep EMG for
  emergencies and reset only with the load set down.
- To change the target of a running move, use override 0x001C with an
  absolute move. A second 0x0011 is ignored, and an override of a
  relative move adds to the target.
- Stage 4 (2026-12-15): an override whose target lies behind the running
  move decelerates, reverses and ends exactly at the new target. At rest
  the override coil is refused with exception 4 and does nothing; while
  the driver finishes a move it refuses the absolute-move coil with
  exception 4 too. A refused coil is not executed, so it can be sent
  again. The speed registers 0x03EC and 0x03EE hold the magnitude only.
- One exchange takes about 61 ms (p95 up to 71 ms), so a cycle with one
  read and one write runs at about 7 Hz, and the plan's 10 Hz needs one
  exchange per cycle.
