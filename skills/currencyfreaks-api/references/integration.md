# Integrating CurrencyFreaks into an app

Read data-use.md too: it decides whether rates may be stored or shown.

## Architecture

```
browser/app  ->  your server endpoint  ->  cache  ->  api.currencyfreaks.com
```

- **The key stays on the server.** Read it from `CURRENCYFREAKS_API_KEY`. Never
  call `api.currencyfreaks.com` from browser JavaScript or a mobile app, where
  the key is visible. Add the env var name to `.env.example`, not the value.
- **One shared cache** in front of the API. Many page views should cost one
  request per refresh interval, not one each.
- **Fetch once, derive many.** Get `rates/latest` with the `symbols` the app
  uses, and compute every pair locally (see endpoints.md, Cross rates).

## Cache TTL

Match the TTL to the plan's refresh speed. Refreshing faster spends quota for no
new data.

| Data | TTL |
| --- | --- |
| Latest rates, Starter | 60 minutes |
| Latest rates, Growth | 10 minutes |
| Latest rates, Professional | 1 minute |
| A finished past day (historical, OHLC, a closed range) | long (hours or days): it does not change |
| Currency list | 24 hours |

Budget check: 24 hours x 60 minutes / TTL in minutes = requests a day for one
cache key. With one cache key, Starter at a 60 minute TTL uses about 720
requests a month, well under the 15,000 quota.

On non-Enterprise plans this must be a cache with an expiry, not a database
table (data-use.md).

## Precision

The API sends numbers as strings. Keep them as strings until you compute, and
compute with a decimal type:

- JavaScript or TypeScript: `decimal.js` or `big.js`. Not `parseFloat` for money.
- Python: `decimal.Decimal(rate_string)`.
- Java: `new BigDecimal(rateString)`.
- Round once, at display, to the currency's minor units (2 for most fiat, 0 for
  JPY and KRW, 8 or more for crypto).

## Timestamps

`rates/latest` returns `"2026-08-25 13:26:00+00"`. To parse it as ISO 8601,
replace the space with `T` and `+00` with `Z`. Show the time next to rates in
the UI, for example "Rates as of 13:26 UTC".

## TypeScript example (Node 18+, server side)

```ts
import Decimal from "decimal.js";

const BASE_URL = "https://api.currencyfreaks.com/v2.0";
const TTL_MS = 60 * 60 * 1000; // Starter: hourly refresh

type Rates = { date: string; base: string; rates: Record<string, string> };
let cache: { value: Rates; expires: number } | null = null;

export class CurrencyFreaksError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

async function call<T>(path: string, params: Record<string, string>): Promise<T> {
  const key = process.env.CURRENCYFREAKS_API_KEY;
  if (!key) throw new Error("CURRENCYFREAKS_API_KEY is not set");
  const url = `${BASE_URL}/${path}?${new URLSearchParams({ ...params, apikey: key })}`;

  for (let attempt = 0; ; attempt++) {
    let res: Response;
    try {
      res = await fetch(url, { signal: AbortSignal.timeout(10_000) });
    } catch (err) {
      if (attempt >= 3) throw err;
      await new Promise((r) => setTimeout(r, 1000 * 2 ** attempt));
      continue;
    }
    if (res.ok) return (await res.json()) as T;
    const body = await res.json().catch(() => ({}));
    if (res.status >= 500 && attempt < 3) {
      await new Promise((r) => setTimeout(r, 1000 * 2 ** attempt));
      continue;
    }
    throw new CurrencyFreaksError(res.status, body.message ?? res.statusText);
  }
}

export async function latestRates(symbols: string[]): Promise<Rates> {
  if (cache && cache.expires > Date.now()) return cache.value;
  try {
    const value = await call<Rates>("rates/latest", { symbols: symbols.join(",") });
    cache = { value, expires: Date.now() + TTL_MS };
    return value;
  } catch (err) {
    if (cache) return cache.value; // stale but usable; its timestamp shows its age
    throw err;
  }
}

export function convert(amount: string, from: string, to: string, r: Rates): Decimal {
  return new Decimal(amount).mul(r.rates[to]).div(r.rates[from]);
}
```

## Python example (server side)

```python
import os, time, json
import urllib.error, urllib.parse, urllib.request
from decimal import Decimal

BASE_URL = "https://api.currencyfreaks.com/v2.0"
TTL = 3600  # Starter: hourly refresh
_cache = {"value": None, "expires": 0.0}

class CurrencyFreaksError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status

def call(path, **params):
    params["apikey"] = os.environ["CURRENCYFREAKS_API_KEY"]
    url = f"{BASE_URL}/{path}?{urllib.parse.urlencode(params)}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=10) as res:
                return json.load(res)
        except urllib.error.HTTPError as e:
            try:
                message = json.loads(e.read()).get("message", e.reason)
            except ValueError:
                message = e.reason
            if e.code < 500 or attempt == 3:
                raise CurrencyFreaksError(e.code, message)
        except urllib.error.URLError:
            if attempt == 3:
                raise
        time.sleep(2 ** attempt)

def latest_rates(symbols):
    if _cache["value"] and _cache["expires"] > time.time():
        return _cache["value"]
    try:
        value = call("rates/latest", symbols=",".join(symbols))
    except Exception:
        if _cache["value"]:
            return _cache["value"]
        raise
    _cache.update(value=value, expires=time.time() + TTL)
    return value

def convert(amount, src, dst, rates):
    r = rates["rates"]
    return Decimal(str(amount)) * Decimal(r[dst]) / Decimal(r[src])
```

In a multi-process or serverless deploy, move the cache to Redis or the
platform's cache with the same TTL; a per-process cache multiplies requests by
the number of instances.

## Checklist before handing code to the user

- Key read from the environment, only on the server.
- One cache, TTL matched to the plan.
- Decimal math, rounding only at display.
- Rate timestamp shown or logged.
- Retries only on `5xx` and network errors, capped at 3.
- Nothing written to a database or file on a non-Enterprise plan.
- Rates themselves not shown to end users unless the user has Enterprise.
