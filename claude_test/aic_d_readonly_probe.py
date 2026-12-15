"""Read-only first contact with an AiC-D driver through one sLAN_all box.

Sends only Modbus RTU read requests (FC01 coils, FC03 holding registers,
FC04 input registers) over the box's TCP_Server socket, decodes the
answers with docs/aic_d/aic_d_modbus_map.md, and prints them. Any other
function code is refused in build_request(), so the script can never move
the motor, change a setting or turn the servo off.

Intended lifetime: the bench check of the register map when the driver
arrives; a real driver module replaces it afterwards.

Usage:
    python claude_test/aic_d_readonly_probe.py 192.168.1.140 --node 1
    python claude_test/aic_d_readonly_probe.py --dry-run   # print frames
"""

import argparse
import socket
import sys
import time

DEFAULT_SLAN_IP = "192.168.1.140"
DEFAULT_PORT = 4001
DEFAULT_NODE = 1
RESPONSE_TIMEOUT_S = 0.5

# Function codes this script may send. Everything else is refused.
READ_FUNCTIONS = {0x01: "read coils", 0x03: "read holding", 0x04: "read input"}

# Bit names from the atMotion "AiC Series" report (map source A).
BITS_03F2 = [
    "Over-current",
    "Over-speed",
    "Position following",
    "Overload",
    "Overheating",
    "Motor connection",
    "Encoder connection",
    "Regenerative voltage",
    "Motor alignment",
    "Command speed",
    "Input voltage",
    "In-position",
    "EEPROM",
    "Emergency stop",
    "Program mode",
    "Index mode",
]
BITS_03F3 = [
    "Home search",
    "Software limit +",
    "Software limit -",
    "Hardware limit +",
    "Hardware limit -",
    "Overload",
]
BITS_03F4 = [
    "Start",
    "Step0/+Run/+Jog",
    "Step1/-Run/-Jog",
    "Step2/SSP0",
    "Step3/SSP1",
    "Step4/MSP0",
    "Step5/MSP1",
    "MD0/HMD0",
    "MD1/HMD1",
    "Pause",
    "Stop",
    "EMG",
    "Home",
    "Alarm Reset",
    "Servo On/Off",
    "ORG",
]
BITS_03F5 = [
    "+Limit",
    "-Limit",
    "IN0",
    "IN1",
    "IN2",
    "IN3",
    "IN4",
    "IN5",
    "IN6",
    "IN7",
    "IN8/BRAKE",
    "SD",
]
BITS_03F6 = ["Alarm", "In-position", "Compare1", "Compare2", "Servo On"]

# Setting bits of holding 0x1388-0x138A, in order; the first 36 are the
# DLL setting coils 0x001E-0x0041.
SETTING_BITS = [
    "Limit stop mode",
    "S-curve",
    "Input filter",
    "Software limit",
    "Power-on home search",
    "Power-on program start",
    "Stop current fix",
    "Level Start",
    "Level Step0",
    "Level Step1",
    "Level Step2",
    "Level Step3",
    "Level Step4",
    "Level Step5",
    "Level MD0",
    "Level MD1",
    "Level Pause",
    "Level Stop",
    "Level EMG",
    "Level Home",
    "Level Alarm Reset",
    "Level Servo On/Off",
    "Level Limit",
    "Level IN0",
    "Level IN1",
    "Level IN2",
    "Level IN3",
    "Level IN4",
    "Level IN5",
    "Level IN6",
    "Level IN7",
    "Level IN8",
    "SD",
    "Control mode",
    "Motor direction",
    "Output mode (alarm)",
    "IN8/Brake select",
    "Servo Off",
    "Brake Off",
]
SETTING_COIL_START = 0x001E
SETTING_COIL_COUNT = 36


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return bytes([crc & 0xFF, crc >> 8])


def build_request(node, fc, addr, count):
    if fc not in READ_FUNCTIONS:
        raise ValueError(f"function code 0x{fc:02X} is not a read; refused")
    body = bytes([node, fc, addr >> 8, addr & 0xFF, count >> 8, count & 0xFF])
    return body + crc16(body)


def expected_length(fc, count):
    if fc == 0x01:
        return 5 + (count + 7) // 8
    return 5 + 2 * count


def recv_frame(sock, fc, count):
    """Read one answer; stop early on a 5-byte exception frame."""
    want = expected_length(fc, count)
    end = time.perf_counter() + RESPONSE_TIMEOUT_S
    buf = b""
    while len(buf) < want:
        left = end - time.perf_counter()
        if left <= 0:
            break
        sock.settimeout(left)
        try:
            chunk = sock.recv(want - len(buf))
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
        if len(buf) >= 5 and buf[1] == fc | 0x80:
            return buf[:5]
    return buf


def read(sock, node, fc, addr, count):
    """Send one read request. Returns (payload bytes or None, note)."""
    req = build_request(node, fc, addr, count)
    sock.settimeout(0.05)
    try:
        while sock.recv(4096):
            pass
    except socket.timeout:
        pass
    sock.sendall(req)
    rsp = recv_frame(sock, fc, count)
    tag = f"req={req.hex(' ')} rsp={rsp.hex(' ') if rsp else '-'}"
    if not rsp:
        return None, f"no answer  {tag}"
    if crc16(rsp[:-2]) != rsp[-2:]:
        return None, f"bad CRC  {tag}"
    if rsp[0] != node:
        return None, f"wrong node {rsp[0]}  {tag}"
    if rsp[1] == fc | 0x80:
        return None, f"exception code {rsp[2]}  {tag}"
    return rsp[3:-2], tag


def words(payload):
    return [
        int.from_bytes(payload[i : i + 2], "big") for i in range(0, len(payload), 2)
    ]


def int32(high, low):
    value = (high << 16) | low
    return value - (1 << 32) if value & 0x80000000 else value


def set_bits(value, names):
    on = [n for i, n in enumerate(names) if value >> i & 1]
    return ", ".join(on) if on else "(none)"


def ascii_text(payload):
    return payload.decode("ascii", errors="replace").strip("\x00 ")


def probe(sock, node):
    results = {}

    def show(label, fc, addr, count, decode):
        payload, note = read(sock, node, fc, addr, count)
        print(f"\n[{label}] FC{fc:02d} 0x{addr:04X} x{count}")
        print(f"  {note}")
        if payload is not None:
            for line in decode(payload):
                print(f"  {line}")
        results[label] = payload
        return payload

    show("firmware version", 0x04, 0x0064, 4, lambda p: [f"text = {ascii_text(p)!r}"])
    show("model name", 0x04, 0x0068, 5, lambda p: [f"text = {ascii_text(p)!r}"])
    show(
        "area info",
        0x04,
        0x0075,
        8,
        lambda p: [f"words = {[f'0x{w:04X}' for w in words(p)]}"],
    )

    def decode_monitor(p):
        w = words(p)
        return [
            f"0x03E7 running mode     = {w[0]}",
            f"0x03E8 logical position = {int32(w[1], w[2])} pulse",
            f"0x03EA actual position  = {int32(w[3], w[4])} pulse",
            f"0x03EC logical speed    = {int32(w[5], w[6])} pps",
            f"0x03EE actual speed     = {int32(w[7], w[8])} pps",
            f"0x03F0 motor speed      = {w[9]} rpm",
            f"0x03F1 program step     = {w[10]}",
            f"0x03F2 alarms/state     = 0x{w[11]:04X}: " + set_bits(w[11], BITS_03F2),
            f"0x03F3 limits/home      = 0x{w[12]:04X}: " + set_bits(w[12], BITS_03F3),
            f"0x03F4 inputs 1         = 0x{w[13]:04X}: " + set_bits(w[13], BITS_03F4),
            f"0x03F5 inputs 2         = 0x{w[14]:04X}: " + set_bits(w[14], BITS_03F5),
            f"0x03F6 outputs          = 0x{w[15]:04X}: " + set_bits(w[15], BITS_03F6),
            "servo is " + ("ON" if w[15] >> 4 & 1 else "OFF") + " (0x03F6 bit 4)",
        ]

    show("monitor block", 0x04, 0x03E7, 16, decode_monitor)

    def decode_settings(p):
        w = words(p)
        flat = [(w[i // 16] >> (i % 16)) & 1 for i in range(len(SETTING_BITS))]
        return [
            f"0x{0x1388 + i // 16:04X}.{i % 16:<2} {name:<24} = {bit}"
            for i, (name, bit) in enumerate(zip(SETTING_BITS, flat))
        ]

    settings = show("setting bits", 0x03, 0x1388, 3, decode_settings)

    def decode_coils(p):
        bits = [(p[i // 8] >> (i % 8)) & 1 for i in range(SETTING_COIL_COUNT)]
        return [f"coils 0x001E-0x0041 = {''.join(map(str, bits))}"]

    coils = show(
        "setting coils", 0x01, SETTING_COIL_START, SETTING_COIL_COUNT, decode_coils
    )
    if settings is not None and coils is not None:
        w = words(settings)
        reg = [(w[i // 16] >> (i % 16)) & 1 for i in range(SETTING_COIL_COUNT)]
        coil = [(coils[i // 8] >> (i % 8)) & 1 for i in range(SETTING_COIL_COUNT)]
        print(
            "\n[compare] coils 0x001E-0x0041 vs 0x1388-0x138A bits: "
            + ("SAME" if reg == coil else "DIFFERENT")
        )

    show("home search complete", 0x03, 0x13C7, 1, lambda p: [f"value = {words(p)[0]}"])
    show(
        "resolution",
        0x03,
        0x1427,
        1,
        lambda p: [f"index = {words(p)[0]} (0 = 500 PPR)"],
    )
    show(
        "comm settings",
        0x03,
        0x1450,
        4,
        lambda p: [f"baud, parity, stop, wait = {words(p)}"],
    )
    return results


def print_dry_run(node):
    print("Dry run: frames only, nothing sent.")
    for fc, addr, count in [
        (0x04, 0x0064, 4),
        (0x04, 0x0068, 5),
        (0x04, 0x0075, 8),
        (0x04, 0x03E7, 16),
        (0x03, 0x1388, 3),
        (0x01, SETTING_COIL_START, SETTING_COIL_COUNT),
        (0x03, 0x13C7, 1),
        (0x03, 0x1427, 1),
        (0x03, 0x1450, 4),
    ]:
        req = build_request(node, fc, addr, count)
        print(f"  FC{fc:02d} 0x{addr:04X} x{count:<2} -> {req.hex(' ')}")


def parse_args():
    p = argparse.ArgumentParser(
        description="Read-only first contact with an AiC-D driver."
    )
    p.add_argument("slan_ip", nargs="?", default=DEFAULT_SLAN_IP)
    p.add_argument("--port", type=int, default=DEFAULT_PORT)
    p.add_argument(
        "--node",
        type=int,
        default=DEFAULT_NODE,
        help="driver ID set on SW1/SW2-1 (1-31)",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="print the request frames without connecting",
    )
    return p.parse_args()


def main():
    args = parse_args()
    if not 1 <= args.node <= 31:
        print("node must be 1-31")
        return 1
    if args.dry_run:
        print_dry_run(args.node)
        return 0
    try:
        sock = socket.create_connection((args.slan_ip, args.port), timeout=3)
    except OSError as e:
        print(f"[FAIL] TCP connect {args.slan_ip}:{args.port} {e}")
        return 1
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    print(f"Connected to {args.slan_ip}:{args.port}, node {args.node}")
    results = probe(sock, args.node)
    sock.close()
    answered = sum(v is not None for v in results.values())
    print(f"\n{answered}/{len(results)} reads answered")
    return 0 if answered == len(results) else 2


if __name__ == "__main__":
    sys.exit(main())
