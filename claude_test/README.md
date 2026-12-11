# claude_test

One-off diagnostic scripts and their logs (CommonClaude §3). Not part of CI.

| File | What it does | What was learned |
|---|---|---|
| `slan_rs485_link_test.py` | Connects to two sLAN/all units in TCP_Server mode (port 4001) and checks text and binary transfer both ways, echo (RS485NE), 8 KB bulk integrity, and Modbus RTU frame round-trip time (100 exchanges, gives up after 5 failures). Sends data only; does not change device settings. Usage: `python claude_test/slan_rs485_link_test.py [SLAN_1_IP] [SLAN_2_IP] [--port 4001]` (defaults 192.168.1.140, 192.168.1.123). | 2026-12-11 (issue #2): TCP and no-echo pass; every data byte arrives wrong in both directions. See the log. |
| `slan_rs485_link_test_20261211.log` | Output of the first run, before the 5-failure abort was added. | The run hit the 150 s time limit in the Modbus loop because every frame was corrupted. |
| `slan_rs485_link_test_20261211_run2.log` | Output of the current script on the same hardware, wiring still reversed. | The abort works: the run ends in 21 s with exit 2 (Modbus ok=0/100, err=5). Results otherwise match the first run. |
| `slan_rs485_link_test_20261211_run3.log` | Output of the current script after the user rewired DB9 pins 1-1 and 2-2. | ALL PASS, exit 0: text, 1 KB and 8 KB transfers match both ways with no echo; Modbus RTU frame round trip 100/100, avg 17.9 ms, p95 25.0 ms, max 49.1 ms. The earlier failures were reversed polarity: the user confirmed the first cable crossed pins 1 and 2 (RS-232 style). RS-485 two-wire is wired straight, + to + and − to −. |
| `slan_rs485_link_test_20261211_run4.log` | Rerun of the same script after the cause was confirmed, wiring straight (pins 1-1, 2-2, 5-5). | ALL PASS again, exit 0: Modbus RTU 100/100, avg 18.6 ms, p95 29.9 ms, max 41.7 ms. Reproducible pass with the known-correct wiring. |
| `slan_rs485_link_test_20261211_run5_args.log` | First run of the version that takes the adapter addresses as arguments (`192.168.1.140 192.168.1.123 --port 4001`), straight wiring. | ALL PASS, exit 0: Modbus RTU 100/100, avg 17.6 ms, p95 25.2 ms, max 31.3 ms. This is the output shown in the project README. |
| `slan_rs485_byte_dump.py` | Sends single known bytes from one unit and prints, in hex, what the other unit receives, both directions. | Bytes arrive bit-inverted (00→ff, ff→00, 01→7f): RS-485 + and − swapped in the wiring. |
| `slan_rs485_byte_dump_20261211.log` | Output of `slan_rs485_byte_dump.py` on 2026-12-11. | Same inversion in both directions, so the cause is wiring, not one unit. |
