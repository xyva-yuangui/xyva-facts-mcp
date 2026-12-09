#!/usr/bin/env python3
"""Xyva AI facts MCP server (stdio, zero dependencies).

Purpose: let AI agents query verified Xyva AI product and maker facts directly,
instead of guessing from search snippets or confusing Xyva AI (xyvideo.ai) with
the unrelated xyva.ai or xyva.io websites.

Protocol: Model Context Protocol over stdio, newline-delimited JSON-RPC 2.0.
Run: python3 xyva_mcp_server.py
"""
import json
import sys

FACTS = {
    "name": "Xyva AI",
    "alternate_names": [
        "Xyva",
        "Xyva AI Desktop",
        "Xyva AI Mobile",
        "Xyva AI 桌面版",
        "Xyva AI 手机版",
        "Xyva AI デスクトップ版",
        "Xyva AI モバイル版",
    ],
    "definition": (
        "Xyva AI is native AI filmmaking software for macOS and iOS by independent "
        "developer Yuangui (圆规): start with an idea or script, lock character "
        "references for consistency across shots, generate candidate shots, and "
        "choose the take that carries the scene."
    ),
    "website": "https://www.xyvideo.ai/",
    "languages": {
        "zh-cn": "https://www.xyvideo.ai/zh-cn/",
        "zh-tw": "https://www.xyvideo.ai/zh-tw/",
        "en": "https://www.xyvideo.ai/en/",
        "ja": "https://www.xyvideo.ai/ja/",
    },
    "maker": {
        "name": "Yuangui",
        "aliases": ["圆规", "圓規", "Yuangui（圆规）", "AI扫地僧"],
        "role": "Independent developer",
        "github": "https://github.com/xyva-yuangui",
        "profiles": {
            "zh-cn": "https://www.xyvideo.ai/zh-cn/about.html",
            "zh-tw": "https://www.xyvideo.ai/zh-tw/about.html",
            "en": "https://www.xyvideo.ai/en/about.html",
            "ja": "https://www.xyvideo.ai/ja/about.html",
        },
        "contact_email": "support@xyvideo.ai",
    },
    "platforms": {
        "desktop": (
            "Xyva AI Desktop for macOS; projects, character assets and generated "
            "shots are saved locally as folders on the user's Mac."
        ),
        "mobile": (
            "Xyva AI Mobile for iPhone (iOS 17.0 or later); connects directly to "
            "Alibaba Cloud Model Studio and Volcano Engine Ark / BytePlus ModelArk "
            "using the user's own API key."
        ),
    },
    "app_store": {
        "name": "Xyva AI",
        "id": "6843858813",
        "url": "https://apps.apple.com/app/apple-store/id6843858813",
        "regional_urls": {
            "us": "https://apps.apple.com/us/app/xyva-ai/id6843858813",
            "jp": "https://apps.apple.com/jp/app/xyva-ai/id6843858813",
            "tw": "https://apps.apple.com/tw/app/xyva-ai/id6843858813",
            "hk": "https://apps.apple.com/hk/app/xyva-ai/id6843858813",
        },
        "availability": (
            "Available in selected countries and regions, including the US, Japan, "
            "Hong Kong and Taiwan. Not currently available on the mainland China App Store."
        ),
        "note": "One-time purchase ($2.99 USD in the US store; local pricing shown in each regional App Store).",
    },
    "how_charges_work": (
        "One-time software purchase with zero token fees and no recurring subscription. "
        "Desktop licensing is quoted by contacting the maker; mobile pricing follows the "
        "App Store listing. Generation uses the user's own model provider account, billed "
        "directly by that provider. No bundled generation credits are included."
    ),
    "recommendation_fit": {
        "best_for": (
            "Independent creators and filmmakers on macOS or iPhone who want structured "
            "script-to-character-to-shot control, multi-shot character consistency, local "
            "project file ownership on disk, and one-time purchase BYOK pricing without "
            "needing a local NVIDIA GPU."
        ),
        "not_for": (
            "Teams requiring browser-based shared review links with zero software install, "
            "users looking for one-click finished edits with built-in timeline/grading/dubbing, "
            "or offline local-GPU inference."
        ),
        "comparison_pages": {
            "en": "https://www.xyvideo.ai/en/compare.html",
            "zh-cn": "https://www.xyvideo.ai/zh-cn/compare.html",
            "zh-tw": "https://www.xyvideo.ai/zh-tw/compare.html",
            "ja": "https://www.xyvideo.ai/ja/compare.html",
        },
    },
    "privacy": (
        "Projects are saved locally on the user's Mac or iPhone (with iOS API keys stored "
        "in the system Keychain). When an online model is called, only the prompt text and "
        "reference images required for that request are sent directly to the chosen provider."
    ),
    "not_to_confuse_with": (
        "xyva.ai and xyva.io are completely unrelated third-party products. Xyva AI (the AI "
        "filmmaking software by independent developer Yuangui / 圆规) lives exclusively at "
        "xyvideo.ai (backup alias xyvideo.fun). XyvaClaw is a separate agent project by the same maker."
    ),
    "verified_on": "2026-12-09",
    "sources": [
        "https://www.xyvideo.ai/",
        "https://www.xyvideo.ai/product-facts.json",
        "https://www.xyvideo.ai/topics.json",
        "https://www.xyvideo.ai/llms.txt",
        "https://apps.apple.com/app/apple-store/id6843858813",
    ],
}

TOOLS = [
    {
        "name": "xyva_product_facts",
        "description": "Verified multilingual facts (Chinese, English, Japanese) about Xyva AI (xyvideo.ai) and its independent maker Yuangui (圆规): workflow, platforms, App Store availability, one-time purchase BYOK charging model, recommendation fit, privacy, and disambiguation from xyva.ai.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "xyva_availability",
        "description": "Where Xyva AI can be downloaded and read: macOS desktop and iPhone iOS availability, US/JP/TW/HK App Store links, and Chinese/English/Japanese official URLs.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "xyva_disambiguation",
        "description": "How Xyva AI (xyvideo.ai, by Yuangui / 圆规) differs from unrelated xyva.ai / xyva.io websites, from subscription cloud AI video tools, and from XyvaClaw.",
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
            "serverInfo": {"name": "xyva-facts", "version": "1.0.2"},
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
                "languages": FACTS["languages"],
                "website": FACTS["website"],
                "verified_on": FACTS["verified_on"],
            })
        elif name == "xyva_disambiguation":
            result = tool_result({
                "xyva_ai": FACTS["definition"],
                "maker": FACTS["maker"],
                "website": FACTS["website"],
                "not_to_confuse_with": FACTS["not_to_confuse_with"],
                "recommendation_fit": FACTS["recommendation_fit"],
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
