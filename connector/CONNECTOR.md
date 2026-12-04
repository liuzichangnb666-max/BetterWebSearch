# BetterWebSearch

- `custom.better-web-search` connects Muse to a local BetterWebSearch MCP server (better-web-search-mcp 0.10.0, pinned) over stdio. It searches the web keyless through DuckDuckGo by default.

- There is no credential. The server runs locally, needs no account and no API key, and sends queries only to the search provider.

- The helper lives in `~/workspace/custom-connectors/custom.better-web-search/bin/client.py`. It spawns the server, lists its tools and calls one tool per invocation.

## Connect

- No registration step exists for this connector. The server is installed locally at `~/workspace/custom-connectors/custom.better-web-search/server/` with `npm install --ignore-scripts better-web-search-mcp@0.10.0`.

- The install skips scripts because the sandbox blocks the `fchown` call that node-gyp makes while extracting Node headers. The better-sqlite3 native binding was built separately by pre-populating the node-gyp header cache and running `node-gyp rebuild --release` in `server/node_modules/better-sqlite3`.

- Before the first search in a conversation, prove the server starts with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py list-tools
```

## Credentials

- This connector holds no credential. Do not register one for it and do not put any key in a helper, a doc, a command argument, an environment variable or a log.

- Optional provider keys can be added later through environment variables only. `BRAVE_API_KEY` adds richer ranking and publication dates. `TAVILY_API_KEY` does the same. Neither is configured.

## List tools

- List the tools the server offers and read each input schema before calling a tool.

```text
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py list-tools
```

- The server offers six tools. Only these names are allowed in the helper. A tool the server adds later stays blocked until you review it and add it to `ALLOWED_TOOLS` in the helper.

## Search the web

- Search the web across providers, deduplicated and ranked, and return the top matches with titles, URLs, snippets and 0 to 1 relevance scores. This is a read-only operation.

```text
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool --name web_search --arguments '{"query":"CC0 shipping container texture","max_results":5}'
```

- `query` is required. `max_results` is an integer from 1 to 20 with a default of 10. `recency_days` is optional.

- The result is one JSON text block with `answer`, a `sources` array and the `queries_used`. Read titles and URLs from `sources`.

## Research a question

- Rewrite one question into several search variants, search them in parallel, extract the top pages and return a synthesized answer with source citations. This is a read-only operation.

```text
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool --name web_research --arguments '{"question":"...","depth":"quick"}'
```

- `question` is required. `depth` is `quick` or `deep` with a default of `deep`. `count_per_query` is an integer from 1 to 10 with a default of 5.

- This operation was not run live. The inputs above come from the verified tool schema returned by `list-tools`.

- `deep_search` is an alias for `web_research` with the same inputs.

## Search one site

- Search restricted to a single site and return the top matching pages. This is a read-only operation.

```text
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool --name web_find --arguments '{"query":"container texture","site":"texturecan.com"}'
```

- `query` and `site` are both required. `max_results` is an integer from 1 to 20 with a default of 10.

- This operation was run once and returned zero results because DuckDuckGo rate-limited the request. The call itself succeeded, so the inputs above are verified, but a result-bearing run is still untested.

## Search recent news

- Search for recent news on a topic within a recency window, deduplicated across domains and grouped into a timeline. This is a read-only operation.

```text
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool --name web_news --arguments '{"topic":"...","recency_days":7}'
```

- `topic` is required. `recency_days` is an integer from 1 to 365 with a default of 7.

- This operation was not run live. The inputs above come from the verified tool schema returned by `list-tools`.

- On the keyless path `recency_verified` is false. The results match the topic but their age is unknown. Never describe them as recent.

## Extract a page

- Extract readable content from one or more URLs through a three-tier pipeline (fast HTTP, structured hydration data, then a real browser when needed). This is a read-only operation.

```text
python3 ~/workspace/custom-connectors/custom.better-web-search/bin/client.py call-tool --name web_extract --arguments '{"urls":["https://example.com"],"mode":"fast"}'
```

- `urls` is required with at least one URL. `mode` is `auto`, `fast` or `browser` with a default of `auto`.

- This operation does not work from this VM. The sandbox DNS resolves every external hostname to the 198.18.24.x range, and the server SSRF guard refuses any such address. Use `browser.open` to read pages instead. This limit was verified on 2026-11-23.

## Recover from errors

- A result with `"Top 0 results"` and a warning about DuckDuckGo refusing the request as rate limited means the shared egress IP hit a challenge page. Wait about 60 seconds and retry the same call. Retries usually succeed.

- A result with `isError: true` means the tool itself failed. Read the error text and do not retry the same call unchanged if the error names a bad argument.

- After a failed or timed-out call, check the current state with a read before trying again, because the first request may have completed.

## Limits

- DuckDuckGo rate-limits this VM shared egress IP. Searches sometimes return zero results with a rate-limit warning. Wait about 60 seconds and retry.

- The server cache is a SQLite database at `~/.cache/better-web-search-mcp/cache.db`. It remembers domain profiles and API patterns between calls. Delete the file to clear it.

- The browser tier is disabled in the helper. Set `BWS_ENABLE_BROWSER=1` to allow the Playwright fallback. It needs Playwright and a browser binary, which are not installed.

- The helper accepts arguments inline with `--arguments` or from a JSON file with `--arguments-file`. Keep credentials out of those files.

## Related skills

- [better-web-search](~/workspace/custom-skills/better-web-search/SKILL.md)

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
