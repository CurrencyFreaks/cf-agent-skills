---
name: currencyfreaks-open-rates
description: >
  Use this skill when a task needs free daily exchange rates with no signup or
  API key, or involves the CurrencyFreaks Open Rates API or its MCP server
  (open-rates-mcp.currencyfreaks.com): about 170 currencies, any base currency,
  and past days back to 1948, blended from 127 central banks and official
  sources. Use it when the user asks for free CurrencyFreaks rates, or wants a
  free currency source for a personal, learning or non-commercial project. Not
  for commercial products, intraday rates or trading: those need the
  currencyfreaks-api skill and an API key plan. Load it before the first
  lookup_open_rates call, even when the tool is already connected.
license: MIT
compatibility: >
  Works best with the Open Rates MCP server connected. Needs no API key.
metadata:
  version: "2.0.0"
  homepage: "https://currencyfreaks.com/open-rates-api"
---

# CurrencyFreaks Open Rates API

A free source of daily exchange rates: no account, no API key and no request
quota.

The Open Rates MCP server is how an agent works with it. It has one tool,
`lookup_open_rates`, which describes its own inputs. This skill covers what
sits above the call: getting connected, deciding whether Open Rates fits the
job, and reading the rates correctly.

## Before anything else: is MCP connected?

If `lookup_open_rates` is available, go straight to the work.

If it is not, help the user add the server. It needs no sign-in, so adding the
URL is the whole setup:

- Server URL: `https://open-rates-mcp.currencyfreaks.com/mcp` (Streamable HTTP)
- Claude Code:
  `claude mcp add --transport http open-rates https://open-rates-mcp.currencyfreaks.com/mcp`
- Other clients: https://currencyfreaks.com/open-rates-api#mcp

## Is Open Rates the right fit?

Use it when all of these hold:

- The project is personal, for learning, or otherwise non-commercial.
- One rate per currency per day is enough.
- The currencies are among the roughly 170 it covers: major fiat, five
  cryptocurrencies (BCH, BTC, ETH, LTC, XRP) and the metals XAU, XAG, XPT, XPD.

Otherwise say so before going further, and point to the `currencyfreaks-api`
skill and https://currencyfreaks.com/pricing. That covers store prices,
invoices, payments or any live business product; rates fresher than daily;
1000+ currencies; conversion, time series, fluctuation or IP to currency.

## Reading results correctly

```json
{ "date": "2026-11-14", "base": "USD", "rates": { "EUR": 0.90338 } }
```

- **Rates are JSON numbers here**, unlike the key-based API, which sends
  strings. For any money math, convert them to decimals before multiplying;
  never multiply the raw numbers as floats.
- **Rates are units of each currency per 1 unit of `base`.** To convert an
  amount from the base, multiply by the rate. The base itself is not listed in
  `rates`: treat its rate as 1.
- **Any pair comes from one call:** `rate(A to B) = rates[B] / rates[A]`, or pass
  `base=A` and read `rates[B]`.
- **`date` is the day the rates belong to.** The blend has a rate for every day,
  weekends and holidays included, so it usually matches the day asked for; when
  a day has none, the closest earlier day comes back. Always report the
  returned `date`, not the requested one.
- **Missing codes come back under `_missing_symbols`.** Name them to the user
  rather than dropping them silently. Older days cover fewer currencies, so a
  code missing on an old day is normal. The first day with any data is
  1948-06-21.
- **These are official daily reference rates:** mid rates, not a bank's buy or
  sell price, and not live.

## When something fails

Read [references/errors.md](references/errors.md) before reporting any
failure. It has every error the server sends and what to do about each. The
rules that matter most:

- **Read the result before reporting.** Errors come back as a tool error with
  the status and the API's message, such as `[400] date cannot be in the
  future`. Quote the message as written.
- **`symbols` is a list here**, `["EUR", "GBP"]`. A string fails the tool's
  input check before any lookup.
- **Never retry a `400` or `404` unchanged.** Fix the date, the base or the
  code first.
- **`429` is the per-IP rate limit.** Slow down and reuse what you fetched; do
  not retry in a loop.
- **Retry only network errors and `5xx`**, at most 3 times with a growing
  delay.
- **A success can be incomplete.** Name every code in `_missing_symbols`, and
  never fill a gap with a rate from memory or an estimate.

## Using the rates

- One call covers every pair for a day. Reuse it in the session rather than
  calling once per conversion.
- Rates may be used in the conversation and inside the user's project, but not
  written to a database or file, and not republished as a rate table, feed or
  API. The terms are at https://currencyfreaks.com/tos#licence.

## Never

- Present Open Rates as fit for a commercial product, payments or trading.
- Report the requested date when the response `date` differs.
- Do money math on the raw rates as floats.
- Give a rate from memory, or an estimate, when a call failed or a code was
  missing.
- Describe these as live or real-time rates.
