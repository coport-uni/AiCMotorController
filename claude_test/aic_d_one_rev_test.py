"""First motion test: turn one AiC-D motor by a relative move and back.

Checks that the driver is idle with no alarm and the servo on, writes
the speed profile (holding 0x0002-0x0007) and the distance (0x0008),
sends the relative-move coil 0x0012, polls the monitor block until the
move ends, and compares the commanded position (0x03E8) with the encoder
position (0x03EA). Then moves back by the same distance.

Safety limits are enforced in code: writes go only to holding
0x0002-0x0009 and coils 0x0012 (relative move), 0x0016 (immediate stop)
and 0x0017 (decelerating stop); the distance is capped at
max_distance_pulses and the speed at max_speed_pps. Any alarm, missing
answer, timeout or Ctrl+C sends a decelerating stop. Without --execute
the script only prints the frames it would send.

Run only with the operator at the bench and the axis clear.

Usage:
    python claude_test/aic_d_one_rev_test.py 192.168.1.140            # dry
    python claude_test/aic_d_one_rev_test.py 192.168.1.140 --execute
"""

import argparse
import socket
import sys
import time

import aic_d_readonly_probe as probe

DEFAULT_PORT = 4001
DEFAULT_NODE = 1
pulses_per_rev = 500  # Factory resolution, read back as index 0.
max_distance_pulses = 2000
max_speed_pps = 500
poll_interval_s = 0.05
settle_extra_s = 3.0

coil_relative_move = 0x0012
coil_immediate_stop = 0x0016
coil_slow_stop = 0x0017
allowed_coils = {coil_relative_move, coil_immediate_stop, coil_slow_stop}
allowed_holding = range(0x0002, 0x000A)

# 0x03F2 bits that are faults: 0-10 alarms, 12 EEPROM, 13 emergency stop.
fault_mask_03f2 = 0x37FF
in_position_bit_03f6 = 1
servo_on_bit_03f6 = 4
alarm_bit_03f6 = 0


def build_write_coil(node, addr):
    if addr not in allowed_coils:
        raise ValueError(f"coil 0x{addr:04X} is not allowed")
    body = bytes([node, 0x05, addr >> 8, addr & 0xFF, 0xFF, 0x00])
    return body + probe.crc16(body)


def build_write_registers(node, addr, values):
    last = addr + len(values) - 1
    if addr not in allowed_holding or last not in allowed_holding:
        raise ValueError(f"holding 0x{addr:04X}-0x{last:04X} not allowed")
    data = b"".join(v.to_bytes(2, "big") for v in values)
    body = bytes([node, 0x10, addr >> 8, addr & 0xFF, 0, len(values), len(data)])
    body += data
    return body + probe.crc16(body)


def split32(value):
    value &= 0xFFFFFFFF
    return [value >> 16, value & 0xFFFF]


def send_write(sock, req, label):
    """Send one write; the answer echoes the first 6 bytes of the request."""
    sock.settimeout(0.05)
    try:
        while sock.recv(4096):
            pass
    except socket.timeout:
        pass
    sock.sendall(req)
    rsp = probe.recv_frame(sock, req[1], 0)
    want = 8
    end = time.perf_counter() + probe.RESPONSE_TIMEOUT_S
    while len(rsp) < want and time.perf_counter() < end:
        sock.settimeout(max(end - time.perf_counter(), 0.001))
        try:
            chunk = sock.recv(want - len(rsp))
        except socket.timeout:
            break
        if not chunk:
            break
        rsp += chunk
    ok = len(rsp) == want and probe.crc16(rsp[:-2]) == rsp[-2:] and rsp[:6] == req[:6]
    print(
        f"  write {label}: req={req.hex(' ')} rsp={rsp.hex(' ') or '-'}"
        f" {'ok' if ok else 'FAILED'}"
    )
    return ok


def read_monitor(sock, node):
    payload, note = probe.read(sock, node, 0x04, 0x03E7, 16)
    if payload is None:
        return None, note
    w = probe.words(payload)
    return {
        "mode": w[0],
        "cmd_pos": probe.int32(w[1], w[2]),
        "enc_pos": probe.int32(w[3], w[4]),
        "cmd_speed": probe.int32(w[5], w[6]),
        "enc_speed": probe.int32(w[7], w[8]),
        "rpm": w[9],
        "state": w[11],
        "limits": w[12],
        "outputs": w[15],
    }, note


def describe(m):
    return (
        f"cmd={m['cmd_pos']:>6} enc={m['enc_pos']:>6} "
        f"cmd_spd={m['cmd_speed']:>4} enc_spd={m['enc_speed']:>4} "
        f"rpm={m['rpm']:>3} state=0x{m['state']:04X} "
        f"limits=0x{m['limits']:04X} out=0x{m['outputs']:04X}"
    )


def fault_text(m):
    faults = m["state"] & fault_mask_03f2
    if faults or m["outputs"] >> alarm_bit_03f6 & 1:
        return probe.set_bits(faults, probe.BITS_03F2) + " / alarm output"
    if m["limits"]:
        return probe.set_bits(m["limits"], probe.BITS_03F3)
    return ""


def stop(sock, node):
    print("  sending decelerating stop")
    send_write(sock, build_write_coil(node, coil_slow_stop), "slow stop")


def move(sock, node, distance, profile, label):
    """Run one relative move. Returns (start, end) monitor dicts or None."""
    start, note = read_monitor(sock, node)
    if start is None:
        print(f"  cannot read monitor: {note}")
        return None
    print(f"  before: {describe(start)}")
    if fault_text(start):
        print(f"  refused: {fault_text(start)}")
        return None
    if not start["outputs"] >> servo_on_bit_03f6 & 1:
        print("  refused: servo is off")
        return None
    if start["cmd_speed"] or start["enc_speed"]:
        print("  refused: motor is moving")
        return None

    start_speed, max_speed, acc_ms, dec_ms = profile
    regs = split32(start_speed) + split32(max_speed) + [acc_ms, dec_ms]
    if not send_write(
        sock, build_write_registers(node, 0x0002, regs), "profile 0x0002-0x0007"
    ):
        return None
    if not send_write(
        sock,
        build_write_registers(node, 0x0008, split32(distance)),
        f"distance {distance}",
    ):
        return None
    if not send_write(
        sock, build_write_coil(node, coil_relative_move), f"relative move ({label})"
    ):
        stop(sock, node)
        return None

    expected_s = abs(distance) / max_speed + (acc_ms + dec_ms) / 1000
    deadline = time.perf_counter() + expected_s + settle_extra_s
    target = start["cmd_pos"] + distance
    t0 = time.perf_counter()
    last = start
    try:
        while True:
            time.sleep(poll_interval_s)
            m, note = read_monitor(sock, node)
            elapsed = time.perf_counter() - t0
            if m is None:
                print(f"  {elapsed:5.2f}s no answer: {note}")
                stop(sock, node)
                return None
            print(f"  {elapsed:5.2f}s {describe(m)}")
            last = m
            if fault_text(m):
                print(f"  fault: {fault_text(m)}")
                stop(sock, node)
                return None
            done = (
                m["cmd_pos"] == target
                and m["cmd_speed"] == 0
                and m["outputs"] >> in_position_bit_03f6 & 1
            )
            if done:
                break
            if time.perf_counter() > deadline:
                print("  timeout")
                stop(sock, node)
                return None
    except KeyboardInterrupt:
        stop(sock, node)
        raise
    return start, last


def report(start, end, distance, label):
    cmd_delta = end["cmd_pos"] - start["cmd_pos"]
    enc_delta = end["enc_pos"] - start["enc_pos"]
    error = enc_delta - cmd_delta
    turns = enc_delta / pulses_per_rev
    ok = cmd_delta == distance and abs(error) <= 1
    print(
        f"[{'PASS' if ok else 'FAIL'}] {label}: commanded {cmd_delta:+d}, "
        f"encoder {enc_delta:+d} ({turns:+.3f} turn), error {error:+d}"
    )
    return ok


def parse_args():
    p = argparse.ArgumentParser(description="One-revolution move test.")
    p.add_argument("slan_ip")
    p.add_argument("--port", type=int, default=DEFAULT_PORT)
    p.add_argument("--node", type=int, default=DEFAULT_NODE)
    p.add_argument("--pulses", type=int, default=pulses_per_rev)
    p.add_argument("--start-speed", type=int, default=100)
    p.add_argument("--speed", type=int, default=250)
    p.add_argument("--acc-ms", type=int, default=200)
    p.add_argument("--dec-ms", type=int, default=200)
    p.add_argument("--no-return", action="store_true")
    p.add_argument(
        "--execute",
        action="store_true",
        help="really move; without it only print the frames",
    )
    return p.parse_args()


def main():
    args = parse_args()
    if not 0 < abs(args.pulses) <= max_distance_pulses:
        print(f"pulses must be 1..{max_distance_pulses} in size")
        return 1
    if not 0 < args.start_speed <= args.speed <= max_speed_pps:
        print(f"need 0 < start-speed <= speed <= {max_speed_pps}")
        return 1
    profile = (args.start_speed, args.speed, args.acc_ms, args.dec_ms)
    moves = [(args.pulses, "forward")]
    if not args.no_return:
        moves.append((-args.pulses, "back"))

    print(
        f"Target {args.slan_ip}:{args.port} node {args.node}, "
        f"profile start={args.start_speed} max={args.speed} pps "
        f"acc={args.acc_ms} dec={args.dec_ms} ms, moves={moves}"
    )
    if not args.execute:
        regs = (
            split32(args.start_speed) + split32(args.speed) + [args.acc_ms, args.dec_ms]
        )
        print("Dry run, nothing sent. Frames per move:")
        print("  ", build_write_registers(args.node, 0x0002, regs).hex(" "))
        for distance, label in moves:
            print(
                "  ",
                build_write_registers(args.node, 0x0008, split32(distance)).hex(" "),
                label,
            )
            print("  ", build_write_coil(args.node, coil_relative_move).hex(" "))
        print("  stop:", build_write_coil(args.node, coil_slow_stop).hex(" "))
        return 0

    try:
        sock = socket.create_connection((args.slan_ip, args.port), timeout=3)
    except OSError as e:
        print(f"[FAIL] TCP connect {args.slan_ip}:{args.port} {e}")
        return 1
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    results = []
    try:
        for distance, label in moves:
            print(f"\n== move {label} {distance:+d} pulses ==")
            pair = move(sock, args.node, distance, profile, label)
            if pair is None:
                results.append(False)
                break
            results.append(report(*pair, distance, label))
            time.sleep(0.5)
    finally:
        sock.close()
    ok = len(results) == len(moves) and all(results)
    print("ALL PASS" if ok else "SOME FAILED")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
