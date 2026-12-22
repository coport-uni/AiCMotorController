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

## Following a target 20 times a second

`TwoAxis.track(x, z)` is for a caller that sends a new target every
cycle, such as a LeRobot loop at 20 Hz. It returns at once. Each axis
runs one move at its top speed (500 pps, 20 mm/s), and only the move's
absolute target changes, with a position override, to the caller's
target. The driver's own ramps set the speed, and its ramp down ends
on the target it holds (issue #39). `track_lead_pulses` can put the
target a few pulses ahead while it moves; it is 0, since a lead of 10
pulses made the axes pass most stops by 0.24-0.32 mm. The speed is never
changed during a move: rewriting it made the driver run past its target
(2026-12-16, and 129 pulses on 2026-12-22). If calls stop, each axis
stops at its last target. `settle_at(x, z, timeout_s)` keeps
tracking until both axes rest exactly on fixed targets. On the bench
(2026-12-22, 20 two-axis replays with five moves per axis, X 4.5 and
9 mm/s, Z 10 and 20 mm/s) every one of the 200 moves ended exactly on
its target without passing it, after 0.17 s (X) and 0.33 s (Z) at the
median; Z followed about 2 mm behind at 10 mm/s and about 7 mm at
20 mm/s, its top speed.

The ramp down is 1000 pps^2, like the ramp up. A tracking axis rides
its ramp down behind a target that moves each cycle, so the ramp sets
how late a cycle may be before the move ends: about 0.25 s at 10 mm/s.
A move that ends makes the AiC-D settle for about 0.45 s and refuse new
commands meanwhile. With a 4000 pps^2 ramp down (issue #38) that margin
was 62 ms, and late cycles stopped Z in the middle of a ramp (issue
#39). How far a stopping target is passed depends on the lead, not on
this ramp.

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
| A read gets no answer | Sends it once more on the same connection, then reconnects and sends it again |
| A write gets no answer | Closes, raises `ConnectionLost`, never sends it again: a repeated motion command could move the motor twice |
| A stop gets no answer | Reconnects and sends the stop again (safe to repeat) |
| A stop after a failure, or the watchdog | Never reconnects, waits at most 0.5 s: after a real cable pull the box refused new connections for over 20 s |
| Nothing sent for 30 s | Reads once (keep-alive) so the box does not go idle |

If a motion command is lost, the motor finishes the last target it
accepted and stops there. The same happens when the link is cut during
a move: a stop cannot reach the motor until the link is back, so keep
every move short. With `track` the last target is at most 0.8 mm
ahead; a real cable pull on 2026-12-16 (with the earlier, 0.3 s lead)
stopped the unplugged axis there, and the watchdog stopped the other
one.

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
