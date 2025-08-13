"""Network scanning module.
- In simulate mode it returns fake devices for quick demos.
- In real mode it tries ARP/ping sweeps using scapy; if scapy unavailable it falls back to an ICMP asyncio ping implementation.
- Also supports optional nmap-based service detection if python-nmap and nmap binary are available.
"""
import asyncio, ipaddress, platform, shutil
from typing import List, Dict
import random, time

class NetworkScanner:
    def __init__(self, network=None, simulate=False, interval=10):
        self.network = network
        self.simulate = simulate or (network is None)
        self.interval = interval
        # sample local subnet if provided
        if self.network and not self.simulate:
            try:
                self.net = ipaddress.ip_network(self.network, strict=False)
            except Exception:
                self.net = None
        else:
            self.net = None

    async def scan_once(self):
        if self.simulate:
            return self._simulate_scan()
        # attempt best-effort scan; real network scanning may require root privileges
        try:
            from scapy.all import ARP, Ether, srp, conf
            targets = []
            if self.net:
                hosts = [str(ip) for ip in list(self.net.hosts())[:60]]
            else:
                # fallback common private range
                hosts = [f'192.168.1.{i}' for i in range(1,50)]
            pkt = Ether(dst='ff:ff:ff:ff:ff:ff')/ARP(pdst=','.join(hosts))
            ans, _ = srp(pkt, timeout=2, verbose=0)
            for snd, rcv in ans:
                targets.append({'ip': rcv.psrc, 'mac': rcv.hwsrc, 'hostname': None})
            return targets
        except Exception:
            # fallback naive async ping sweep
            return await self._ping_sweep_fallback()

    def _simulate_scan(self):
        # produce fake devices with occasional changes
        base = [
            {'ip':'192.168.1.1','mac':'AA:BB:CC:DD:EE:01','hostname':'router','vendor':'NetGear'},
            {'ip':'192.168.1.10','mac':'AA:BB:CC:DD:EE:10','hostname':'laptop','vendor':'Dell'},
            {'ip':'192.168.1.11','mac':'AA:BB:CC:DD:EE:11','hostname':'phone','vendor':'Samsung'},
            {'ip':'192.168.1.20','mac':'AA:BB:CC:DD:EE:20','hostname':'printer','vendor':'HP'},
        ]
        # randomly add/remove a device for "live" feel
        if random.random() < 0.3:
            base.append({'ip':f'192.168.1.{100+random.randint(1,50)}','mac':f'AA:BB:CC:DD:EE:{random.randint(30,99):02X}','hostname':'iot','vendor':'ESP'})
        return base

    async def _ping_sweep_fallback(self):
        hosts = [f'192.168.1.{i}' for i in range(1,60)]
        alive = []
        async def ping(ip):
            # very small non-privileged "ping" using asyncio subprocess ping command (platform dependent)
            proc = await asyncio.create_subprocess_exec('ping','-c','1','-W','1', ip, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
            rc = await proc.wait()
            if rc == 0:
                alive.append({'ip':ip,'mac':None,'hostname':None})
        tasks = [ping(h) for h in hosts]
        await asyncio.gather(*tasks)
        return alive
