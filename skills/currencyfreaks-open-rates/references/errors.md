# Handling failures

How to respond when a `lookup_open_rates` call fails, or succeeds without
everything that was asked for. Read this before reporting any failure.

## Where a failure can come from

1. **The connection.** The tool is missing or every call fails before an
   answer. The server needs no sign-in, so this is the client: check that the
   server URL is exactly `https://open-rates-mcp.currencyfreaks.com/mcp` with
   the HTTP transport, and reconnect it (in Claude Code, `/mcp`).
2. **The tool's input check.** Arguments are checked before any rates are
   looked up. The error text starts with `1 validation error for
   call[lookup_open_rates]` and names the argument:
   - `date`: `String should match pattern '^\d{4}-\d{2}-\d{2}$'`. Send the date
     as `YYYY-MM-DD`.
   - `symbols`: `Input should be a valid list`. Send a list, `["EUR", "GBP"]`,
     not a string. (The key-based CurrencyFreaks MCP server takes `symbols` as a
     comma-separated string; this one does not.)
3. **The Open Rates API.** The error text is the status in brackets and the
   API's message, for example `[400] date cannot be in the future`.

## What each message means

| Error | Meaning | What to do |
| --- | --- | --- |
| `[400] date cannot be in the future` | The date is after today (UTC) | Use today or earlier. Omit `date` for the latest day. |
| `[400] date is not a real day` | Such as `2026-02-30` | Fix the date. |
| `[400] date must look like YYYY-MM-DD` | Wrong date format | Send `YYYY-MM-DD`. |
| `[400] base must be a 3-letter currency code, e.g. EUR` | `base` is empty or not three letters | Send a three-letter code. |
| `[404] no rate for XYZ on 2026-12-15` | That base has no rate on that day: an unknown code, or one with no data that early | Check the code by calling without `symbols`, or try a later day. |
| `[404] no rates found for 1948-01-02` | Before the first day with data, 1948-06-21 | Use a later date. |
| `[429]` | The server's per-IP rate limit | Slow down. Do not retry in a loop; reuse rates already fetched. |
| Network error or `[5xx]` | The server or its upstream failed | Retry at most 3 times with a growing delay, then stop and report. |

Never retry a `400` or `404` unchanged: the same input fails the same way.

## Results that are not complete

These come back as a success, so read the result before reporting it:

- **`_missing_symbols`** lists requested codes with no rate that day, with a
  `_missing_note`. Use the rates that came back and name the missing codes.
  Older days cover fewer currencies, so a missing code on an old day is normal.
- **`date` earlier than the day asked for.** That day had no rates and the
  closest earlier day came back. Report the returned `date`.

## Never

- Fill a failure or a missing code with a rate from memory or an estimate. Say
  no rate was fetched for it.
- Switch to the key-based CurrencyFreaks API without asking: it needs a key and
  a paid plan. Offer it, and let the user choose.

## Telling the user

Say what failed, quote the error, and say what fixes it. For example: "No rate
for PKR on 1950-03-01: `_missing_symbols` lists it, because few central banks
published PKR rates then. EUR and GBP came back for that day."
