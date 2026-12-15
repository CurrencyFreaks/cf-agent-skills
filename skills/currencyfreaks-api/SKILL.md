---
name: currencyfreaks-api
description: >
  Calls and integrates the CurrencyFreaks exchange rate API (api.currencyfreaks.com,
  v2.0): latest, historical, time series, fluctuation, OHLC and average rates,
  currency conversion and IP to currency, for 1000+ fiat currencies,
  cryptocurrencies and metals (XAU, XAG, XPT, XPD). Use when the user mentions
  CurrencyFreaks, has a CurrencyFreaks API key or MCP server, the project already
  calls api.currencyfreaks.com, or the user asks to build exchange rates or
  currency conversion on CurrencyFreaks. Covers endpoint and plan choice, request
  quota, errors, decimal precision and the data licence rules on storing and
  showing rates.
license: MIT
compatibility: >
  Works with or without the CurrencyFreaks MCP server. Direct HTTP calls need a
  CurrencyFreaks API key in CURRENCYFREAKS_API_KEY.
metadata:
  version: "1.0.1"
  homepage: "https://currencyfreaks.com"
  openapi: "https://currencyfreaks.com/openapi.json"
---

# CurrencyFreaks API

One API key, one request quota per plan, and REST endpoints under
`https://api.currencyfreaks.com/v2.0/`. Every request counts as one call against
the quota, whatever the number of currencies or days it returns.

For the free daily rates with no key, use the `currencyfreaks-open-rates` skill
instead.

## Step 1: pick how to call it

- **MCP tools available** (a CurrencyFreaks server is connected): use them for
  one-off questions in the conversation. Tool names differ between server
  versions (`get_latest_rates` on the npm package, `lookup_latest_rates` on some
  hosted builds), so match by purpose. The MCP server has no OHLC or average
  rates tool: use HTTP for those.
- **Shell available, no MCP**: call the endpoint over HTTPS with the key read
  from the environment, and never print the full URL, because it holds the key.
  Example:
  `curl -s "https://api.currencyfreaks.com/v2.0/rates/latest?apikey=$CURRENCYFREAKS_API_KEY&symbols=EUR,GBP,PKR"`
  Follow the retry rules in step 5.
- **Writing code for the user's app**: read
  [references/integration.md](references/integration.md) first. It has the server
  side client, caching and precision rules.

If the user wants MCP and it is not connected, point them to
https://currencyfreaks.com/mcp-server. Hosted: `https://mcp.currencyfreaks.com/mcp`
(sign in with the key on the connect page). Local:
`npx -y @currencyfreaks/mcp` with `CURRENCYFREAKS_API_KEY` in the client's `env`
block, Node.js 18+.

## Step 2: pick the endpoint

| Need | Endpoint | Lowest plan |
| --- | --- | --- |
| Current rates | `rates/latest` | any key (non-USD `base` needs Starter) |
| Convert at current rate | `convert/latest` | Starter |
| Rates on one past day | `rates/historical?date=` | Starter |
| Convert at a past day's rate | `convert/historical?date=` | Starter |
| Open, high, low, close of a finished day | `ohlc?date=` | Starter |
| Average, min, max per month, quarter, year | `average?startDate=&period=` | Growth |
| Local currency of a visitor's IP | `iptocurrency?from=` | Growth |
| Every day in a range (max 365 days) | `timeseries?startDate=&endDate=` | Professional |
| Change between two dates | `fluctuation?startDate=&endDate=` | Professional |
| Code lookup, coverage dates | `currency-symbols`, `supported-currencies`, `historical-data-limits` | no key |

Parameters, response shapes and per-endpoint gotchas:
[references/endpoints.md](references/endpoints.md).

**Spend fewer calls.** One `rates/latest` call with `symbols=` returns every pair
the user needs; cross rates come from dividing two rates (see endpoints.md). For
more than a few days, one `timeseries` call replaces one call per day. Never loop
`rates/historical` over a range on a plan that has `timeseries`.

## Step 3: check the plan before building

If the user has not said their plan, ask before writing code that depends on
Growth or Professional features, or design so the feature is optional. A call
above the plan returns `402` with a message naming the plan that unlocks it.
Plans, quotas, refresh speed and what happens at the quota:
[references/plans-and-quota.md](references/plans-and-quota.md).

Never tell the user a feature is missing because one MCP tool is absent: check
the table above first.

## Step 4: read results correctly

- **Rates and amounts are decimal strings** (`"281.6212943333344"`). Parse with
  a decimal type, never with float math, when the number feeds money.
- **Rates mean units of each currency per 1 unit of `base`.** `rates.PKR =
  "281.62"` with base USD means 1 USD = 281.62 PKR.
- **Dates are UTC.** `rates/latest` returns `date` as `2026-08-25 13:26:00+00`,
  which is not ISO 8601: convert it before parsing in strict libraries. Report
  this timestamp with every rate you give the user.
- **`206` is a partial success** on `ohlc` and `average`: some requested
  currencies have no data and are left out. Say which ones.
- **Fluctuation sign:** derive direction from `startRate` and `endRate`, not
  from the sign of `change`.
- **`status: "DEPRECIATED"`** is the API's own spelling for currencies no
  longer updated. Match it exactly.

## Step 5: when a call fails

Read `message` and act on the status. Full table:
[references/errors.md](references/errors.md).

- `400` bad parameter or **missing key**. Fix the request; do not retry as is.
- `401` invalid or inactive key. Never retry. Ask the user to check the key.
- `402` plan does not include the feature or parameter. Tell the user which
  plan unlocks it; offer a lower-plan alternative if one exists.
- `404` no data for that date or currency (also OHLC for today).
- `429` **the quota is used up.** There is no per-second throttling, so waiting
  seconds does not help. Stop and tell the user.
- `5xx` or network error: retry at most 3 times, after 1 s, 2 s and 4 s.

## Step 6: respect the data licence

Before building anything that stores rates or shows them to other people, read
[references/data-use.md](references/data-use.md). In short: on Starter, Growth
and Professional, rates may be cached but not written to a database or file,
and showing the rates themselves to end users (rate tables, tickers, currency
pages) needs Enterprise. Showing values derived from rates, such as a converted
price, is fine. If the request needs Enterprise rights, say so once and offer
the compliant design; do not silently build either one.

## Never

- Put the API key in browser code, a mobile app bundle, a repo or a log line.
- Echo a key the user pasted, or write it to a file to make it persist.
- Retry `401`, `402` or `429`, or retry anything without a cap.
- Loop single-day calls over a range when one range call exists.
- Present a rate without its timestamp, or round money with float math.
- Change `DEPRECIATED` to `DEPRECATED`.
