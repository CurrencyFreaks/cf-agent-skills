---
name: currencyfreaks-api
description: >
  Use this skill whenever a task involves CurrencyFreaks or its MCP server, or
  needs live or historical exchange rates an agent cannot produce from memory:
  latest and past rates, currency conversion, daily time series, how a currency
  moved between two dates, or the local currency of an IP address, for 1000+
  fiat currencies, cryptocurrencies and metals. It complements the CurrencyFreaks
  MCP server: the tools make the calls, and this skill covers what the tools
  cannot, including setup, which plan a tool needs, request quota, reading
  rates correctly, the data licence, and recovering from failures. For free
  daily rates with no API key, use the currencyfreaks-open-rates skill instead.
  Load it before the first CurrencyFreaks tool call, even when the tools are
  already connected.
license: MIT
compatibility: >
  Works best with the CurrencyFreaks MCP server connected. Needs a
  CurrencyFreaks API key.
metadata:
  version: "2.0.0"
  homepage: "https://currencyfreaks.com/mcp-server"
---

# CurrencyFreaks API

CurrencyFreaks is an exchange rate API: one account, one API key, and one
request quota per plan.

The CurrencyFreaks MCP server is how an agent works with it. Its tools describe
their own inputs and outputs, so this skill does not repeat them. It covers what
sits above any single tool call: getting set up, knowing which plan a tool
needs, spending the quota well, reading rates correctly, and handling failure.

## Before anything else: is MCP connected?

If CurrencyFreaks tools are available (`get_latest_rates`, `convert_currency`
and the rest), go straight to the work.

If they are not, help the user connect the server before starting. Setup for
every supported client is at https://currencyfreaks.com/mcp-server. Point the
user there rather than reciting configuration, because client config formats
change. The two ways to connect:

- **Hosted (recommended):** add `https://mcp.currencyfreaks.com/mcp` as a remote
  MCP server. The client opens a CurrencyFreaks connect page where the user
  pastes their key once; the client keeps an access token, not the key. Nothing
  to install.
- **Local:** the client runs `npx -y @currencyfreaks/mcp` with
  `CURRENCYFREAKS_API_KEY` in the `env` block of its config. Needs Node.js 18 or
  newer.

If the user has no API key and only needs daily rates, the free Open Rates MCP
server needs none: see the `currencyfreaks-open-rates` skill.

## Which tool needs which plan

A tool above the user's plan returns `402`. Check this table before telling a
user something is or is not possible, and before planning a multi-step job.

| Tool                   | What it does                                              | Lowest plan  |
| ---------------------- | --------------------------------------------------------- | ------------ |
| `list_currencies`      | Find a code; with `detailed`, its status and data range   | no key       |
| `get_latest_rates`     | Current rates for one or more currencies                  | any plan     |
| `convert_currency`     | Convert an amount now, or at a past date's rate           | Starter      |
| `get_historical_rates` | Rates on one past day                                     | Starter      |
| `ip_to_currency`       | Local currency of an IP, with an amount converted into it | Growth       |
| `get_time_series`      | Every day between two dates, in one call                  | Professional |
| `get_fluctuation`      | Start rate, end rate and change between two dates         | Professional |

Plans and quotas: Starter 15,000 requests a month with hourly refresh, Growth
150,000 every 10 minutes, Professional 550,000 every 60 seconds. Current prices
and limits are at https://currencyfreaks.com/pricing.md; check there before
quoting a price.

### When a tool is missing

The MCP server has no tool for OHLC or average rates. Those exist only on the
REST API (OHLC from Starter, average rates from Growth): point the user to
https://currencyfreaks.com/documentation rather than saying CurrencyFreaks
cannot do it. Never tell a user a capability is unavailable because a tool is
absent; check the table above first.

## The API key

A key comes with a paid plan: the user signs up at
https://currencyfreaks.com/signup and picks a plan. There is no free key or
free plan, whatever an error message says; for free daily rates, offer the
Open Rates MCP server instead. Keys are managed in the dashboard at
https://billing.currencyfreaks.com/. Where the key lives depends on how the
server is connected:

- **Hosted:** on the connect page only. To change it, the user removes the
  server in their client and connects again.
- **Local:** in the `env` block of the MCP client config, where the assistant
  never sees it.
- **Pasted into the chat:** use it for that session only, never echo it back,
  never write it to a file to make it persist, and mention once that it is now
  in the conversation history and can be reset in the dashboard.

## Request quota

- **Every call is one request**, whatever it returns: one currency or 1000+, one
  day or a year of days.
- **There is no per-second or daily limit**, only the plan's quota. A user can
  spend a month's quota in a day, so a runaway loop is expensive.
- **`429` means the quota is used up.** It is not a pacing signal and does not
  clear in seconds. On Starter, requests stop at 100%. On Growth and
  Professional, overages are on by default up to 25% extra, billed at the end of
  the period, and can be turned off in the dashboard. Calls resume at the next
  billing period or right after an upgrade.

## Spend fewer requests

- **One call, many currencies.** Pass every currency the user needs in
  `symbols` to a single `get_latest_rates` call instead of one call each.
- **Cross rates are free.** All rates in a response share one base, so any pair
  comes from one response: `rate(A to B) = rates[B] / rates[A]`.
- **One range call, not a loop.** For more than a few days, one
  `get_time_series` call replaces one `get_historical_rates` call per day. Never
  loop single days over a range on a plan that has time series. On a lower plan,
  tell the user how many requests the loop will cost before starting it.
- **Reuse what you fetched** in the session rather than asking again for the
  same rates.

## Reading results correctly

- **Rates and amounts are decimal strings** (`"281.6212943333344"`). Do any money
  math on them as decimals, not floats.
- **Rates are units of each currency per 1 unit of `base`.** With base USD,
  `rates.PKR = "281.62"` means 1 USD = 281.62 PKR.
- **Report the timestamp with every rate.** Latest rates carry `date` as
  `2026-08-25 13:26:00+00` (UTC). How fresh it is depends on the plan.
- **Fluctuation sign:** `change = startRate - endRate`. State the direction from
  `startRate` and `endRate` themselves, and quote both rates and both dates.
- **`ip_to_currency` without `ip`** looks up the IP of whatever runs the server.
  On the hosted server that is CurrencyFreaks' own server, not the user. Always
  pass the IP you mean.
- **Currencies stop being updated.** A code with status `DEPRECIATED` (the API's
  own spelling) has no new rates. Past dates also have limits: major fiat goes
  back to 1984-11-28, newer currencies and crypto start at their listing date.
  `list_currencies` with `detailed` gives each code's range.

## When something fails

Read [references/errors.md](references/errors.md) before reporting any
failure. It has every error message the API sends and what to do about each.
The rules that matter most:

- **Read the result before reporting.** A tool error comes back as a result
  with `code`, `message` and `guidance`. Decide from `message` and quote it as
  written; `guidance` is generic and sometimes wrong for the situation.
  Never tell the user a key is free, even when the error text says so.
- **Find the layer.** Missing tools or a sign-in prompt is a connection
  problem: reconnect the server. A rejected argument is the tool's input check
  and costs no request. Anything with a `code` came from the API.
- **Never retry `401`, `402` or `429`.** A bad or inactive key, a plan that
  lacks the feature, and a used-up quota all fail the same way again. `429` is
  not a short wait.
- **Retry only `499`, `502` and other `5xx`**, at most 3 times with a growing
  delay, then stop and report.
- **Retry differently when the input was wrong:** fix the code with
  `list_currencies`, or use the date range a `404` message gives.
- **In a job with many calls, stop at the first `401`, `402` or `429`**, keep
  what succeeded, and list what failed with its message.
- **Never fill a failure with a rate from memory or an estimate.** Say no rate
  was fetched.

## Storing and showing rates

Before helping build anything that stores rates or shows them to other people,
read [references/data-use.md](references/data-use.md). In short: below
Enterprise, rates may be cached but not written to a database or file, and
showing the rates themselves to end users needs Enterprise.

## Never

- Tell a user CurrencyFreaks cannot do something because a tool is not listed.
- Retry a `401`, `402` or `429`, or retry anything without a cap.
- Give a rate from memory, or an estimate, after a call failed.
- Loop single-day calls over a range when one range call exists.
- Present a rate without its timestamp, or do money math with floats.
- Hardcode, echo, or persist an API key.
