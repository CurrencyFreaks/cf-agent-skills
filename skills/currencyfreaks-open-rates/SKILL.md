---
name: currencyfreaks-open-rates
description: >
  Fetches daily exchange rates from the CurrencyFreaks Open Rates API, a free
  currency API (open-rates.currencyfreaks.com/rates) with no signup or API key:
  about 170 currencies, any base currency, and past days back to 1948, blended
  from 127 central banks and official sources. Use when the user asks for the
  Open Rates API or free CurrencyFreaks rates, or wants a free currency API for
  a personal, learning or non-commercial project. Not for commercial products,
  intraday rates or trading: those need the currencyfreaks-api skill and an API
  key plan.
license: MIT
compatibility: >
  Needs only HTTPS access to open-rates.currencyfreaks.com. The bundled script
  needs Python 3.8+ and no packages.
metadata:
  version: "1.0.1"
  homepage: "https://currencyfreaks.com/open-rates-api"
---

# CurrencyFreaks Open Rates API

A free currency API: one URL, two optional parameters, JSON back. No account,
no API key, open CORS, and no request quota. There is an IP-based rate limit,
so a tight loop can still be refused.

```
GET https://open-rates.currencyfreaks.com/rates
GET https://open-rates.currencyfreaks.com/rates?base=EUR&date=2026-01-15
```

- `base`: three-letter code, upper or lower case. Default `USD`.
- `date`: `YYYY-MM-DD`, back to 1948-06-21 (that first day has only one
  currency). Default: the latest published day.

From a shell: `python3 scripts/open_rates.py --base EUR --symbols USD,GBP`.

## Step 1: is Open Rates API the right fit?

Use it when all of these hold:

- The project is personal, for learning, or otherwise non-commercial.
- One rate per currency per day is enough.
- The currencies are among the roughly 170 it covers (major fiat, a few large
  cryptocurrencies, and XAU, XAG, XPT, XPD).

Otherwise say so before building, and point to the `currencyfreaks-api` skill
and https://currencyfreaks.com/pricing. That covers store prices, invoices,
payments or any live business product; rates fresher than daily; 1000+
currencies; a conversion endpoint, time series, fluctuation, OHLC or IP to
currency; and XML output.

## Step 2: read the response correctly

```json
{ "date": "2026-01-15", "base": "EUR", "rates": { "USD": 1.164, "GBP": 0.86646 } }
```

- **Rates are JSON numbers here**, unlike the key-based API, which sends
  strings. For money math, convert them to a decimal type before multiplying.
- **Rates are units of each currency per 1 unit of `base`.**
- **`date` is the day the rates belong to.** The blend publishes a rate for
  every day, weekends and holidays included, so it usually matches the day
  you asked for. When a day has no rates, you get the closest earlier day.
  Always report the returned `date`, not the requested one.
- **Older days cover fewer currencies**, because fewer central banks published
  then. A code missing from an old day is normal; say it is missing for that day.
- **These are official daily reference rates**, blended from 127 central banks
  and official sources. They are mid rates, not a bank's buy or sell price.

Any pair comes from one response: `rate(A -> B) = rates[B] / rates[A]`, or pass
`base=A` and read `rates[B]`. The base currency itself is not listed in
`rates`: treat its rate as 1.

## Step 3: errors

Errors are JSON with one `message` field. Show it as written.

| Status | Example message | Action |
| --- | --- | --- |
| `400` | `date cannot be in the future` | Use today or earlier. |
| `400` | `date is not a real day` | Fix the date. |
| `400` | `base must be a 3-letter currency code, e.g. EUR` | Fix the base. |
| `404` | `no rate for XYZ on 2026-11-25` | That base has no rate on that day; try a later day or another base. |
| `404` | `no rates found for 1948-01-02` | No data that early. The first day is 1948-06-21. |

Retry only network errors and `5xx`, at most 3 times with 1 s, 2 s and 4 s
between tries. Never retry a `4xx` unchanged. A `429` means the IP rate limit:
slow down and cache instead of retrying in a loop.

## Step 4: building it into an app

- It can be called straight from the browser: there is no key to hide.
- Rates update at least once a day, so cache the response for an hour or more
  and share it across users rather than calling on every page view. Cache only: do not write
  the rates into a database or file.
- Show the rate `date` next to any converted value.
- Use the rates inside the project; do not republish the rates themselves as a
  public rate table, feed or API. The terms are at
  https://currencyfreaks.com/tos#licence.

## Never

- Present Open Rates API as fit for a commercial product, payments or trading.
- Report the requested date when the response `date` differs.
- Call it in a tight loop or once per conversion when one cached response
  covers every pair.
- Describe these as live or real-time rates.
