# SlipHaul examples

Small examples that show how an AI agent calls [SlipHaul](https://sliphaul.com), pay-per-use freight paperwork from Northwest Enterprises Inc.

SlipHaul turns trucking paperwork into finished documents: invoice packets from rate confirmations, detention claims, carrier checks, IFTA quarterly prep, driver pay sheets, Load Link, cargo damage claim drafts, broker demand letter drafts and toll matching. Each call is priced on its own, from $0.25 to $7.95. Failed calls are free.

There are two ways for an agent to pay:

- **x402**: pay per call in USDC on Base (network `eip155:8453`). No account or key is needed.
- **Prepaid API key**: create a key, top up a balance, and send the key as `Authorization: Bearer <api key>`.

| Example | What it shows |
| --- | --- |
| [`mcp_client.py`](mcp_client.py) | Connect to the remote MCP server at `https://sliphaul.com/mcp`: `initialize`, `tools/list`, and `tools/call` with a prepaid key |
| [`x402_call.py`](x402_call.py) | Read the HTTP 402 payment challenge from an `/x402/...` route, then pay and retry with an x402 client |
| [`prepaid_key.py`](prepaid_key.py) | Create a prepaid API key with `POST /v1/keys` and call a paid route with it |

The examples use only the Python standard library, except the optional paying step in `x402_call.py`. None of them needs a real key or wallet to show the unpaid flow.

## Endpoints

- MCP (Streamable HTTP): `POST https://sliphaul.com/mcp`
- Paid x402 routes: `POST https://sliphaul.com/x402/<tool>`
- Create a key: `POST https://sliphaul.com/v1/keys`
- Discovery: [llms.txt](https://sliphaul.com/llms.txt), [OpenAPI](https://sliphaul.com/openapi.json), [x402 manifest](https://sliphaul.com/.well-known/x402), [developers](https://sliphaul.com/developers)
- Official MCP Registry: [`com.sliphaul/mcp`](https://registry.modelcontextprotocol.io/v0/servers?search=com.sliphaul)

## Tools and prices

Prices as listed on the live site on December 22, 2026. See [pricing](https://sliphaul.com/pricing) for the current list.

| MCP tool | x402 route | Price | Input |
| --- | --- | --- | --- |
| `invoice_packet` | `/x402/invoice-packet` | $0.50 | rate confirmation |
| `doc_check` | `/x402/doc-check` | $0.25 | BOL, POD or invoice |
| `carrier_check` | `/x402/carrier-check` | $0.25 | `dot`, `mc` |
| `detention` | `/x402/detention` | $0.50 | `arrived`, `departed`, `freeHours`, `ratePerHour` |
| `damage_photo` | `/x402/damage-photo` | $0.25 | damage photos |
| `compliance_packet` | `/x402/compliance-packet` | $0.50 | rate con, BOL, POD |
| `ifta_quarter` | `/x402/ifta-quarter` | $7.95 | `year`, `quarter`, fuel receipts |
| `broker_credit` | `/x402/broker-credit` | $0.25 | `mc`, `dot` |
| `driver_pay` | `/x402/driver-pay` | $0.50 | `method`, `loads` |
| `load_link` | `/x402/load-link` | $1.00 | `load_number`, `dot`, `pickup` |
| `claim_packet` | `/x402/claim-packet` | $1.50 | `load_number`, `notes` |
| `cargo_claim` | `/x402/cargo-claim` | $1.50 | `load_number`, `value_claimed`, `notes` |
| `broker_demand` | `/x402/broker-demand` | $4.99 | `carrier_name`, `broker_mc`, `load_number`, `amount_owed` |
| `toll_match_call` | `/x402/toll-match-call` | $0.75 | `csv`, `loads` |

Tools that take documents (`invoice_packet`, `doc_check`, `damage_photo`, `compliance_packet`, `ifta_quarter`) need a file upload. On the `/x402/...` routes, send documents as multipart form data, or as JSON `{"documents": [{"filename": "...", "content_type": "application/pdf", "base64": "..."}]}`.

## MCP

`initialize` and `tools/list` are open. `tools/call` needs a prepaid API key:

```bash
claude mcp add --transport http sliphaul https://sliphaul.com/mcp --header "Authorization: Bearer YOUR_SLIPHAUL_KEY"
```

```json
{ "mcpServers": { "sliphaul": { "url": "https://sliphaul.com/mcp", "headers": { "Authorization": "Bearer YOUR_SLIPHAUL_KEY" } } } }
```

## Keys and payment

- `POST /v1/keys` with `{"email": "you@example.com", "role": "broker", "accept_terms": true}` creates a free key when signup allows that email. The key starts with $0. The $5 starter credit unlocks after email verification, once per email.
- Top up a prepaid balance with $10, $25 or $50 on the website. Credits don't expire.
- On x402, an unpaid request gets HTTP 402 with the payment requirements in the `PAYMENT-REQUIRED` header (x402 version 2).

## Notes on results

- Check results are an indicator, not a fraud verdict.
- The carrier check is not a consumer report. SlipHaul is not a consumer reporting agency.
- The broker credit check is not a credit score.
- Demand letter and cargo claim drafts are not legal advice. SlipHaul is not a law firm.
- SlipHaul Tolls organizes existing toll statements. It does not issue transponders and is not a toll provider.

Calling the SlipHaul API, creating a key, or paying with x402 means you accept the [Terms](https://sliphaul.com/terms.html) and [Privacy Policy](https://sliphaul.com/privacy.html).

## License

[MIT](LICENSE)

## Glama

SlipHaul is listed on Glama as a remote MCP connector: [SlipHaul on Glama](https://glama.ai/mcp/connectors/com.sliphaul/mcp). There you can browse the server's tools and its quality rating, and test the server online with the [MCP Inspector](https://glama.ai/mcp/inspector).

[![SlipHaul MCP connector](https://glama.ai/mcp/connectors/com.sliphaul/mcp/badges/score.svg)](https://glama.ai/mcp/connectors/com.sliphaul/mcp)
