# Read-only check of the +/-Limit inputs on one AiC-D driver (issue #33).
# Sends only FC03/FC04 reads; never moves the motor or changes a setting.
# Lifetime: limit-sensor bring-up, 2026-12. Numeric literals are register
# addresses and bit positions from docs/aic_d/aic_d_modbus_map.md.
#
# Usage: python claude_test/aic_d_limit_input_check.py 192.168.1.141 --seconds 5
import argparse
import time

from aic_driver import modbus
from aic_driver.connection import Connection

monitor_address = 0x03E7  # 0x03E7-0x03F6, 16 words
monitor_count = 16

parser = argparse.ArgumentParser()
parser.add_argument("host")
parser.add_argument("--node", type=int, default=1)
parser.add_argument("--seconds", type=float, default=5.0)
parser.add_argument("--period", type=float, default=0.5)
args = parser.parse_args()

with Connection(args.host, node=args.node, keepalive_s=0) as link:
    settings = modbus.words(link.read(modbus.read_holding, 0x1388, 3))
    print(f"0x1388 = 0x{settings[0]:04X}  limit stop mode (bit0) = {settings[0] & 1}")
    print(
        f"0x1389 = 0x{settings[1]:04X}  limit active level (bit6) = {settings[1] >> 6 & 1}"
    )
    print(
        f"0x138A = 0x{settings[2]:04X}  motor direction (bit2) = {settings[2] >> 2 & 1}"
    )
    print(
        "time     encoder  0x03F2 0x03F3 0x03F5  +Lim(F5.0) -Lim(F5.1)  HW+(F3.3) HW-(F3.4)"
    )
    t0 = time.monotonic()
    while time.monotonic() - t0 < args.seconds:
        w = modbus.words(link.read(modbus.read_input, monitor_address, monitor_count))
        encoder = modbus.int32(w[3], w[4])
        f2, f3, f5 = w[11], w[12], w[14]
        print(
            f"{time.monotonic() - t0:6.2f} {encoder:9d}  0x{f2:04X} 0x{f3:04X} 0x{f5:04X}"
            f"  {f5 & 1:10d} {f5 >> 1 & 1:10d}  {f3 >> 3 & 1:9d} {f3 >> 4 & 1:9d}"
        )
        time.sleep(args.period)
