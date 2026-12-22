#!/usr/bin/env python3
"""Pay-per-call with x402 (USDC on Base), no account or API key.

    python3 x402_call.py                       # show the 402 challenge for /x402/detention
    python3 x402_call.py carrier-check '{"dot": "44110"}'

Step 1 sends the request without payment. The route answers HTTP 402 with the
payment requirements (x402 version 2) in the PAYMENT-REQUIRED header.
Step 2 is optional: if the x402 client library and a funded wallet key are
available, it signs the payment and retries. Keep wallet keys in environment
variables only; never commit them.

    pip install "x402[requests,evm]" eth-account
    export X402_PRIVATE_KEY=0xYOUR_BASE_WALLET_PRIVATE_KEY   # placeholder, your own wallet
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

BASE = "https://sliphaul.com"


def unpaid_call(route, payload):
    url = f"{BASE}/x402/{route}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "sliphaul-examples/1.0"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, dict(r.headers), r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode()


def decode_challenge(headers, body):
    hdr = {k.lower(): v for k, v in headers.items()}.get("payment-required")
    if hdr:
        return json.loads(base64.b64decode(hdr))
    return json.loads(body)


def pay_and_retry(route, payload):
    key = os.environ.get("X402_PRIVATE_KEY")
    if not key:
        print("\nSet X402_PRIVATE_KEY to pay and retry (optional).")
        return
    try:
        import requests
        from eth_account import Account
        from x402 import x402ClientSync
        from x402.http.clients import wrapRequestsWithPayment
        from x402.mechanisms.evm import EthAccountSigner
        from x402.mechanisms.evm.exact.register import register_exact_evm_client
    except ImportError:
        print('\nInstall the client first: pip install "x402[requests,evm]" eth-account')
        return

    client = x402ClientSync()
    register_exact_evm_client(client, EthAccountSigner(Account.from_key(key)))
    session = wrapRequestsWithPayment(requests.Session(), client)
    session.headers["User-Agent"] = "sliphaul-examples/1.0"
    r = session.post(f"{BASE}/x402/{route}", json=payload, timeout=120)
    print("paid call -> HTTP", r.status_code)
    print(r.text[:2000])


def main():
    route = sys.argv[1] if len(sys.argv) > 1 else "detention"
    payload = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {
        "arrived": "08:00", "departed": "11:30", "freeHours": "2", "ratePerHour": "50"}
    status, headers, body = unpaid_call(route, payload)
    print(f"POST /x402/{route} without payment -> HTTP {status}")
    if status == 402:
        ch = decode_challenge(headers, body)
        for a in ch.get("accepts", []):
            amount = int(a["amount"]) / 10**6  # USDC has 6 decimals
            print(f"  pay {amount:.2f} USDC on {a['network']} to {a['payTo']} (scheme {a['scheme']})")
        pay_and_retry(route, payload)
    else:
        print(body[:2000])


if __name__ == "__main__":
    main()
