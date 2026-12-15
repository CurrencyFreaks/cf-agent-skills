# Endpoints

Base URL: `https://api.currencyfreaks.com/v2.0/`. Every call is a `GET`. The key
goes in the `apikey` query parameter. The machine-readable spec is
https://currencyfreaks.com/openapi.json.

Shared parameters:

- `base`: currency code, case-insensitive, default `USD`. A non-USD base needs
  Starter or above.
- `symbols`: comma-separated codes, case-insensitive. Leave it out for all
  1000+ currencies, which makes a large response: pass only what you need.
- `format`: `json` (default) or `xml`. In XML, codes that start with a digit get
  an underscore prefix (`1INCH` becomes `_1INCH`).
- Dates: `YYYY-MM-DD`, UTC.

## Contents

- Latest rates
- Conversion (latest and historical)
- Historical rates
- Time series
- Fluctuation
- OHLC
- Average
- IP to currency
- Reference endpoints (no key)
- Cross rates

## Latest rates: `rates/latest`

Params: `base`, `symbols`. Any key plan.

```json
{
  "date": "2026-08-25 13:26:00+00",
  "base": "USD",
  "rates": { "EUR": "0.9278605451274349", "PKR": "281.6212943333344", "USD": "1.0" }
}
```

`date` is the time of the rates in UTC, formatted `YYYY-MM-DD HH:MM:SS+00`. How
fresh it is depends on the plan (see plans-and-quota.md).

## Conversion: `convert/latest` and `convert/historical`

Params: `from` and `to` (required), `amount` (greater than 0, default 1).
`convert/historical` also needs `date`. Starter and above.

```json
{
  "date": "2026-08-25 15:22:00+00",
  "from": "USD", "to": "PKR",
  "rate": "281.683",
  "givenAmount": "500.0",
  "convertedAmount": "140841.475"
}
```

`date` is `YYYY-MM-DD HH:MM:SS+00` for latest and `YYYY-MM-DD` for historical.
To convert many amounts or pairs, one `rates/latest` call plus local math
(see Cross rates) uses one request instead of one per conversion.

## Historical rates: `rates/historical`

Params: `date` (required, a past day), `base`, `symbols`. Starter and above.
Same shape as latest, with `date` as `YYYY-MM-DD`.

Major fiat currencies go back to 1984-11-28. Newer currencies and crypto start
at their listing date: check `historical-data-limits` before asking for old
dates. A date with no data returns `404`. For today, use `rates/latest`.

## Time series: `timeseries`

Params: `startDate` (required), `endDate` (default: yesterday), `base`,
`symbols`. Professional and above. The range is at most 365 days, both ends
counted, and costs one request.

```json
{
  "startDate": "2026-07-01", "endDate": "2026-07-03", "base": "USD",
  "historicalRatesList": [
    { "date": "2026-07-01", "rates": { "EUR": "0.85" } },
    { "date": "2026-07-02", "rates": { "EUR": "0.851" } }
  ]
}
```

For more than 365 days, split the range into blocks of up to 365 days and join
the lists. Weekends are included.

## Fluctuation: `fluctuation`

Params: `startDate` (required), `endDate` (default: yesterday), `base`,
`symbols`. Professional and above. No range cap: one call can cover the whole
archive.

```json
{
  "startDate": "2026-06-01", "endDate": "2026-07-01", "base": "USD",
  "rateFluctuations": {
    "JPY": { "startRate": "150.1", "endRate": "147.3", "change": "2.8", "percentChange": "1.87" }
  }
}
```

The sign of `change` and `percentChange` follows the server's convention, which
can read opposite to what users expect. State direction from the two rates:
`endRate > startRate` means the currency weakened against the base (more units
per base). Quote both rates when you report a move.

## OHLC: `ohlc`

Params: `date` (required), `base`, `symbols`. Starter and above.

Open, high, low and close for one finished UTC day (00:01 to 00:00). `close`
equals that day's historical rate. Data starts 2020-04-19. Today returns `404`:
use yesterday or earlier.

```json
{ "date": "2026-11-27", "base": "USD",
  "rates": { "EUR": { "open": "0.911577", "high": "0.914788", "low": "0.910415", "close": "0.914495" } } }
```

With a non-USD base, `open` and `close` are exact, and `high` and `low` are the
widest possible bounds. Say so when it matters. `206` means some requested
codes had no data and are missing from `rates`.

## Average: `average`

Params: `startDate` (required), `endDate` (default: yesterday), `base`,
`symbols`, `period` = `month`, `quarter`, `year` or `total`. Growth and above.
The range is at most 5 years.

```json
{
  "startDate": "2026-09-01", "endDate": "2026-10-31", "base": "USD", "period": "month",
  "averageRatesList": [
    { "period": "2026-09", "startDate": "2026-09-01", "endDate": "2026-09-30", "days": 30,
      "rates": { "EUR": { "averageRate": "0.86892", "minRate": "0.85955", "maxRate": "0.88284", "days": 30 } } }
  ]
}
```

Period labels: `2026-09` (month), `2026-Q3` (quarter), `2026` (year), `total`.
Per-currency `days` can be lower than the period's `days` when a currency has
gaps. `206` means a requested code is missing from at least one period.

## IP to currency: `iptocurrency`

Params: `from` (required), `ip` (IPv4 or IPv6; default is the caller's IP),
`amount`. Growth and above.

```json
{ "date": "2026-08-25 13:26:00+00", "from": "USD", "to": "PKR", "rate": "281.62",
  "ipAddress": "182.186.18.9", "givenAmount": "50.0", "convertedAmount": "14081.0" }
```

The local currency is in `to`. Called from a server, the default IP is the
server's own: always pass the visitor's IP explicitly.

## Reference endpoints (no key)

- `currency-symbols`: code and full name of every currency. Small. Use it to
  look up or validate a code.
- `supported-currencies`: name, country, `status`, `availableFrom`,
  `availableUntil` and flag `icon` per code. Large (about 270 KB). Crypto has
  `countryCode: "Crypto"`, metals `"Metal"`, both with `countryName: "Global"`.
  `status` is `AVAILABLE` or `DEPRECIATED`.
- `historical-data-limits`: `availabilityPeriod` per code, as
  `"YYYY-MM-DD to YYYY-MM-DD"`.

## Cross rates

All rates share one base, so any pair comes from one response:

```
rate(A -> B) = rates[B] / rates[A]
amount_in_B  = amount_in_A * rates[B] / rates[A]
```

Do the division with a decimal type. This turns one `rates/latest` call into
every pair the user needs.
