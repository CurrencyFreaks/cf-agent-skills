# Handling failures

How to respond when a CurrencyFreaks MCP tool call fails.

## What an error looks like

Tool calls do not crash the server. A failed call comes back as a tool result
marked as an error:

```json
{
  "error": "Invalid Api Access Exception",
  "code": 401,
  "message": "Provided API key is invalid.",
  "guidance": "The API key is invalid or inactive. ..."
}
```

`message` comes from the API and names the exact problem. `guidance` is the
server's generic advice for that code. Read both, decide from the message, and
show the user the message as written. A paraphrase loses the detail that tells
them what to fix.

Some guidance text is written for the local server: advice to check
`CURRENCYFREAKS_API_KEY` in the client config does not apply to the hosted
server, where the key was entered on the connect page. Tell a hosted user to
remove the server and connect again with a working key.

## What to do per code

| Code | Meaning | Retry? | Action |
| --- | --- | --- | --- |
| `400` | Bad currency code, date, amount or IP, or no key sent | No | Fix the input. Check a code with `list_currencies`. If the message asks for a key, the key is missing, not wrong. |
| `401` | Key invalid or inactive | No | Ask the user to check the key in the dashboard at https://billing.currencyfreaks.com/. Repeated bad-key calls look like abuse. |
| `402` | The plan does not include this tool or parameter | No | Tell the user which plan unlocks it (see the table in SKILL.md), and offer a lower-plan route if one exists. |
| `404` | No rates for that currency, date or range | No | Check the code's data range with `list_currencies` and `detailed`. For today's rates use `get_latest_rates`. |
| `429` | The plan's request quota is used up | No | Stop. It does not clear in seconds. The user can wait for the next billing period, turn on overages (Growth and Professional), or upgrade. |
| `499` | The request to CurrencyFreaks timed out | Yes | Retry once or twice. |
| `5xx` | Server fault | Yes | Up to 3 retries with a growing delay (1 s, 2 s, 4 s), then stop and report. |

## Never loop without a ceiling

Cap retries, increase the delay between attempts, and stop when the cap is
reached. Only timeouts and server faults are worth retrying; every `4xx` fails
the same way on a retry and spends nothing useful.

## Where to send the user

Account, billing or key problems: the dashboard at
https://billing.currencyfreaks.com/. Bugs in the MCP server:
https://github.com/CurrencyFreaks/currencyfreaks-mcp/issues. Anything else that
persists: https://currencyfreaks.com/contact or support@currencyfreaks.com.
