# aic_driver

Python driver for Autonics AiC-D closed-loop stepper drivers reached
over Ethernet through SystemBase sLAN_all boxes (Modbus RTU over TCP,
port 4001). No dependencies beyond the standard library; Python 3.10+.

```python
from aic_driver import TwoAxis

with TwoAxis("192.168.1.140", "192.168.1.141") as oht:
    oht.move_to(500, 500)              # absolute targets, pulses
    oht.wait_settled(500, 500, timeout_s=10)
    oht.move_to(0, 0)
    oht.wait_settled(0, 0, timeout_s=10)
    print(oht.status())
```

500 pulses are one motor turn. Targets outside the soft limit
(default ±2000 pulses) are refused before anything is sent.

## Both axes together, and the watchdog

`TwoAxis.move_to` loads both axes first and then sends the two start
commands at the same moment, one thread per box. On the bench the two
axes started a median 0.2 ms apart (max 8.3 ms over 40 moves).

A watchdog stops both axes with an immediate stop if the caller has
been quiet for 0.25 s while a move is running. "Quiet" means no
`move_to`, `keep_moving()` or `wait_settled()`. A program that hangs,
or loses its SSH session, therefore cannot leave the OHT running. On
the bench both axes had ended their motion and were within 2 pulses
of rest 0.20-0.23 s after the watchdog fired (a
decelerating stop took 0.52-0.60 s, too slow). Pass
`watchdog_s=0` to turn it off.

If another program already holds a box, opening it raises `BoxBusy`:
each box accepts one connection at a time.

A move can end between reading the axis and sending its start command.
The AiC-D then refuses the start (Modbus exception 4) without doing
anything, so the driver sends the absolute-move start again for up to
1 s. A new target that lies behind a running move is fine: the motor
slows down, reverses and stops at the new target.

## Drop-outs

One box (SLAN_2) refuses new connections for about 8 s after it has
been idle (issue #18). The `Connection` class handles this:

| Situation | What the driver does |
|---|---|
| Opening, or reopening after a drop | Retries for up to 20 s; open only once a read is answered |
| A read gets no answer | Reconnects and sends the read once more |
| A write gets no answer | Closes, raises `ConnectionLost`, never sends it again: a repeated motion command could move the motor twice |
| A stop gets no answer | Reconnects and sends the stop again (safe to repeat) |
| Nothing sent for 30 s | Reads once (keep-alive) so the box does not go idle |

If a motion command is lost, the motor finishes the last target it
accepted and stops there. The same happens when the link is cut during
a move: a stop cannot reach the motor until the link is back, so keep
every move short.

## Tests

```sh
cd packages/aic_driver
python -m pytest
```

The tests use a fake box (`tests/fake_aic.py`) that can stay silent on
the first connections or hang up mid-session. The bench check on the
real motors is `claude_test/aic_driver_hw_check.py` (drop-outs) and
`claude_test/aic_driver_stage2b_check.py` (sync, watchdog, link cut,
second program, 30 min run).
