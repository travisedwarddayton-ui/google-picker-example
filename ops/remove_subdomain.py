#!/usr/bin/env python3
"""Unpublish picker.realtimedata.ai: the exact inverse of add_subdomain.py.

Removes ONLY this hostname's ingress rule from the shared `apostles` tunnel (every other
hostname is left byte-for-byte as found) and deletes ONLY the DNS record(s) named
picker.realtimedata.ai. Idempotent; re-running is a no-op. The local service on
127.0.0.1:8460 and the tailnet mapping are not touched.

Usage: /mnt/projects/dev/google-picker-example/ops/remove_subdomain.py [--dry-run]
"""
from __future__ import annotations

import json

from add_subdomain import ACCOUNT_ID, DRY, HOSTNAME, TUNNEL_ID, ZONE_ID, cf


def remove_ingress() -> bool:
    cfg = cf("GET", f"/accounts/{ACCOUNT_ID}/cfd_tunnel/{TUNNEL_ID}/configurations")
    config = cfg.get("config") or {}
    ingress = list(config.get("ingress") or [])
    keep = [r for r in ingress if r.get("hostname") != HOSTNAME]
    if len(keep) == len(ingress):
        print(f"ingress: {HOSTNAME} not present")
        return False
    print(f"ingress: removing {HOSTNAME} ({len(ingress)} -> {len(keep)} rules)")
    others = [r.get("hostname") for r in keep if r.get("hostname")]
    print("  remaining hostnames:", ", ".join(h.split(".")[0] for h in others))
    if DRY:
        print("  [dry-run] would PUT:", json.dumps(keep))
        return True
    config["ingress"] = keep
    cf("PUT", f"/accounts/{ACCOUNT_ID}/cfd_tunnel/{TUNNEL_ID}/configurations", {"config": config})
    print("  ingress updated")
    return True


def remove_dns() -> bool:
    found = cf("GET", f"/zones/{ZONE_ID}/dns_records?name={HOSTNAME}")
    if not found:
        print(f"dns: no record named {HOSTNAME}")
        return False
    for rec in found:
        assert rec["name"] == HOSTNAME, rec  # never touch anything else in this zone
        print(f"dns: deleting {rec['type']} {rec['name']} -> {rec['content']}")
        if not DRY:
            cf("DELETE", f"/zones/{ZONE_ID}/dns_records/{rec['id']}")
    if not DRY:
        print("  dns updated")
    return True


if __name__ == "__main__":
    print(f"Unpublishing https://{HOSTNAME} from tunnel {TUNNEL_ID}")
    changed = remove_ingress()
    changed |= remove_dns()
    print("DONE —", "changes applied" if changed else "already removed")
