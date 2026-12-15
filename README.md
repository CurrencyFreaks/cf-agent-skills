# CurrencyFreaks Agent Skills

Agent skills for the [CurrencyFreaks](https://currencyfreaks.com) exchange rate API. Install them in Claude, Claude Code, Cursor, Codex, GitHub Copilot or any client that supports [Agent Skills](https://agentskills.io/specification), and the agent knows how to get exchange rates and build currency features the right way.

The [CurrencyFreaks MCP server](https://currencyfreaks.com/mcp-server) gives an agent tools to call. These skills give it the knowledge around those calls: which endpoint and plan a task needs, how to spend fewer requests, how to read rates without losing precision, what each error means, and what the data licence allows. They work with or without MCP.

```bash
npx skills add CurrencyFreaks/currencyfreaks-agent-skills
```

## Skills

### currencyfreaks-api

The key-based API at `api.currencyfreaks.com`: latest, historical, time series, fluctuation, OHLC and average rates, conversion and IP to currency, for 1000+ fiat currencies, cryptocurrencies and metals.

**Use when**

- Answering exchange rate questions with a CurrencyFreaks key or MCP server
- Adding currency conversion or multi-currency prices to an app
- Building rate charts, period averages or rate-change reports
- Debugging a CurrencyFreaks integration (`400`, `401`, `402`, `429`)

Requires a CurrencyFreaks API key: [sign up](https://currencyfreaks.com/signup).

### currencyfreaks-open-rates

The [Open Rates API](https://currencyfreaks.com/open-rates-api), a free currency API: daily rates for about 170 currencies from 127 central banks and official sources, any base, back to 1948. No signup and no API key. For personal, learning and non-commercial projects.

Includes `scripts/open_rates.py` (fetch, filter and convert with decimal math).

## Install

```bash
# list the skills in this repo
npx skills add CurrencyFreaks/currencyfreaks-agent-skills --list

# one skill, current project
npx skills add CurrencyFreaks/currencyfreaks-agent-skills --skill currencyfreaks-api

# one agent only
npx skills add CurrencyFreaks/currencyfreaks-agent-skills --skill currencyfreaks-api --agent claude-code

# all projects
npx skills add CurrencyFreaks/currencyfreaks-agent-skills -g
```

```bash
npx skills update currencyfreaks-api
npx skills remove currencyfreaks-api
```

To install by hand, copy a folder from `skills/` into your agent's skills directory (for Claude Code: `~/.claude/skills/` or `.claude/skills/` in a project).

## API key

The `currencyfreaks-api` skill reads `CURRENCYFREAKS_API_KEY`. Put it where the agent can use it without seeing it: the `env` block of your MCP client config, a gitignored `.env`, or your shell profile.

```bash
export CURRENCYFREAKS_API_KEY="your_key"
```

The skill never writes a key to a file and never echoes it back. If you paste a key into a chat, it is used for that session only.

## MCP server

The skills work best alongside the MCP server for questions asked in conversation:

- Hosted: `https://mcp.currencyfreaks.com/mcp`, sign in with your API key on the connect page.
- Local: `npx -y @currencyfreaks/mcp` with `CURRENCYFREAKS_API_KEY` in the client's `env` block (Node.js 18+).

Setup for every client: [currencyfreaks.com/mcp-server](https://currencyfreaks.com/mcp-server).

## Usage

```
Add multi-currency prices to our Next.js store. We're on the Starter plan.
```

```
How much has the yen moved against the dollar since June 1st?
```

```
Give me monthly average EUR/USD rates for 2026 for our accounting report.
```

```
I'm building a hobby budgeting app. Which free currency API can I use, and how?
```

## Repository layout

```
skills/
  currencyfreaks-api/
    SKILL.md                     instructions the agent loads when the skill triggers
    references/                  endpoints, plans and quota, errors, data use, integration
  currencyfreaks-open-rates/
    SKILL.md
    scripts/open_rates.py
evals/
  evals.json                     task prompts with expected behaviour
  triggers.json                  prompts that should and should not trigger each skill
```

## Contributing

Facts in the skills come from the [OpenAPI spec](https://currencyfreaks.com/openapi.json), the [pricing page](https://currencyfreaks.com/pricing) and the [Terms of Service](https://currencyfreaks.com/tos). When any of them change, update the skill in the same release and bump `metadata.version` in its `SKILL.md`. CI validates every skill against the Agent Skills specification.

## License

[MIT](LICENSE)
