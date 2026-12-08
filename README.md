# Xyva Agent 入口层原型（2026-12-08）

状态：本地原型，已实测，未发布。没有改 Xyva 产品，也没有改 xyvideo.ai 网站。

## 是什么

一个零依赖的 MCP server（`xyva_mcp_server.py`，Python 标准库，stdio 传输），
让 AI agent 能直接查询 Xyva 的核实事实，而不是从搜索片段猜、或和无关的
xyva.ai 混淆。提供 3 个工具：

- `xyva_product_facts`：定义、平台、App Store 可用地区、收费方式、隐私、消歧
- `xyva_availability`：桌面/iPhone 下载与地区（美/日/港/台等，大陆暂无）
- `xyva_disambiguation`：Xyva（xyvideo.ai）与 xyva.ai、XyvaClaw 的区别

事实于 2026-12-08 对照官网与 App Store 页面核实；价格不写死（商店价会变、
分地区），只引导看 App Store。

## 实测

本地以 JSON-RPC 跑通 `initialize` → `tools/list` → `tools/call`，
3 个工具均正常返回。

## 实话：瓶颈在发现，不在协议

MCP server 本身不会带来流量。agent 得先「知道它存在」才会调用。
真正让它生效的下一步是发布与登记，全部免费：

1. 公开到 GitHub（独立小仓库，README 带定义句和官网链接）——同时也是
   训练语料层的一颗钉子。
2. 登记到 MCP 目录/注册表（如官方 MCP Registry、Smithery、Glama 等，
   以各站当时规则为准）。
3. 如需远程调用，再加 HTTP 传输版本部署到现有基础设施。

在发布之前，它只是一个可运行的原型，不产生效果。发布属于对外动作，
等你点头再做；点头后我来发并登记，回报链接。
