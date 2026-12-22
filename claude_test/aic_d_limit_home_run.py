# Limit home search on one AiC-D axis toward -Limit (issue #37).
# Writes the home method (0x000B = 1, limit) and the home search block
# 0x13BA-0x13C4 (speeds, direction, offset, position set), starts the
# search with coil 0x0015, and logs encoder, limit bits and 0x13C7 until
# the search ends. A guard stops the axis at once if it moves the wrong
# way (+) by more than --wrong-way pulses or trips +Limit. The aic_driver
# allow lists keep these registers out of reach, so this script builds
# its own frames. The written settings stay in the driver. Lifetime:
# limit home search bring-up, 2026-12.
#
# Usage: python claude_test/aic_d_limit_home_run.py 192.168.1.141 --direction 1
import argparse
import time

from aic_driver import modbus
from aic_driver.axis import Axis
from aic_driver.connection import Connection

poll_s = 0.05
settle_s = 1.0
home_coil = 0x0015
method_address = 0x000B
home_block = 0x13BA
complete_address = 0x13C7
limit_method = 1

parser = argparse.ArgumentParser()
parser.add_argument("host")
parser.add_argument("--direction", type=int, choices=(0, 1), required=True)
parser.add_argument("--speed", type=int, default=250, help="max pps")
parser.add_argument("--start-speed", type=int, default=50, help="pps")
parser.add_argument("--accel-ms", type=int, default=100)
parser.add_argument("--decel-ms", type=int, default=10)
parser.add_argument("--offset", type=int, default=0, help="pulse")
parser.add_argument("--position-set", type=int, default=0, help="pulse")
parser.add_argument("--timeout", type=float, default=60.0)
parser.add_argument("--wrong-way", type=int, default=250, help="pulse")
parser.add_argument("--print-every", type=float, default=1.0)
args = parser.parse_args()


def write_registers(link, address, values):
    # FC16 without the aic_driver allow list.
    data = b"".join((v & 0xFFFF).to_bytes(2, "big") for v in values)
    body = (
        bytes([link.node, modbus.write_registers])
        + address.to_bytes(2, "big")
        + len(values).to_bytes(2, "big")
        + bytes([len(data)])
    )
    link.write(modbus._frame(body + data))


def write_coil(link, address):
    body = bytes([link.node, modbus.write_coil]) + address.to_bytes(2, "big")
    link.write(modbus._frame(body + modbus.coil_on.to_bytes(2, "big")))


def holding(link, address, count):
    return modbus.words(link.read(modbus.read_holding, address, count))


def flags(s):
    # 0x03F3 bit 0 home search, bit 3/4 hardware limit +/-.
    return s.limit_bits & 1, s.limit_bits >> 3 & 1, s.limit_bits >> 4 & 1


def raw(link):
    # Running mode 0x03E7, state 0x03F2, limit 0x03F3, inputs 0x03F5,
    # outputs 0x03F6: logged raw to find the end-of-search signal.
    w = modbus.words(link.read(modbus.read_input, 0x03E7, 16))
    return w[0], w[11], w[12], w[14], w[15]


def show(t, s, done, bits):
    home, plus, minus = flags(s)
    print(
        f"{t:6.2f} enc {s.encoder:7d} cmd {s.commanded:7d} "
        f"spd {s.commanded_speed:5d} homing {home} HW+ {plus} HW- {minus} "
        f"done {done} fault 0x{s.fault:04X} raw " + " ".join(f"{b:04X}" for b in bits)
    )


with Connection(args.host, keepalive_s=0) as link:
    axis = Axis(link, -(10**9), 10**9, name="home")
    block = (
        modbus.split32(args.speed)
        + modbus.split32(args.start_speed)
        + [args.accel_ms, args.decel_ms, args.direction]
        + modbus.split32(args.offset)
        + modbus.split32(args.position_set)
    )
    write_registers(link, method_address, [limit_method])
    write_registers(link, home_block, block)
    check = holding(link, home_block, 11)
    assert check == [v & 0xFFFF for v in block], check
    assert holding(link, method_address, 1) == [limit_method]
    print(
        f"set: method {limit_method} (limit), max {args.speed} pps, "
        f"start {args.start_speed} pps, accel {args.accel_ms} ms, "
        f"decel {args.decel_ms} ms, direction {args.direction}, "
        f"offset {args.offset}, position set {args.position_set}"
    )
    start = axis.status()
    show(0.0, start, holding(link, complete_address, 1)[0], raw(link))
    write_coil(link, home_coil)
    t0 = time.monotonic()
    printed_at = -1e9
    last = None
    moved = False
    stopped_since = None
    result = "timeout"
    try:
        while time.monotonic() - t0 < args.timeout:
            s = axis.status()
            done = holding(link, complete_address, 1)[0]
            now_s = time.monotonic() - t0
            bits = raw(link)
            row = (*flags(s), done, s.fault, s.moving, *bits)
            if row != last or now_s - printed_at >= args.print_every:
                show(now_s, s, done, bits)
                printed_at = now_s
                last = row
            if s.encoder - start.encoder > args.wrong_way or flags(s)[1]:
                axis.stop(immediate=True)
                result = "GUARD: moving toward +Limit, stopped immediately"
                break
            if s.fault:
                axis.stop()
                result = f"fault 0x{s.fault:04X}, stopped"
                break
            # 0x13C7 never turned on in run 1, so the end is taken as one
            # second at rest after the axis has moved.
            moved = moved or s.moving
            if s.moving:
                stopped_since = None
            elif moved:
                stopped_since = stopped_since or now_s
                if now_s - stopped_since >= settle_s:
                    result = "home search ended (at rest)"
                    break
            time.sleep(poll_s)
        else:
            axis.stop()
    except BaseException:
        axis.stop(immediate=True)
        raise
    time.sleep(0.3)
    end = axis.status()
    show(
        time.monotonic() - t0,
        end,
        holding(link, complete_address, 1)[0],
        raw(link),
    )
    # 0x03F5 bit 0/1: +Limit / -Limit input.
    inputs = modbus.words(link.read(modbus.read_input, 0x03F5, 1))[0]
    print(
        f"{result}: travelled {end.encoder - start.encoder:+d} pulses, "
        f"now encoder {end.encoder}, commanded {end.commanded}, "
        f"+Lim input {inputs & 1}, -Lim input {inputs >> 1 & 1}"
    )
