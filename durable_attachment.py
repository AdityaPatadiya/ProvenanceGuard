"""Optional producer-side attachment to the independent Durable Engine.

Disabled unless DURABLE_ENGINE_URL is set. Existing Redis consumers stay in
place. Disk persistence happens before forwarding and before Redis publication.
"""

from __future__ import annotations

import atexit
import hashlib
import json
import os
import threading
from pathlib import Path

_client = None
_lock = threading.Lock()


def _close():
    global _client
    if _client is not None:
        _client.close()
        _client = None


def publish(data: dict, event_type: str) -> str | None:
    """Return after local outbox commit, not after a remote business action."""
    global _client
    url = os.environ.get("DURABLE_ENGINE_URL")
    if not url:
        return None
    with _lock:
        if _client is None:
            try:
                from durable_engine_client import Client, SpoolingClient
            except ImportError as exc:
                raise RuntimeError("Install the local Durable-Engine/clients/python package to enable this attachment") from exc
            path = os.environ.get("DURABLE_ENGINE_OUTBOX", str(Path(__file__).parent / ".durable-engine" / "outbox.sqlite3"))
            _client = SpoolingClient(path, Client(
                url, pipeline=os.environ.get("DURABLE_ENGINE_PIPELINE", "provenanceguard"),
                token=os.environ.get("DURABLE_ENGINE_TOKEN", ""),
                signing_secret=os.environ.get("DURABLE_ENGINE_INGRESS_SECRET", ""), timeout=2,
            ))
            atexit.register(_close)
        # Retried publication of the exact same sensor packet gets the same identity.
        event_id = hashlib.sha256(json.dumps([event_type, data], sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
        return _client.publish(data, event_id=event_id, source="urn:provenanceguard",
                               event_type="provenanceguard." + event_type, subject=str(data.get("pallet_id", "")))


def status() -> dict:
    return _client.status() if _client is not None else {"enabled": bool(os.environ.get("DURABLE_ENGINE_URL")), "initialized": False}
