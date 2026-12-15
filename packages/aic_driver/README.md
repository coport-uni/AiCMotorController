# aic_driver

Python driver for Autonics AiC-D closed-loop stepper drivers reached
over Ethernet through SystemBase sLAN_all boxes (Modbus RTU over TCP,
port 4001). No dependencies beyond the standard library; Python 3.10+.

```python
from aic_driver import TwoAxis

with TwoAxis("192.168.1.140", "192.168.1.141") as oht:
    oht.move_to(500, 500)              # absolute targets, pulses
    for axis in oht.axes:
        axis.wait_settled(500, timeout_s=10)
    oht.move_to(0, 0)
    print(oht.status())
```

500 pulses are one motor turn. Targets outside the soft limit
(default ±2000 pulses) are refused before anything is sent.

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
accepted and stops there.

## Tests

```sh
cd packages/aic_driver
python -m pytest
```

The tests use a fake box (`tests/fake_aic.py`) that can stay silent on
the first connections or hang up mid-session. The bench check on the
real motors is `claude_test/aic_driver_hw_check.py`.
