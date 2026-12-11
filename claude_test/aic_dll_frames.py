# Recover the Modbus RTU request every autaic_* export of AiCLibrary.dll
# builds, by emulating the byte stores into the 8-byte frame buffer at
# [rsp+0x20] before each call to the send routine. Read only: never loads
# or calls the DLL, never opens a port. Scratch tool for issue #10.
# Frame layout found by hand: node, fc, addr_hi, addr_lo, val_hi, val_lo.
import argparse
import csv
import re
import sys

import pefile
from aic_dll_disasm import default_dll, disassemble, load_exports

frame_base = 0x20
frame_size = 8
store_pattern = re.compile(r"^(byte|word|dword) ptr \[rsp \+ (0x[0-9a-f]+)\], (.+)$")
width_of = {"byte": 1, "word": 2, "dword": 4}
zero_regs_after_xor = {"eax": ("al", "ax", "eax", "rax")}


def find_send_routine(pe, exports):
    """Return the first call target after the frame is built in ABSMove.

    The most common call target is the compiler's stack cookie check, so
    the send routine is taken as the first call that follows a store into
    the frame buffer.
    """
    frame_written = False
    for insn in disassemble(pe, exports["autaic_ABSMove"], 400):
        if insn.mnemonic == "mov" and store_pattern.match(insn.op_str):
            frame_written = True
        if insn.mnemonic == "call" and frame_written:
            return insn.op_str
    raise RuntimeError("send routine not found in autaic_ABSMove")


def describe(frame):
    """Turn the 8 emulated bytes into a readable request."""
    fc = frame[1]
    fields = ["?" if b is None else f"{b:02X}" for b in frame[:6]]
    if None in frame[1:4]:
        return fc, None, None, " ".join(fields)
    address = (frame[2] << 8) | frame[3]
    if None in frame[4:6]:
        value = "arg"
    else:
        value = (frame[4] << 8) | frame[5]
    return fc, address, value, " ".join(fields)


def extract(pe, exports, send_target):
    """Yield (export, path, fc, address, value, raw) per send call."""
    for name in sorted(exports):
        if not name.startswith("autaic_"):
            continue
        frame = [None] * frame_size
        zero_regs = set()
        for insn in disassemble(pe, exports[name], 4000):
            ops = insn.op_str
            if insn.mnemonic == "xor":
                reg = ops.split(",")[0]
                if ops == f"{reg}, {reg}" and reg in zero_regs_after_xor:
                    zero_regs.update(zero_regs_after_xor[reg])
            match = store_pattern.match(ops) if insn.mnemonic == "mov" else None
            if match:
                width = width_of[match.group(1)]
                offset = int(match.group(2), 16) - frame_base
                source = match.group(3)
                if source.startswith("0x") or source.isdigit():
                    value = int(source, 0)
                    data = value.to_bytes(8, "little")[:width]
                elif source in zero_regs:
                    data = bytes(width)
                else:
                    data = [None] * width
                for k in range(width):
                    if 0 <= offset + k < frame_size:
                        frame[offset + k] = data[k]
            if insn.mnemonic == "call" and ops == send_target:
                path = "broadcast" if frame[0] == 0x81 else "node"
                fc, address, value, raw = describe(frame)
                yield name, path, fc, address, value, raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dll", default=str(default_dll))
    parser.add_argument("--csv", help="write the table to this CSV file")
    args = parser.parse_args()
    pe = pefile.PE(args.dll)
    exports = load_exports(pe)
    send_target = find_send_routine(pe, exports)
    print(f"send routine: {send_target}", file=sys.stderr)
    rows = list(extract(pe, exports, send_target))
    out = open(args.csv, "w", newline="") if args.csv else sys.stdout
    writer = csv.writer(out)
    writer.writerow(["export", "path", "fc", "address", "value", "raw"])
    for name, path, fc, address, value, raw in rows:
        writer.writerow(
            [
                name,
                path,
                "" if fc is None else fc,
                "" if address is None else f"0x{address:04X}",
                value if isinstance(value, str) or value is None else f"0x{value:04X}",
                raw,
            ]
        )
    print(f"{len(rows)} send calls in {len(exports)} exports", file=sys.stderr)


if __name__ == "__main__":
    main()
