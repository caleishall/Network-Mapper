#!/usr/bin/env python3
"""FastAPI backend serving a live topology via WebSocket."""
import argparse, asyncio, json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from scanner import NetworkScanner
from topology import TopologyBuilder

app = FastAPI()
app.mount('/', StaticFiles(directory='../frontend', html=True), name='frontend')

manager = set()

@app.websocket('/ws')
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    manager.add(ws)
    try:
        while True:
            data = await ws.receive_text()  # clients can send commands like {"cmd":"start"}
            # echo back for now
            # we keep websocket open; scanner pushes updates via broadcast()
    except WebSocketDisconnect:
        manager.discard(ws)

async def broadcast(payload):
    dead = []
    for ws in list(manager):
        try:
            await ws.send_text(json.dumps(payload))
        except Exception:
            dead.append(ws)
    for d in dead:
        manager.discard(d)

async def scanner_loop(scanner, topology):
    while True:
        results = await scanner.scan_once()
        nodes, edges = topology.build(results)
        payload = {'nodes': nodes, 'edges': edges}
        await broadcast(payload)
        await asyncio.sleep(scanner.interval)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--network', help='Network CIDR to scan (e.g. 192.168.1.0/24)')
    parser.add_argument('--simulate', action='store_true', help='Run in simulation/demo mode')
    parser.add_argument('--interval', type=int, default=10, help='Seconds between scans')
    args = parser.parse_args()

    scanner = NetworkScanner(network=args.network, simulate=args.simulate, interval=args.interval)
    topology = TopologyBuilder()

    loop = asyncio.get_event_loop()
    loop.create_task(scanner_loop(scanner, topology))
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000, log_level='info')
