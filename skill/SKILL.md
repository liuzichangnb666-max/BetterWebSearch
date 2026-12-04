# better-web-search

Free, keyless web search for the agent, via a local BetterWebSearch-MCP
server (DuckDuckGo by default). Use it when the job needs web search with
ranked, deduplicated results and cited passages, especially finding free
assets (CC0 textures, models, sounds) or doing a multi-query deep dive.

## When to use it

- Finding free game/dev assets: CC0 textures, 3D models, sound samples.
  `web_search` with the asset type + "CC0"/"free" in the query.
- Bulk or parallel research: `web_research` rewrites one question into
  several queries, searches them in parallel and returns a synthesized
  answer with citations.
- Site-scoped search: `web_find` (e.g. only texturecan.com).
- News on a topic: `web_news` — but note the keyless limitation below.

## When NOT to use it

- Ordinary lookups (facts, docs, prices, news, weather, stocks): use the
  built-in `browser.search` with the matching vertical instead.
- Reading a page's content: use `browser.open` — the MCP server's
  `web_extract` cannot fetch pages from this VM (see Known limits).
- Anything needing a publication date: the keyless path has no dates.

## How to call it

```bash
# list tools (verifies the server starts)
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py list-tools

# search (max_results 1-20, default 10)
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool \
  --name web_search --arguments '{"query":"CC0 shipping container texture","max_results":5}'

# deep research (depth quick|deep, default deep)
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool \
  --name web_research --arguments '{"question":"...","depth":"quick"}'

# site-scoped search
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool \
  --name web_find --arguments '{"query":"container texture","site":"texturecan.com"}'
```

Each invocation spawns a fresh server process; a call takes a few seconds
plus search time. Arguments can also come from a JSON file via
`--arguments-file <path>`. Only these tools are allowed:
`web_search`, `web_research`, `deep_search` (alias), `web_extract`,
`web_find`, `web_news`.

## Known limits (verified 2026-11-23)

- **DuckDuckGo rate-limits this VM's shared egress IP.** Sometimes a
  search returns `Top 0 results` with the warning `duckduckgo refused
  the request: rate limited (HTTP 202 challenge page)`. Wait ~60 s and
  retry — retries usually succeed. If it keeps failing, fall back to
  `browser.search`.
- **web_extract does not work from this VM.** The sandbox DNS resolves
  every external hostname to 198.18.24.x (CGNAT), and the server's SSRF
  guard refuses any such address. There is no env switch for the guard.
  Use `browser.open` to read pages instead.
- **No publication dates on the keyless path.** `web_news` returns
  `recency_verified: false`; do not describe results as recent. Dates
  need a Brave or Tavily API key (not configured; Brave needs a card).
- **Cache persists in SQLite** at `~/.cache/better-web-search-mcp/cache.db`
  (the better-sqlite3 binding was built locally, see the connector doc).
  Domain profiles and API patterns are remembered between calls.
- **Browser tier is disabled** (`BETTER_WEB_SEARCH_DISABLE_BROWSER=true`
  in the client). Set `BWS_ENABLE_BROWSER=1` to allow the Playwright
  fallback — it needs Playwright + a browser binary, not installed.

## Available connectors

- [BetterWebSearch (local MCP, keyless)](../../custom-connectors/custom.better-web-search/CONNECTOR.md)
