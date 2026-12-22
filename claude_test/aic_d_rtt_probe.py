# Read-only probe (issue #39): time Modbus status reads to one AiC-D box at
# 20 Hz with perf_counter, to see whether 47-109 ms round trips come from
# the box/network when nothing else runs. No writes, no motion.
# Throwaway: keep until the loop-rate question of #39 is settled.
import argparse
import statistics
import time

from aic_driver import modbus
from aic_driver.connection import Connection

parser = argparse.ArgumentParser()
parser.add_argument("host")
parser.add_argument("--seconds", type=float, default=60.0)
parser.add_argument("--rate", type=float, default=20.0)
parser.add_argument("--slow-ms", type=float, default=40.0)
args = parser.parse_args()

period = 1.0 / args.rate
times_ms = []
slow = []
start = time.perf_counter()
with Connection(args.host) as connection:
    next_tick = time.perf_counter()
    while time.perf_counter() - start < args.seconds:
        t0 = time.perf_counter()
        connection.read(modbus.read_input, 999, 16)
        ms = (time.perf_counter() - t0) * 1000
        times_ms.append(ms)
        if ms >= args.slow_ms:
            slow.append((round(t0 - start, 2), round(ms, 1)))
        next_tick += period
        pause = next_tick - time.perf_counter()
        if pause > 0:
            time.sleep(pause)
    resends = connection.resend_count
    reconnects = connection.reconnect_count

times_ms.sort()
n = len(times_ms)
print(
    f"{args.host}: {n} reads in {args.seconds:.0f} s, "
    f"p50 {statistics.median(times_ms):.1f} ms, "
    f"p95 {times_ms[int(0.95 * n)]:.1f} ms, "
    f"p99 {times_ms[int(0.99 * n)]:.1f} ms, max {times_ms[-1]:.1f} ms, "
    f">= {args.slow_ms:.0f} ms: {len(slow)}, "
    f"resends {resends}, reconnects {reconnects}"
)
print("slow reads (s, ms):", slow[:40])
