# launcher_auto.py
import subprocess, sys, time, os

PY = sys.executable  # ensures same Python executable used by IDLE
cwd = os.path.dirname(__file__) or "."

# Start server
server_log = open("server_log.txt", "w")
server_proc = subprocess.Popen(
    [PY, "-u", "server.py"],  # <-- add "-u" (unbuffered mode)
    cwd=cwd,
    stdout=server_log,
    stderr=server_log
)


time.sleep(1)  # give server a second to boot

# Start a few normal clients
for i in range(3):
    open(f"normal{i+1}_log.txt","w").close()
    subprocess.Popen([PY, "normal_client.py"], cwd=cwd)

# Start attacker
subprocess.Popen([PY, "attacker_client.py"], cwd=cwd)

print("Launched server + clients. Check server_log.txt for server output.")
