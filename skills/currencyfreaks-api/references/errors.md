# Handling failures

How to respond when a CurrencyFreaks MCP call fails. Read this before reporting
any failure to the user.

## Where a failure can come from

A failure reaches the agent at one of three layers. Find the layer first,
because each needs a different response.

1. **The connection to the server.** The tools are missing, or every call fails
   before reaching CurrencyFreaks. On the hosted server this usually means the
   client is not signed in: the server answers `401` with a `WWW-Authenticate`
   header and the client should open the connect page. Ask the user to
   reconnect the server in their client (in Claude Code, `/mcp`). On the local
   server, the process did not start: check Node.js 18 or newer and that the
   client config runs `npx -y @currencyfreaks/mcp`.
2. **The tool's input check.** The server validates arguments before it calls
   the API, so these cost no request: a date not in `YYYY-MM-DD` form, an amount
   that is not a number greater than 0, a missing required argument. Fix the
   argument and call again.
3. **The CurrencyFreaks API.** The call reached the API and it said no. The
   tool returns an error result:

```json
{
  "error": "Invalid Api Access Exception",
  "code": 401,
  "message": "Provided API key is invalid. [Contact tech. support for assistance at support@currencyfreaks.com]",
  "guidance": "The API key is invalid or inactive. ..."
}
```

`message` is the API's own text and names the exact problem. `guidance` is the
server's generic advice for the code. Decide from the message, and show the
user the message as written: a paraphrase loses the detail that tells them what
to fix. An error without a `code` (`UNEXPECTED_ERROR`) is a fault in the server
itself: report it and stop.

## Do not trust guidance over the message

The `guidance` text is fixed per code and can be wrong for the situation:

- It tells the user to check `CURRENCYFREAKS_API_KEY` in the client config. That
  applies only to the local server. A hosted user fixes the key by removing the
  server and connecting again.
- It mentions a free or Developer plan and a free key, and so does the local
  server's own missing-key message (`Get a free key at ...`). CurrencyFreaks
  sells no free plan now: do not tell the user a key is free. Send them to
  https://currencyfreaks.com/pricing to pick a plan, and use the plan table in
  SKILL.md for which plan unlocks what. For free daily rates with no key,
  offer the Open Rates MCP server.
- For a `404` on a date it suggests a nearby business day. Prefer the range the
  message itself gives (see below).

## What each message means

| Code | Message (as the API sends it) | Meaning | What to do |
| --- | --- | --- | --- |
| `400` | `Please provide API Key to use CurrencyFreaks API...` or `CURRENCYFREAKS_API_KEY is not set...` | No key reached the API | Local server: the key is missing from the client config. Hosted: reconnect. The key is missing, not wrong. |
| `401` | `Provided API key is invalid...` | The key does not exist | Ask the user to copy the key again from https://billing.currencyfreaks.com/. Never retry. |
| `401` | `Provided API key is inactive...` | The key exists but its subscription is not active | A billing problem, not a typo: the user renews or pays in the dashboard. Never retry. |
| `402` | `This feature is available on {PLAN} plan and onwards!` | The plan does not include this tool or parameter (a non-USD `base` counts) | Tell the user the plan the message names. Offer a route the plan does allow (see below). |
| `429` | `You have exceeded the limit of {N} requests for your subscribed plan {PLAN}...` | The quota for this billing period is used up | Stop all calls. Quote the message. Options: wait for the next period, turn on overages (Growth, Professional), or upgrade. |
| `400` | `Invalid Amount...`, `From Currency is invalid...`, `Provided Date ... is in invalid format...`, `Invalid URL Parameters`, `You have provided invalid parameters for this endpoint` | A bad argument | Fix the argument. Check codes with `list_currencies`. |
| `400` | `Starting date cannot be after current date or ending date.` | The range is reversed or in the future | Swap or correct the dates. |
| `400` | `Provided IP Address {IP} is invalid.` | Not a valid IPv4 or IPv6 address | Fix the IP. |
| `404` | `Rates of provided currency {CODE} are available from {FROM} to {UNTIL} in our database!` | The date is outside that currency's data | Use a date inside the range the message gives, and tell the user why. |
| `404` | `Rates of provided date {DATE} are not available in our database` | No rates on that date | Check the range with `list_currencies` and `detailed`. For today, use `get_latest_rates`. |
| `404` | `Rates of provided currency {CODE} are not available...`, `Rates of provided Symbols are not available...`, `Rates of provided base and symbols are not found for given intervals.` | A code is unknown, or has no data in the range | Look the code up with `list_currencies`. It may be misspelled, or `DEPRECIATED` and no longer updated. |
| `404` | `Geolocation of provided IP {IP} is unknown.` | The IP has no known country (private, reserved, or new) | Say so. A private address such as `192.168.x.x` never resolves. |
| `499` | `Request to CurrencyFreaks timed out after {N}ms.` | The API did not answer in time | Retry once or twice. Local users can raise `CURRENCYFREAKS_REQUEST_TIMEOUT_MS` (default 15000). |
| `502` | `Could not reach CurrencyFreaks: ...` | Network failure between the server and the API | Retry a few times with a growing delay. |
| `5xx`, or a non-JSON response | `CurrencyFreaks returned a non-JSON response: ...` | The API or something in front of it failed | Retry up to 3 times (1 s, 2 s, 4 s), then stop and report. |

## Is it worth retrying?

Ask whether sending the same call again could change the result.

**Never retry unchanged:**

- **Key problems** (`400` with no key, `401`). They fail identically every time,
  and repeated bad-key calls look like abuse.
- **Plan problems** (`402`). Only an upgrade changes the answer.
- **Quota problems** (`429`). This is not a rate limit that clears in seconds.
  Waiting and retrying in the same session will fail the same way.
- **Bad input** (`400`, and the `404`s above). Fix it first.

**Retry with backoff:** `499`, `502` and other `5xx`. At most 3 attempts, with
the delay growing each time, then stop and tell the user.

**Retry differently:**

- **One bad code in a list.** If a call with several `symbols` fails on one
  code, find the bad one with `list_currencies`, drop or fix it, and call once
  with the corrected list.
- **A date out of range.** Use the range from the `404` message.
- **A `402` with a lower-plan route.** Without `get_time_series`, a handful of
  days can come from one `get_historical_rates` call each: say how many
  requests that costs before doing it. Without a non-USD `base`, use USD rates
  and divide (`rates[B] / rates[A]`).

## In a job with many calls

- **Stop at the first `401`, `402` or `429`.** Every later call fails the same
  way. Do not let a loop keep running.
- **Keep what already succeeded** and report it, and list which items failed
  and with which message. Never drop failed items silently.
- **Do not mix sources.** If some calls failed, do not fill the gaps from
  another source or from memory without saying so.

## Never

- Fall back to a rate from memory, an estimate, or a "rough range" after a
  failure. Say no rate was fetched.
- Switch to the free Open Rates API without asking. It is daily, covers fewer
  currencies and is for non-commercial use; offer it, and let the user choose.
- Report a failed call as a success, or retry anything without a cap.

## Telling the user

Say what failed, quote the message, and say what fixes it, in that order. For
example: "The rates call failed: `This feature is available on Professional
plan and onwards!` Daily time series needs Professional. On your plan I can
fetch the five dates you need with one call each (five requests), or you can
upgrade."

## Where to send the user

- Key, subscription, billing or overage settings: the dashboard at
  https://billing.currencyfreaks.com/
- Setting up or reconnecting the MCP server: https://currencyfreaks.com/mcp-server
- A bug in the MCP server: https://github.com/CurrencyFreaks/currencyfreaks-mcp/issues
- Anything else that persists: https://currencyfreaks.com/contact or
  support@currencyfreaks.com
