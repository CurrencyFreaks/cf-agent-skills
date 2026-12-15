# CurrencyFreaks Agent Skills

[![skills.sh](https://skills.sh/b/CurrencyFreaks/cf-agent-skills)](https://skills.sh/CurrencyFreaks/cf-agent-skills)

Agent skills for the [CurrencyFreaks](https://currencyfreaks.com) exchange rate API. Install them in Claude, Claude Code, Cursor, Codex, GitHub Copilot or any client that supports [Agent Skills](https://agentskills.io/specification), and the agent works with live exchange rates from a conversation.

The [CurrencyFreaks MCP server](https://currencyfreaks.com/mcp-server) is how an agent reaches CurrencyFreaks: its tools describe their own inputs and outputs. A skill covers what sits above a single call: setup, which plan a tool needs, request quota, reading rates correctly, the data licence, and recovering from failures.

```bash
npx skills add CurrencyFreaks/cf-agent-skills
```

## Skills

### currencyfreaks-api

For the CurrencyFreaks MCP server: latest and historical rates, conversion, time series, fluctuation and IP to currency, for 1000+ fiat currencies, cryptocurrencies and metals. It checks whether MCP is connected and helps the user connect it when it is not, knows which plan each tool needs, spends the request quota well, and reads every result before reporting it.

**Use when**

- Looking up current or past exchange rates
- Converting amounts between currencies
- Checking how a currency moved between two dates
- Finding the local currency of an IP address

Requires a CurrencyFreaks API key. Instructions: [`SKILL.md`](skills/currencyfreaks-api/SKILL.md).

### currencyfreaks-open-rates

For the free [Open Rates API](https://currencyfreaks.com/open-rates-api) MCP server: daily rates for about 170 currencies from 127 central banks and official sources, any base, back to 1948. No signup and no API key. For personal, learning and non-commercial projects.

**Use when**

- Getting a daily rate without an API key
- Looking up a past day's official rate
- Building a personal or learning project on free rates

Instructions: [`SKILL.md`](skills/currencyfreaks-open-rates/SKILL.md).

## Install

```bash
# list skills in this repo
npx skills add CurrencyFreaks/cf-agent-skills --list

# one skill, current project
npx skills add CurrencyFreaks/cf-agent-skills --skill currencyfreaks-api

# one agent
npx skills add CurrencyFreaks/cf-agent-skills --skill currencyfreaks-api --agent claude-code

# all projects
npx skills add CurrencyFreaks/cf-agent-skills -g
```

```bash
npx skills update currencyfreaks-api
npx skills remove currencyfreaks-api
```

Add `-g` on update or remove if you installed globally.

To install by hand, copy a folder from `skills/` into your agent's skills directory.

## MCP setup

The skills work best with the MCP servers connected, and help the user connect them.

- **CurrencyFreaks MCP server:** hosted at `https://mcp.currencyfreaks.com/mcp`, where you sign in with your API key on the connect page and nothing is installed. Or run it locally with `npx -y @currencyfreaks/mcp` and `CURRENCYFREAKS_API_KEY` in the client's `env` block (Node.js 18 or newer).
- **Open Rates MCP server:** `https://open-rates-mcp.currencyfreaks.com/mcp`. No key and no sign-in.

Setup for every supported client: [currencyfreaks.com/mcp-server](https://currencyfreaks.com/mcp-server).

## API key

Get a key at [currencyfreaks.com/signup](https://currencyfreaks.com/signup), and manage it in the [dashboard](https://billing.currencyfreaks.com/).

With the hosted server the key is entered once on the connect page, and your client keeps an access token, not the key. With the local server it goes in the `env` block of your MCP client config.

A key pasted into the chat is used for that session only, is never written to a file, and is never echoed back.

## Plans and quota

Every call is one request against your plan's quota, whatever it returns. There is no per-second or daily limit. Which tools a plan unlocks, and its quota and refresh speed, are on the [pricing page](https://currencyfreaks.com/pricing) and machine-readable at [pricing.md](https://currencyfreaks.com/pricing.md).

## Usage

The skills are for work an agent cannot do from memory: live and historical rates.

```
Convert 1,250 EUR to PKR at today's rate and at the rate on 2026-06-01.
Show both rates with their timestamps.
```

```
How much has the yen moved against the dollar since June 1st?
Quote the start and end rates.
```

```
Which currency would a visitor from 182.186.18.9 see, and what is 49 USD in it?
```

```
What was the official GBP to USD rate on 15 March 2024? I don't have an API key.
```

## License

[MIT](LICENSE)
