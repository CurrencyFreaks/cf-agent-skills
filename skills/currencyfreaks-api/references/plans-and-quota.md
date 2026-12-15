# Plans and quota

Current prices and plan details: https://currencyfreaks.com/pricing (also
machine-readable at https://currencyfreaks.com/pricing.md). Check there before
quoting prices; do not quote them from memory.

## What each plan unlocks

Each plan includes everything in the plans above it.

| Plan | Requests | Rate refresh | Adds |
| --- | --- | --- | --- |
| Starter | 15,000 a month (180,000 a year on annual) | hourly | any `base`, conversion, historical rates, historical conversion, OHLC |
| Growth | 150,000 a month (1.8 million a year) | every 10 minutes | IP to currency, average rates |
| Professional | 550,000 a month (6.6 million a year) | every 60 seconds | time series, fluctuation |
| Enterprise | custom | every 60 seconds | custom SLAs, distribution licence, permanent storage |

`rates/latest` with the default USD base works on any key. Older free keys may
still exist; they get `rates/latest` with USD base only.

The reference endpoints (`currency-symbols`, `supported-currencies`,
`historical-data-limits`) need no key and do not need a plan.

## How requests are counted

- Each request is one call, whatever it returns: one currency or 1000+, one day
  or 365 days. Range endpoints are the cheapest way to get many days.
- There is no per-second, per-minute, hourly or daily limit. A user can spend a
  month's quota in a day, so a runaway loop is expensive: cap loops and cache.
- The account owner gets emails at 80%, 90% and 100% of the quota.

## At the quota

- **Starter:** requests stop at 100% and return `429` until the next billing
  period, or right away after an upgrade.
- **Growth and Professional:** overages are on by default. Requests keep working
  and extra calls are billed at the end of the period, up to a cap of 25% of the
  plan quota. After the cap, or with overages turned off in the dashboard (https://billing.currencyfreaks.com/), the
  API returns `429` until the next period.

So a `429` is never a short wait. Do not retry it. Tell the user the quota is
used up and what their options are.

## Picking a plan for the user

Match the plan to the lowest feature the code needs and to the refresh speed the
product needs:

- Prices shown in a shop, converted once an hour: Starter.
- Visitor's local currency from IP, or monthly average rates for accounting:
  Growth.
- Charts over a date range, "how much did X move" questions, or rates under one
  minute old: Professional.

If a design only needs a Professional feature for a small part, mention the
lower-plan alternative (for example a few `rates/historical` calls instead of
`timeseries` for three dates) and let the user choose.
