# server.py
# Simple TCP echo-like server with rate-based DDoS detection & mitigation
# Usage: python server.py
import asyncio
from collections import deque, defaultdict
import time

WINDOW_SECONDS = 1.0        # sliding window for rate calculation
THRESHOLD_PPS = 50         # packets (connections/messages) per second threshold per IP -> mark as attacker
GLOBAL_THRESHOLD_PPS = 400  # global messages/sec threshold -> possible volumetric DDoS
BLOCK_SECONDS = 10         # how long to block a malicious IP
THROTTLE_RATIO = 0.2       # fraction of normal bandwidth allowed when throttling

class DetectorMitigator:
    def __init__(self):
        # per-ip deque of timestamps of recent messages
        self.ip_ts = defaultdict(lambda: deque())
        self.blocked_ips = {}  # ip -> unblock_time
        self.throttled_ips = {}  # ip -> (throttle_until, allowed_ratio)
        self.global_ts = deque()
        self.lock = asyncio.Lock()

    def _cleanup_deque(self, dq, now):
        while dq and dq[0] < now - WINDOW_SECONDS:
            dq.popleft()

    async def record_and_check(self, ip):
        now = time.time()
        async with self.lock:
            # cleanup global
            self._cleanup_deque(self.global_ts, now)
            self.global_ts.append(now)
            # per IP
            dq = self.ip_ts[ip]
            self._cleanup_deque(dq, now)
            dq.append(now)

            ip_rate = len(dq) / WINDOW_SECONDS
            global_rate = len(self.global_ts) / WINDOW_SECONDS

            # check block status
            if ip in self.blocked_ips:
                if now >= self.blocked_ips[ip]:
                    del self.blocked_ips[ip]
                else:
                    return "BLOCKED", ip_rate, global_rate

            # detection rules
            if ip_rate > THRESHOLD_PPS:
                # block
                self.blocked_ips[ip] = now + BLOCK_SECONDS
                print(f"[MITIGATE] Blocking IP {ip} for {BLOCK_SECONDS}s (ip_rate={ip_rate:.1f}pps)")
                return "BLOCKED", ip_rate, global_rate

            # global volumetric detection -> temporary throttling for all high-volume IPs
            if global_rate > GLOBAL_THRESHOLD_PPS:
                # throttle aggressive sources (e.g., any ip with above THRESHOLD_PPS/2)
                if ip_rate > (THRESHOLD_PPS/2):
                    self.throttled_ips[ip] = (now + BLOCK_SECONDS, THROTTLE_RATIO)
                    print(f"[MITIGATE] Throttling IP {ip} for {BLOCK_SECONDS}s (ip_rate={ip_rate:.1f}pps)")
                    return "THROTTLED", ip_rate, global_rate

            # check existing throttle expiry
            if ip in self.throttled_ips:
                until, ratio = self.throttled_ips[ip]
                if now >= until:
                    del self.throttled_ips[ip]
                    return "OK", ip_rate, global_rate
                else:
                    return "THROTTLED", ip_rate, global_rate

            return "OK", ip_rate, global_rate

detector = DetectorMitigator()

async def handle_client(reader, writer):
    addr = writer.get_extra_info('peername')
    ip = addr[0] if addr else 'unknown'
    while True:
        try:
            data = await asyncio.wait_for(reader.readline(), timeout=10.0)
        except asyncio.TimeoutError:
            break
        if not data:
            break
        msg = data.decode().strip()
        status, ip_rate, global_rate = await detector.record_and_check(ip)

        # Logging for demo
        print(f"[RECV] from {ip} msg='{msg[:40]}' status={status} ip_rate={ip_rate:.1f} g_rate={global_rate:.1f}")

        if status == "BLOCKED":
            writer.write(b"HTTP/1.1 429 Too Many Requests\r\n\r\nBlocked\n")
            await writer.drain()
            break
        elif status == "THROTTLED":
            # impose delay proportional to throttle ratio
            await asyncio.sleep( (1.0/THROTTLE_RATIO) * 0.01 )
            writer.write(b"HTTP/1.1 200 OK\r\n\r\nThrottled response\n")
            await writer.drain()
            continue
        else:
            # Normal echo response
            writer.write(b"HTTP/1.1 200 OK\r\n\r\nHello, your message was received\n")
            await writer.drain()

    try:
        writer.close()
        await writer.wait_closed()
    except Exception:
        pass

async def main():
    server = await asyncio.start_server(handle_client, '0.0.0.0', 9000)
    addrs = ', '.join(str(sock.getsockname()) for sock in server.sockets)
    print(f"Serving on {addrs}")
    async with server:
        await server.serve_forever()

if __name__ == '__main__':
    asyncio.run(main())
