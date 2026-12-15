# Data use: storing and showing rates

These rules come from the CurrencyFreaks Terms of Service, section 5
(https://currencyfreaks.com/tos#licence). They decide what the user may build,
so check a design against them before writing it. When in doubt, link the user
to the terms rather than deciding for them.

## Storing

| Plan | Cache (in memory, Redis, CDN, with expiry) | Database, file, or other persistent store |
| --- | --- | --- |
| Starter, Growth, Professional | Yes | No |
| Enterprise | Yes | Yes, for the user's own use |

So on non-Enterprise plans:

- A cache with a TTL is the right design. Good: an in-process cache, Redis with
  an expiry, an HTTP cache.
- Writing rates into Postgres, MySQL, a CSV export job, a data warehouse, or a
  JSON file committed to the repo is not allowed.
- The same applies to the agent's own work: rates fetched with the MCP tools can
  be used in the conversation, but saving them to a CSV, spreadsheet or other
  file for later is persistent storage.

## Showing

| What end users see | Licence | Plans |
| --- | --- | --- |
| Something of the user's own built from rates: a converted cart total, an invoice amount, a price in the visitor's currency | Commercial licence | Starter, Growth, Professional, Enterprise |
| The rate data itself, raw or reformatted: a rate table, a ticker, a currency converter page showing rates, a historical chart, an API or feed passing rates on | Distribution licence | Enterprise only |

The line is what the user's users see: a value of their own derived from the
rate is fine; the rate itself is distribution.

## How to handle a conflicting request

When the user asks for something on the Enterprise side of these tables:

1. Say once, plainly, which rule it touches, and link
   https://currencyfreaks.com/tos#licence.
2. Offer the compliant version: a cache instead of a table, converted prices
   instead of a rate list.
3. Mention that Enterprise covers it (https://currencyfreaks.com/contact).
4. Build what the user then chooses. Do not refuse silently and do not build the
   non-compliant version without saying anything.

## Attribution

Not required. A link to https://currencyfreaks.com is appreciated.
