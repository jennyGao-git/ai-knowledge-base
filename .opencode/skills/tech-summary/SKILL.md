---
name: tech-summary
description: 当需要对采集的技术内容进行深度分析总结时使用此技能
allowed-tools:
  - Read
  - Grep
  - Glob
  - WebFetch
---

# 技术摘要分析技能

## 使用场景

当用户要求对 `knowledge/raw/` 中的采集数据进行深度分析、技术总结时，激活此技能。
典型触发语句：

- "分析今天的采集数据"
- "帮我总结一下最近的技术动态"
- "对 github-trending 数据做深度分析"

## 执行步骤

### 第一步：读取最新采集文件

1. 使用 Glob 搜索 `/v1/knowledge/raw/` 目录下的 JSON 文件：
   ```
   /v1/knowledge/raw/*.json
   ```
2. 按文件名中的日期排序，选取最新的采集文件
3. 使用 Read 读取文件内容，解析 `items` 数组

**预期文件结构**：
```json
{
  "source": "github-trending",
  "skill": "github-trending",
  "collected_at": "2026-03-17T10:30:00Z",
  "count": 15,
  "items": [...]
}
```

### 第二步：逐条深度分析

对 `items` 数组中的每个条目，执行以下分析：

#### 2.1 精炼摘要（<=50 字）

将原始摘要压缩为一句话，要求：

- **<=50 个中文字符**（不含标点和英文单词）
- 直接切入核心，不使用"这个项目"、"这是一个"等开头
- 保留最关键的技术信息和应用价值

#### 2.2 提取技术亮点（2-3 个）

为每个项目提取 2-3 个技术亮点，要求：

- **用事实说话**：引用具体的技术细节、架构设计、性能数据
- **不说空话**：禁止"创新性强"、"值得关注"等无实质内容的评价
- **格式统一**：每个亮点为一个独立短句

**示例**：
```
亮点：
- 采用 Transformer-XL 架构，支持 128K 上下文窗口
- 内置 Guardrails 机制，可自定义安全护栏规则
- 提供 Handoff 原语，支持多 Agent 任务无缝交接
```

#### 2.3 评分（1-10 分）

按以下标准评分，并附简短理由：

| 分数区间 | 含义 | 说明 |
|----------|------|------|
| 9-10 | 改变格局 | 可能重塑行业或技术方向的突破性项目 |
| 7-8 | 直接有帮助 | 工程师可直接用于项目，解决实际问题 |
| 5-6 | 值得了解 | 有参考价值，但非紧迫需要 |
| 1-4 | 可略过 | 价值有限或过于小众 |

**评分理由**：用 1-2 句话说明给分依据，引用具体事实。

**强制约束**：在单次分析的 15 个项目中，9-10 分的项目**不超过 2 个**。
高分必须稀缺，否则评分失去区分度。

#### 2.4 标签建议（3-5 个）

为每个项目提取 3-5 个标签，要求：

- 英文小写，连字符分隔（如 `large-language-model`）
- 包含以下类型：
  - **技术领域**：如 `agent-framework`, `rag`, `fine-tuning`
  - **应用场景**：如 `code-generation`, `data-analysis`, `multi-agent`
  - **技术栈**：如 `python`, `typescript`, `langchain`

### 第三步：趋势发现

分析所有条目后，进行整体趋势洞察：

#### 3.1 共同主题

识别 2-3 个跨项目的共同主题，例如：
- 多个项目聚焦同一技术方向（如 Agent 框架集中爆发）
- 相同的技术挑战出现在不同项目中（如上下文长度限制）
- 工具链趋向统一（如都采用 MCP 协议）

#### 3.2 新概念

识别 1-2 个新兴概念或首次出现的技术趋势，例如：
- 新的架构模式（如 Stateful Agent）
- 新的开源协议或标准（如 MCP、A2A）
- 新的应用范式（如 Agent-as-a-Service）

**格式示例**：
```
趋势发现：
- 共同主题：Agent 框架竞争白热化，本周 Top 15 中有 4 个 Agent 相关项目
- 共同主题：RAG 技术从概念走向工程化，多个项目提供开箱即用的 RAG Pipeline
- 新概念：MCP（Model Context Protocol）开始被主流框架采纳，可能成为 Agent 通信标准
```

### 第四步：输出分析结果 JSON

将分析结果写入 `/v1/knowledge/raw/` 目录：

**文件路径**：`/v1/knowledge/raw/analysis-{YYYY-MM-DD}.json`

**JSON 结构**：

```json
{
  "source_file": "github-trending-2026-03-17.json",
  "analyzed_at": "2026-03-17T14:00:00Z",
  "skill": "tech-summary",
  "count": 15,
  "items": [
    {
      "title": "openai/agents-sdk",
      "url": "https://github.com/openai/agents-sdk",
      "refined_summary": "OpenAI 官方 Agent SDK，提供 Handoff 和 Guardrails 原语。",
      "highlights": [
        "内置 Guardrails 机制，可自定义安全护栏规则",
        "提供 Handoff 原语，支持多 Agent 任务无缝交接",
        "Python 原生实现，与 OpenAI API 深度集成"
      ],
      "score": 9,
      "score_reason": "OpenAI 官方下场定义 Agent 开发范式，可能成为行业事实标准",
      "tags": ["agent-framework", "multi-agent", "python", "openai", "handoff"]
    }
  ],
  "trends": {
    "common_themes": [
      "Agent 框架竞争白热化，Top 15 中有 4 个 Agent 相关项目",
      "RAG 技术从概念走向工程化，多个项目提供开箱即用方案"
    ],
    "emerging_concepts": [
      "MCP（Model Context Protocol）开始被主流框架采纳，可能成为 Agent 通信标准"
    ]
  }
}
```

**字段说明**：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `source_file` | string | 是 | 原始采集文件名 |
| `analyzed_at` | string | 是 | ISO 8601 分析时间 |
| `skill` | string | 是 | 固定为 `"tech-summary"` |
| `count` | number | 是 | 分析条目数 |
| `items` | array | 是 | 分析结果数组 |
| `items[].title` | string | 是 | 项目标题 |
| `items[].url` | string | 是 | 项目链接 |
| `items[].refined_summary` | string | 是 | 精炼摘要，<=50 字 |
| `items[].highlights` | string[] | 是 | 技术亮点，2-3 个 |
| `items[].score` | number | 是 | 评分 1-10，整数 |
| `items[].score_reason` | string | 是 | 评分理由，1-2 句话 |
| `items[].tags` | string[] | 是 | 标签，3-5 个 |
| `trends.common_themes` | string[] | 是 | 共同主题，2-3 个 |
| `trends.emerging_concepts` | string[] | 是 | 新概念，1-2 个 |

## 评分标准速查

| 分数 | 含义 | 判断依据 |
|------|------|----------|
| 9-10 | 改变格局 | 可能重塑行业方向；大厂官方出品；解决长期未解难题 |
| 7-8 | 直接有帮助 | 工程师可直接用于项目；API 设计优秀；文档完善 |
| 5-6 | 值得了解 | 有参考价值；技术思路新颖但尚不成熟 |
| 1-4 | 可略过 | 过于小众；实现粗糙；与核心领域关联弱 |

**约束规则**：
- 15 个项目中，9-10 分**不超过 2 个**
- 7-8 分建议控制在 4-6 个
- 评分必须有明确理由，禁止无依据打分

## 注意事项

1. **摘要精炼**：`refined_summary` 必须 <=50 字，超长则重写
2. **亮点用事实**：每个亮点必须包含具体技术细节，禁止空泛评价
3. **评分稀缺性**：9-10 分严格限制为 0-2 个，宁缺毋滥
4. **不编造数据**：所有技术细节必须来自原始数据或 WebFetch 获取的真实内容
5. **标签规范**：英文小写、连字符分隔，禁止中文标签
6. **时间格式**：`analyzed_at` 使用 ISO 8601（`YYYY-MM-DDTHH:mm:ssZ`）
7. **编码格式**：JSON 文件使用 UTF-8 编码，2 空格缩进
