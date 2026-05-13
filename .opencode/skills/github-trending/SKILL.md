---
name: github-trending
description: 当需要采集 GitHub 热门项目时使用该技能
allowed-tools:
  - Read
  - Grep
  - Glob
  - WebFetch
---

# GitHub Trending 采集技能

## 使用场景

当用户要求采集 GitHub 上 AI/LLM/Agent 相关的热门仓库时，激活此技能。
典型触发语句：

- "采集今天的 GitHub Trending"
- "帮我看看 GitHub 上最近有什么热门 AI 项目"
- "抓取 GitHub Trending 数据"

## 执行步骤

### 第一步：搜索热门仓库

使用 WebFetch 抓取 GitHub Trending 页面，获取当日热门仓库列表。

**数据源**：
- `https://github.com/trending` — 当日热门仓库总榜
- `https://github.com/trending?since=daily` — 每日热门
- 可按语言筛选：`https://github.com/trending/python?since=daily`

**辅助搜索**（补充 Trending 未覆盖的项目）：
- GitHub Search API：`https://api.github.com/search/repositories?q={关键词}+created:>{日期}&sort=stars&order=desc`
- 关键词：`AI`, `LLM`, `agent`, `RAG`, `MCP`, `agentic`, `large-language-model`

### 第二步：提取信息

从搜索结果中提取每个仓库的元数据：

| 字段 | 来源 | 说明 |
|------|------|------|
| `title` | `owner/repo` | 仓库全名 |
| `url` | `html_url` | 仓库链接 |
| `description` | `description` | 英文描述 |
| `stars` | `stargazers_count` | 总 Star 数 |
| `today_stars` | Trending 页面 | 当日 Star 增量 |
| `forks` | `forks_count` | Fork 数 |
| `language` | `language` | 主要语言 |
| `topics` | `topics` | 仓库标签 |
| `updated_at` | `pushed_at` | 最近更新时间 |

### 第三步：过滤

**纳入条件**（满足至少一项）：
- 仓库 `topics` 包含：`ai`, `llm`, `agent`, `rag`, `mcp`, `machine-learning`, `deep-learning`, `nlp`, `generative-ai`
- 仓库 `description` 包含：AI / LLM / Agent / RAG / MCP / model / inference 等关键词
- 仓库名包含上述关键词

**排除条件**（满足任一项即排除）：
- `description` 为空或缺失
- 纯 awesome-list（标题以 `awesome-` 开头且内容为链接集合）
- 课程作业、个人笔记、面试题集
- `stars` < 50（过滤低质量仓库）
- 非 fork 仓库（`fork: false`）优先，fork 仓库需说明来源

### 第四步：去重

- **精确去重**：`url` 完全相同 → 保留 Star 更高的那条
- **模糊去重**：去除标点和大小写后 `title` 相同 → 保留更新时间更近的那条
- 去重后在内存中维护已处理的 URL 列表，避免同一批次重复

### 第五步：写中文摘要

为每个通过过滤的仓库生成一句话中文摘要（30-80 字），必须包含：

1. **项目名**：一句话说清楚是什么
2. **做什么**：核心功能或技术创新点
3. **为什么值得关注**：对 AI/LLM/Agent 从业者的实际价值

**示例**：
> OpenAI Agents SDK — OpenAI 官方 Agent 开发框架，提供 Handoff 和 Guardrails 原语，
> 适合需要构建多 Agent 协作系统的团队参考。

如果仓库有 README，使用 WebFetch 获取前 500 字以提高摘要质量。
如果 WebFetch 失败，基于 `description` 和已有信息生成摘要。

### 第六步：排序取 Top 15

按以下优先级排序：

1. **主排序**：`today_stars`（当日 Star 增量）降序
2. **次排序**：`stars`（总 Star 数）降序
3. **末排序**：`updated_at`（最近更新时间）降序

取排序后的前 15 条作为最终输出。

### 第七步：输出 JSON

将采集结果写入 `knowledge/raw/` 目录：

**文件路径**：`knowledge/raw/github-trending-{YYYY-MM-DD}.json`

**JSON 结构**：

```json
{
  "source": "github-trending",
  "skill": "github-trending",
  "collected_at": "2026-03-17T10:30:00Z",
  "count": 15,
  "items": [
    {
      "title": "openai/agents-sdk",
      "url": "https://github.com/openai/agents-sdk",
      "source": "github-trending",
      "popularity": 3200,
      "summary": "OpenAI 官方 Agent SDK，提供 Handoff 和 Guardrails 原语，适合需要构建多 Agent 协作系统的团队参考。"
    }
  ]
}
```

**字段说明**：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `source` | string | 是 | 固定为 `"github-trending"` |
| `skill` | string | 是 | 固定为 `"github-trending"` |
| `collected_at` | string | 是 | ISO 8601 采集时间 |
| `count` | number | 是 | `items` 数组长度 |
| `items` | array | 是 | 采集条目数组 |
| `items[].title` | string | 是 | 仓库全名 `owner/repo` |
| `items[].url` | string | 是 | 仓库链接 |
| `items[].source` | string | 是 | 固定为 `"github-trending"` |
| `items[].popularity` | number | 是 | Star 数（总 Star 或当日增量） |
| `items[].summary` | string | 是 | 中文摘要，30-80 字 |

## 注意事项

1. **网络容错**：单个仓库抓取失败时跳过该条目，不中断整体流程
2. **API 限流**：GitHub API 未认证限流 60 次/小时，优先使用 Trending 页面减少 API 调用
3. **时间字段**：`collected_at` 使用 ISO 8601 格式（`YYYY-MM-DDTHH:mm:ssZ`）
4. **编码格式**：JSON 文件使用 UTF-8 编码，2 空格缩进
5. **幂等性**：同一天重复运行应产生相同结果，不产生重复条目
6. **不编造**：所有数据必须来自真实 API 响应，绝不臆测 Star 数、URL 或描述
