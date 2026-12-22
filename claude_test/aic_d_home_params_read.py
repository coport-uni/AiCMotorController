# Read-only dump of the AiC-D home search settings (issue #37).
# FC03 only: home method 0x000B, home block 0x13BA-0x13C7, setting bits
# 0x1388-0x138A, plus the monitor block (position, limit bits). Writes
# nothing. Lifetime: limit home search bring-up, 2026-12.
#
# Usage: python claude_test/aic_d_home_params_read.py 192.168.1.141
import argparse

from aic_driver import modbus
from aic_driver.axis import Axis
from aic_driver.connection import Connection

parser = argparse.ArgumentParser()
parser.add_argument("host")
args = parser.parse_args()


def holding(link, address, count):
    return modbus.words(link.read(modbus.read_holding, address, count))


with Connection(args.host, keepalive_s=0) as link:
    method = holding(link, 0x000B, 1)[0]
    names = {0: "normal", 1: "limit", 2: "zero", 3: "torque"}
    print(f"0x000B home method       {method} ({names.get(method, '?')})")
    w = holding(link, 0x13BA, 14)
    print(f"0x13BA max speed         {modbus.int32(w[0], w[1])} pps")
    print(f"0x13BC start speed       {modbus.int32(w[2], w[3])} pps")
    print(f"0x13BE accel time        {w[4]} ms")
    print(f"0x13BF decel time        {w[5]} ms")
    print(f"0x13C0 direction         {w[6]} (0 CW, 1 CCW)")
    print(f"0x13C1 offset            {modbus.int32(w[7], w[8])} pulse")
    print(f"0x13C3 position set      {modbus.int32(w[9], w[10])} pulse")
    print(f"0x13C5 ORG level         {w[11]}")
    print(f"0x13C6 torque            {w[12]}")
    print(f"0x13C7 home complete     {w[13]}")
    bits = holding(link, 0x1388, 3)
    print(
        "0x1388-0x138A            "
        + " ".join(f"0x{b:04X}" for b in bits)
        + f"  (power-on home {bits[0] >> 4 & 1}, "
        f"soft limit {bits[0] >> 3 & 1}, motor dir {bits[2] >> 2 & 1})"
    )
    s = Axis(link, -(10**9), 10**9, name="probe").status()
    print(
        f"monitor: encoder {s.encoder}, commanded {s.commanded}, "
        f"0x03F3 0x{s.limit_bits:04X}, fault 0x{s.fault:04X}, "
        f"servo {s.servo_on}"
    )
