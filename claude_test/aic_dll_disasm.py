# Disassemble exported autaic_* functions of the vendor AiCLibrary.dll (x64)
# to recover the Modbus function code / address each one uses. Read only:
# never loads or calls the DLL, never opens a port. Scratch tool for issue #10.
# Needs pefile and capstone (installed outside the repo, pass via PYTHONPATH).
import argparse
import pathlib

import capstone
import pefile

default_dll = (
    pathlib.Path(__file__).resolve().parent.parent
    / "docs/aic_d/software/AiC_Library/x64/AiCLibrary.dll"
)


def load_exports(pe):
    """Map export name -> RVA."""
    return {
        s.name.decode(): s.address for s in pe.DIRECTORY_ENTRY_EXPORT.symbols if s.name
    }


def function_end(pe, rva):
    """Return the end RVA of the function at rva, from the .pdata table."""
    for entry in pe.DIRECTORY_ENTRY_EXCEPTION:
        if entry.struct.BeginAddress == rva:
            return entry.struct.EndAddress
    return rva + 512


def disassemble(pe, rva, max_insn):
    """Yield every instruction of the whole function at rva."""
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    base = pe.OPTIONAL_HEADER.ImageBase
    data = pe.get_memory_mapped_image()
    end = function_end(pe, rva)
    for count, insn in enumerate(md.disasm(data[rva:end], base + rva)):
        if count >= max_insn:
            break
        yield insn


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="+", help="export names, or 'ALL'")
    parser.add_argument("--dll", default=str(default_dll))
    parser.add_argument("-n", type=int, default=80, help="max instructions")
    args = parser.parse_args()
    pe = pefile.PE(args.dll)
    exports = load_exports(pe)
    names = sorted(exports) if args.names == ["ALL"] else args.names
    for name in names:
        print(f"===== {name} rva=0x{exports[name]:x}")
        for insn in disassemble(pe, exports[name], args.n):
            print(f"  {insn.address:x}: {insn.mnemonic} {insn.op_str}")


if __name__ == "__main__":
    main()
