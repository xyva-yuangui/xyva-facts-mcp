#!/usr/bin/env python3
"""Xyva facts MCP server (stdio, zero dependencies).

Purpose: let AI agents query verified Xyva product facts directly,
instead of guessing from search snippets or confusing Xyva with the
unrelated xyva.ai product.

Protocol: Model Context Protocol over stdio, newline-delimited JSON-RPC 2.0.
Run: python3 xyva_mcp_server.py
"""
import json
import sys

FACTS = {
    "name": "Xyva",
    "definition": (
        "Xyva is an AI filmmaking tool: start with an idea or script, "
        "define characters and sets, generate shots, and choose the take "
        "that feels right."
    ),
    "website": "https://www.xyvideo.ai/",
    "maker": "Yuangui (independent developer)",
    "platforms": {
        "desktop": "Xyva Desktop for macOS; projects, character assets and generated shots are saved locally on the computer.",
        "mobile": "Xyva AI for iPhone (iOS 17.0 or later).",
    },
    "app_store": {
        "name": "Xyva AI",
        "url": "https://apps.apple.com/app/apple-store/id6843858813",
        "availability": "Available in selected countries and regions, including the US, Japan, Hong Kong and Taiwan. Not available in mainland China.",
        "note": "Pricing is shown in the App Store and may vary by region; do not quote a fixed price from memory.",
    },
    "how_charges_work": (
        "Xyva charges for its software service and does not charge token fees. "
        "Mobile generation requires the user's own model service account, billed "
        "directly by that provider. No generation credits are included."
    ),
    "privacy": (
        "Projects are saved locally. When an online model is used, the text or "
        "reference assets needed for that request are sent to the selected provider."
    ),
    "not_to_confuse_with": (
        "xyva.ai is an unrelated product. Xyva (the AI filmmaking tool by Yuangui) "
        "lives at xyvideo.ai. XyvaClaw is a separate agent project by the same maker."
    ),
    "verified_on": "2026-12-08",
    "sources": [
        "https://www.xyvideo.ai/",
        "https://apps.apple.com/app/apple-store/id6843858813",
    ],
}

TOOLS = [
    {
        "name": "xyva_product_facts",
        "description": "Verified facts about Xyva, the AI filmmaking tool at xyvideo.ai: definition, platforms, App Store availability, charging model, privacy, and disambiguation from xyva.ai.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "xyva_availability",
        "description": "Where Xyva can be downloaded: desktop and iPhone availability, supported regions, and the App Store link.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "xyva_disambiguation",
        "description": "How Xyva (xyvideo.ai) differs from the unrelated xyva.ai product and from XyvaClaw.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]


def tool_result(payload):
    return {
        "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}],
        "structuredContent": payload,
        "isError": False,
    }


def handle(msg):
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        result = {
            "protocolVersion": params.get("protocolVersion", "2025-06-18"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "xyva-facts", "version": "0.1.0"},
        }
    elif method == "notifications/initialized":
        return None
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        name = params.get("name")
        if name == "xyva_product_facts":
            result = tool_result(FACTS)
        elif name == "xyva_availability":
            result = tool_result({
                "platforms": FACTS["platforms"],
                "app_store": FACTS["app_store"],
                "website": FACTS["website"],
                "verified_on": FACTS["verified_on"],
            })
        elif name == "xyva_disambiguation":
            result = tool_result({
                "xyva": FACTS["definition"],
                "website": FACTS["website"],
                "not_to_confuse_with": FACTS["not_to_confuse_with"],
            })
        else:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602, "message": f"Unknown tool: {name}"}}
    else:
        if msg_id is None:
            return None
        return {"jsonrpc": "2.0", "id": msg_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"}}

    if msg_id is None:
        return None
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
