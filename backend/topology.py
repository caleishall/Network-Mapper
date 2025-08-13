"""Simple topology inference:
- Treat router/gateway as central node if found
- Create edges between devices and gateway or between devices sharing MAC OUI vendor hints
"""
from typing import List, Dict

class TopologyBuilder:
    def __init__(self):
        self.prev_nodes = {}

    def build(self, devices: List[Dict]):
        nodes = []
        edges = []
        gateway = None
        for d in devices:
            ip = d.get('ip')
            mac = d.get('mac') or ''
            label = f"{d.get('hostname') or ip}\n{mac or ''}"
            nodes.append({'id': ip, 'label': label, 'data': d})
            if d.get('hostname') and 'router' in d.get('hostname').lower():
                gateway = ip
        if not gateway and devices:
            # heuristics: lowest IP often router
            gateway = sorted([d['ip'] for d in devices])[0]
        for d in devices:
            if d['ip'] == gateway:
                continue
            edges.append({'from': gateway, 'to': d['ip']})
        return nodes, edges
