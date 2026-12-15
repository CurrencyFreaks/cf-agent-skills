#!/usr/bin/env python3
"""Fetch daily rates from the CurrencyFreaks Open Rates API (free, no API key).

Usage:
  python3 open_rates.py [--base CODE] [--date YYYY-MM-DD] [--symbols A,B,...]
                        [--convert AMOUNT FROM TO]

Examples:
  python3 open_rates.py
  python3 open_rates.py --base EUR --symbols USD,GBP
  python3 open_rates.py --date 2008-09-15 --base GBP --symbols USD
  python3 open_rates.py --convert 250 USD INR

--symbols filters the output locally; the API always returns every currency.
--convert prints the converted amount computed with Decimal math.
The returned date can be earlier than --date when that day has no rates: the
script prints a note to stderr when it is.

Exit codes: 0 success, 1 API error, 2 usage error, 3 network error.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal

URL = "https://open-rates.currencyfreaks.com/rates"
RETRY_DELAYS = (1, 2, 4)


def fetch(base, date):
    params = {k: v for k, v in (("base", base), ("date", date)) if v}
    url = URL + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"User-Agent": "currencyfreaks-agent-skill/1.0"})
    for attempt in range(len(RETRY_DELAYS) + 1):
        try:
            with urllib.request.urlopen(req, timeout=10) as res:
                return json.loads(res.read().decode("utf-8"), parse_float=Decimal)
        except urllib.error.HTTPError as err:
            if err.code < 500 or attempt == len(RETRY_DELAYS):
                try:
                    message = json.loads(err.read()).get("message", err.reason)
                except ValueError:
                    message = err.reason
                print(f"HTTP {err.code}: {message}", file=sys.stderr)
                sys.exit(1)
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt == len(RETRY_DELAYS):
                print(f"Network error: {getattr(err, 'reason', err)}", file=sys.stderr)
                sys.exit(3)
        time.sleep(RETRY_DELAYS[attempt])


def main():
    p = argparse.ArgumentParser(description="CurrencyFreaks Open Rates API")
    p.add_argument("--base")
    p.add_argument("--date")
    p.add_argument("--symbols")
    p.add_argument("--convert", nargs=3, metavar=("AMOUNT", "FROM", "TO"))
    a = p.parse_args()

    if a.date and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.date):
        p.error("--date must be YYYY-MM-DD")

    data = fetch(a.base, a.date)
    if a.date and data.get("date") != a.date:
        print(f"Note: no rates published on {a.date}; returned the closest earlier day, {data.get('date')}.",
              file=sys.stderr)

    rates = data["rates"]
    rates.setdefault(data["base"].upper(), Decimal(1))  # the base is not listed in its own rates
    if a.convert:
        amount, src, dst = Decimal(a.convert[0]), a.convert[1].upper(), a.convert[2].upper()
        missing = [c for c in (src, dst) if c not in rates]
        if missing:
            print(f"No rate for {', '.join(missing)} on {data['date']}.", file=sys.stderr)
            sys.exit(1)
        result = amount * rates[dst] / rates[src]
        print(json.dumps({"date": data["date"], "from": src, "to": dst, "amount": str(amount),
                          "rate": str(rates[dst] / rates[src]), "result": str(result)}, indent=2))
        return

    if a.symbols:
        wanted = [s.strip().upper() for s in a.symbols.split(",") if s.strip()]
        missing = [s for s in wanted if s not in rates]
        if missing:
            print(f"Not in this day's rates: {', '.join(missing)}", file=sys.stderr)
        data["rates"] = {s: rates[s] for s in wanted if s in rates}

    print(json.dumps(data, indent=2, default=str))


if __name__ == "__main__":
    main()
