# normal_client.py
# Simulates a legitimate client that sends small numbers of requests at low rate
# Usage: python normal_client.py [server_ip] [num_messages] [sleep_between_messages]
import asyncio
import sys
import random
import time

SERVER = sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1'
NUM = int(sys.argv[2]) if len(sys.argv) > 2 else 30
DELAY = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2

async def run_client():
    reader, writer = await asyncio.open_connection(SERVER, 9000)
    for i in range(NUM):
        msg = f"normal-{time.time()}-{random.randint(0,1000)}\n"
        writer.write(msg.encode())
        await writer.drain()
        try:
            data = await asyncio.wait_for(reader.readuntil(b'\n\n'), timeout=2.0)
            print("[NORMAL] got response")
        except Exception:
            pass
        await asyncio.sleep(DELAY)
    writer.close()
    await writer.wait_closed()

if __name__ == '__main__':
    asyncio.run(run_client())
