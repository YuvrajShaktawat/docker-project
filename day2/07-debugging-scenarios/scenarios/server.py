import signal
import sys
import time


def shutdown(signum, _frame):
    print(f"got signal {signum}, closing connections and exiting cleanly", flush=True)
    sys.exit(0)


signal.signal(signal.SIGTERM, shutdown)
print("server running; waiting for SIGTERM", flush=True)
while True:
    time.sleep(1)
