# launcher.py
# For demo: run server and spawn a bunch of normal clients and attacker processes.
# NOTE: This uses subprocesses; launch in separate terminal if you prefer.
import subprocess
import time
import sys
import os

PY = sys.executable

print("Start the server in a separate terminal:")
print(f"  {PY} server.py")
print("Then in separate terminals run normal clients and the attacker, or run the examples below.")

# Example commands (you can run these manually or uncomment to auto-run):
# Normal client (light traffic)
# subprocess.Popen([PY, "normal_client.py", "127.0.0.1", "50", "0.1"])
# Attack client (flood)
# subprocess.Popen([PY, "attacker_client.py", "127.0.0.1", "500", "15"])
