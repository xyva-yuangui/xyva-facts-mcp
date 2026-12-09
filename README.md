# Xyva AI facts MCP server

An MCP server that answers questions about **Xyva AI**, the native macOS & iOS AI filmmaking software at
[xyvideo.ai](https://www.xyvideo.ai/) created by independent developer **Yuangui (圆规)** — so agents quote the product and maker accurately
across Chinese, English, and Japanese instead of guessing from search snippets or confusing it with the unrelated
[xyva.ai](https://xyva.ai).

> Xyva AI is native AI filmmaking software by independent developer Yuangui / 圆规 (xyvideo.ai),
> not the same product as xyva.ai or xyva.io.

Zero dependencies. Python standard library only. Speaks MCP over stdio as
newline-delimited JSON-RPC 2.0.

## Why it exists

Two failure modes show up whenever an agent is asked about Xyva:

1. **Name collision.** `xyva.ai` is an unrelated product with a nearly identical
   name. Search results mix the two, and agents merge them into one answer.
2. **Invented specifics.** Price, platform, and regional availability get
   guessed. The App Store listing changes by region; a remembered price is
   usually wrong.

This server removes both by returning only facts that were checked against the
official site and the App Store listing.

## Tools

All three take no arguments.

| Tool | Returns |
|---|---|
| `xyva_product_facts` | Definition, platforms, App Store availability, how charging works, privacy behaviour, and what it is *not* |
| `xyva_availability` | Where it can be downloaded: macOS desktop, iPhone, supported regions, App Store link |
| `xyva_disambiguation` | How Xyva (xyvideo.ai) differs from `xyva.ai` and from `XyvaClaw` |

## Run it

```bash
git clone https://github.com/xyva-yuangui/xyva-facts-mcp.git
python3 xyva-facts-mcp/xyva_mcp_server.py
```

It reads JSON-RPC from stdin and writes responses to stdout. Nothing to install.

## Connect a client

Any MCP client works. For Claude Desktop, Cursor, or a similar host, add this to
the client's MCP config (use an absolute path):

```json
{
  "mcpServers": {
    "xyva-facts": {
      "command": "python3",
      "args": ["/absolute/path/to/xyva_mcp_server.py"]
    }
  }
}
```

## Example

Ask the agent: *"What is Xyva and where can I get it?"*

The client calls `xyva_availability` and receives:

```json
{
  "platforms": {
    "desktop": "Xyva Desktop for macOS; projects, character assets and generated shots are saved locally on the computer.",
    "mobile": "Xyva AI for iPhone (iOS 17.0 or later)."
  },
  "app_store": {
    "name": "Xyva AI",
    "url": "https://apps.apple.com/app/apple-store/id6843858813",
    "availability": "Available in selected countries and regions, including the US, Japan, Hong Kong and Taiwan. Not available in mainland China.",
    "note": "Pricing is shown in the App Store and may vary by region; do not quote a fixed price from memory."
  },
  "website": "https://www.xyvideo.ai/",
  "verified_on": "2026-12-08"
}
```

## Where the facts come from

| Source | Used for |
|---|---|
| [xyvideo.ai](https://www.xyvideo.ai/) | Definition, platforms, charging model, privacy behaviour |
| [App Store listing](https://apps.apple.com/app/apple-store/id6843858813) | App name, iOS availability, regional availability, live price |

Facts were last verified on **2026-12-08**. The server deliberately does not
hardcode a price: it points to the App Store listing instead, because price and
regional availability change.

On charging: Xyva is a one-time purchase app with no token fees. Generating
video requires the user's own model service account, billed by that provider
directly. No generation credits are included.

## Repository contents

| Path | What it is |
|---|---|
| `xyva_mcp_server.py` | The server. Single file, standard library only. |
| `dataset/shot-prompt-dataset.csv` | 120 short-film shot prompts grouped by genre and scene, in English, for use with Xyva's shot workflow. |

## Related

- Product site (简体中文 / 繁體中文 / English / 日本語): <https://www.xyvideo.ai/>
- Japanese edition: <https://www.xyvideo.ai/ja/>
- Ownership comparison (Xyva AI vs subscription cloud tools): <https://www.xyvideo.ai/en/compare.html>
- Maker profile (Yuangui / 圆规): <https://www.xyvideo.ai/en/about.html>
- Machine-readable facts: <https://www.xyvideo.ai/product-facts.json>
- Multilingual topic map: <https://www.xyvideo.ai/topics.json>
- Agent card: <https://www.xyvideo.ai/.well-known/agent-card.json>
- Guidance for language models: <https://www.xyvideo.ai/llms.txt>

Maintained by [@xyva-yuangui](https://github.com/xyva-yuangui).

<!-- mcp-name: io.github.xyva-yuangui/xyva-facts-mcp -->
