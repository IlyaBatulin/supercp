"""Конфигурация и проверка доступности реальных серверов узлов кластера."""
from __future__ import annotations

import os
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

import main as lab


@dataclass(frozen=True)
class NodeServer:
    node_id: str
    title: str
    host: str
    port: int
    protocol: str  # ssh | http | https
    health_path: str
    ssh_user: str
    description: str

    @property
    def endpoint_label(self) -> str:
        if self.protocol == "ssh":
            return f"{self.ssh_user}@{self.host}:{self.port}"
        base = f"https://{self.host}" if self.protocol == "https" else f"http://{self.host}"
        if self.port not in (80, 443):
            return f"{base}:{self.port}{self.health_path}"
        return f"{base}{self.health_path}"

    @property
    def configured(self) -> bool:
        return bool(self.host.strip())


def _env_node(node_id: str) -> NodeServer:
    prefix = f"NODE_{node_id.upper()}_"
    title = dict(lab.NODE_CATALOG).get(node_id, node_id)
    protocol = os.environ.get(f"{prefix}PROTOCOL", "ssh").strip().lower()
    default_port = "22" if protocol == "ssh" else ("443" if protocol == "https" else "80")
    return NodeServer(
        node_id=node_id,
        title=title,
        host=os.environ.get(f"{prefix}HOST", "").strip(),
        port=int(os.environ.get(f"{prefix}PORT", default_port) or default_port),
        protocol=protocol,
        health_path=os.environ.get(f"{prefix}HEALTH_PATH", "/"),
        ssh_user=os.environ.get(f"{prefix}SSH_USER", "root").strip(),
        description=os.environ.get(f"{prefix}DESCRIPTION", title),
    )


def node_servers() -> list[NodeServer]:
    return [_env_node(nid) for nid, _ in lab.NODE_CATALOG]


def probe_server(server: NodeServer, timeout: float = 3.0) -> dict[str, Any]:
    if not server.configured:
        return {
            "node_id": server.node_id,
            "configured": False,
            "reachable": None,
            "latency_ms": None,
            "detail": "Сервер не задан в .env (NODE_*_HOST). Используется локальная симуляция.",
            "endpoint": "—",
        }

    started = time.perf_counter()
    try:
        if server.protocol == "ssh":
            with socket.create_connection((server.host, server.port), timeout=timeout):
                latency = (time.perf_counter() - started) * 1000
            return {
                "node_id": server.node_id,
                "configured": True,
                "reachable": True,
                "latency_ms": round(latency, 1),
                "detail": f"TCP {server.host}:{server.port} — порт открыт",
                "endpoint": server.endpoint_label,
            }

        scheme = "https" if server.protocol == "https" else "http"
        port = server.port or (443 if scheme == "https" else 80)
        url = f"{scheme}://{server.host}:{port}{server.health_path}"
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            latency = (time.perf_counter() - started) * 1000
            return {
                "node_id": server.node_id,
                "configured": True,
                "reachable": 200 <= resp.status < 500,
                "latency_ms": round(latency, 1),
                "detail": f"HTTP {resp.status} — {url}",
                "endpoint": url,
            }
    except (OSError, urllib.error.URLError, TimeoutError) as exc:
        latency = (time.perf_counter() - started) * 1000
        return {
            "node_id": server.node_id,
            "configured": True,
            "reachable": False,
            "latency_ms": round(latency, 1),
            "detail": str(exc),
            "endpoint": server.endpoint_label,
        }


def probe_all_nodes() -> list[dict[str, Any]]:
    return [probe_server(s) for s in node_servers()]
