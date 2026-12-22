#!/usr/bin/env python3
"""Call SlipHaul with a prepaid API key.

    SLIPHAUL_EMAIL=you@example.com python3 prepaid_key.py --create-key
    SLIPHAUL_API_KEY=... python3 prepaid_key.py carrier-check '{"dot": "44110"}'
    SLIPHAUL_API_KEY=... python3 prepaid_key.py detention '{"arrived":"08:00","departed":"11:30","freeHours":"2","ratePerHour":"50"}'

POST /v1/keys with accept_terms true creates a free key when signup allows the
email. The key starts with $0. The $5 starter credit unlocks after email
verification, once per email. The key is shown once; store it safely.

Send the key as Authorization: Bearer <api key> on the /x402/<tool> routes or on
MCP tools/call. The price is taken from the key's prepaid balance.
Creating a key or calling the API means you accept https://sliphaul.com/terms.html.
"""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = "https://sliphaul.com"


def post(path, payload, api_key=None):
    headers = {"Content-Type": "application/json", "User-Agent": "sliphaul-examples/1.0"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def main():
    if "--create-key" in sys.argv:
        email = os.environ.get("SLIPHAUL_EMAIL")
        if not email:
            sys.exit("Set SLIPHAUL_EMAIL.")
        status, body = post("/v1/keys", {"email": email, "role": "broker", "accept_terms": True})
        print("HTTP", status)
        print(body)
        return
    key = os.environ.get("SLIPHAUL_API_KEY")
    if not key:
        sys.exit("Set SLIPHAUL_API_KEY (create one with --create-key).")
    route = sys.argv[1] if len(sys.argv) > 1 else "carrier-check"
    payload = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {"dot": "44110"}
    status, body = post("/x402/" + route, payload, api_key=key)
    print("HTTP", status)
    print(body[:4000])


if __name__ == "__main__":
    main()
