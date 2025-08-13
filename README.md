# Network Mapper (Scanner + Topology Visualizer)

**What it is**
A lightweight, local tool to scan a network, identify devices, infer topology, and provide an interactive live visualization in your browser.

**Features**
- ARP / ping sweep device discovery (or simulated mode for demos)
- Optional Nmap port/service scans (if `nmap` and `python-nmap` are installed)
- Topology inference based on MAC / IP / ping / common ports
- FastAPI backend with WebSocket for live updates
- Simple browser UI using vis-network for dynamic graph visualization
- Simulation mode so you can run without root privileges or actual scanning

**Warning & Requirements**
- Active network scanning may require administrative/root privileges.
- Use responsibly and only on networks you own or have permission to scan.
- Tested on Linux/macOS. Windows support may vary (use simulation if permissions or raw sockets are unavailable).

**Dependencies**
- Python 3.9+
- FastAPI, uvicorn, websockets, aiohttp
- Optional: scapy (for ARP/ping), python-nmap + nmap binary (for service detection)

**Quick start (simulation mode, no root)**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd backend
python app.py --simulate
```
Open http://localhost:8000 in your browser.

**Quick start (real scan)**
- Install dependencies, ensure scapy is available and you run with appropriate privileges:
```bash
pip install -r requirements.txt
cd backend
sudo python app.py --network 192.168.1.0/24
```

**Structure**
- backend/: FastAPI server, scanner modules, topology inference
- frontend/: single-page app (HTML/JS) for live visualization

**License**
MIT
