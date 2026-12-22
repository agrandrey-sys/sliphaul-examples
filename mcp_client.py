#!/usr/bin/env python3
"""Connect to the SlipHaul remote MCP server (Streamable HTTP).

    python3 mcp_client.py                 # initialize + tools/list (no key needed)
    SLIPHAUL_API_KEY=... python3 mcp_client.py --call carrier_check --args '{"dot": "44110"}'

initialize and tools/list are open. tools/call needs a prepaid API key sent as
Authorization: Bearer <api key>. Create one with POST https://sliphaul.com/v1/keys
(see prepaid_key.py). A tools/call is charged to the key's prepaid balance.
"""
import argparse
import re
import json
import os
import sys
import urllib.error
import urllib.request

MCP_URL = "https://sliphaul.com/mcp"


def rpc(method, params=None, api_key=None, req_id=1):
    body = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        body["params"] = params
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
               "User-Agent": "sliphaul-examples/1.0"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    req = urllib.request.Request(MCP_URL, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read().decode()
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        print(f"HTTP {e.code}", file=sys.stderr)
    # Streamable HTTP may answer with JSON or with server-sent events.
    if raw.startswith("event:") or "\ndata:" in raw or raw.startswith("data:"):
        raw = "".join(line[5:].strip() for line in raw.splitlines() if line.startswith("data:"))
    return json.loads(raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--call", help="tool name to call, e.g. carrier_check")
    ap.add_argument("--args", default="{}", help="tool arguments as JSON")
    a = ap.parse_args()
    key = os.environ.get("SLIPHAUL_API_KEY")

    init = rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                              "clientInfo": {"name": "sliphaul-examples", "version": "1.0"}})
    print("server:", json.dumps(init["result"]["serverInfo"]))

    tools = rpc("tools/list", req_id=2)["result"]["tools"]
    print(f"{len(tools)} tools:")
    for t in tools:
        m = re.search(r"Price (\$[0-9]+(?:\.[0-9]+)?)", t["description"]); price = m.group(1) if m else ""
        print(f"  {t['name']:<18} {price}")

    if a.call:
        if not key:
            sys.exit("Set SLIPHAUL_API_KEY to call a tool. tools/call needs a prepaid key.")
        res = rpc("tools/call", {"name": a.call, "arguments": json.loads(a.args)}, api_key=key, req_id=3)
        print(json.dumps(res.get("result", res), indent=2))


if __name__ == "__main__":
    main()
