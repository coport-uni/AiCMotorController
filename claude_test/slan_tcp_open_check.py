# From inside a Linux container: can it open TCP 4001 on both sLAN boxes? Sends no bytes.
import platform
import shutil
import socket
import sys
import time

print(platform.platform(), sys.version.split()[0])
print({t: shutil.which(t) for t in ("uv", "python3.12", "sshd", "tmux", "git")})
for ip in ("192.168.1.140", "192.168.1.141"):
    for attempt in range(5):
        t0 = time.perf_counter()
        try:
            socket.create_connection((ip, 4001), timeout=3).close()
            print(
                ip,
                "try",
                attempt + 1,
                "open %.1f ms" % ((time.perf_counter() - t0) * 1000),
            )
        except OSError as e:
            print(ip, "try", attempt + 1, "FAIL", e)
