# Errors

Every error from `api.currencyfreaks.com` uses the same JSON envelope:

```json
{
  "timestamp": 1796979950278,
  "status": 401,
  "error": "Invalid Api Access Exception",
  "message": "Provided API key is invalid. [Contact tech. support for assistance at support@currencyfreaks.com]",
  "path": "/v2.0/rates/latest"
}
```

`status` and `message` are always present. Show the user `message` as written;
it names the exact problem.

## What to do per status

| Status | Meaning | Retry? | Action |
| --- | --- | --- | --- |
| `400` | Bad parameter, bad date or amount, or **no API key sent** | No | Fix the request. If the message asks for a key, the key is missing, not wrong. |
| `401` | Key invalid or inactive | No | Ask the user to check the key in the dashboard (https://billing.currencyfreaks.com/). Repeated bad-key calls look like abuse. |
| `402` | Plan does not include this endpoint or parameter | No | Tell the user which plan the message names. Offer a lower-plan route if one exists (see SKILL.md step 2). |
| `404` | No rates for that date, currency or range | No | Check `historical-data-limits` for the code; for today use `rates/latest`; for OHLC use a finished day. |
| `206` | Partial result (`ohlc`, `average`) | No | Use the data, and name the codes that are missing. |
| `429` | Quota used up | No | Stop. It does not clear in seconds. See plans-and-quota.md. |
| `5xx` | Server fault | Yes | Up to 3 retries after 1 s, 2 s, 4 s. Then stop and report. |
| Network error or timeout | | Yes | Same as `5xx`. Use a 10 second timeout per request. |

Example `402` message: `This feature is available on Professional plan and
onwards!`. Example `404` message: `Rates of provided date 1970-01-01 are not
available in our database`.

## In application code

- Raise a typed error carrying `status` and `message`, so callers can tell a
  plan problem from an outage.
- On `5xx` or timeout for latest rates, serve the last cached rates with their
  original timestamp and mark them stale, rather than failing the page.
- Never retry `4xx` automatically.
- Log the `path` and `status`, never the full URL, because it holds the key.

## Through the MCP server

MCP tools return these errors as tool results with a guidance field instead of
raising. Read the result before reporting success; the same rules apply.

## Where to send the user

Account, billing or key problems: the dashboard at https://billing.currencyfreaks.com/.
Anything else that persists: https://currencyfreaks.com/contact or
support@currencyfreaks.com.
