# 数据采集方案

## 概述
本文档定义了AI知识库系统的数据采集方案，包含四个主要数据源：GitHub Trending、Hacker News、arXiv、Hugging Face。

## 1. GitHub Trending 采集

### 采集方式
GitHub Trending没有官方API，采用以下两种方式：

#### 方式一：HTML解析（推荐）
- **URL**: `https://github.com/trending`
- **解析方法**: 使用Python的BeautifulSoup或Node.js的Cheerio解析HTML
- **采集频率**: 每日一次

#### 方式二：GitHub API搜索
- **端点**: `https://api.github.com/search/repositories`
- **参数**: 
  - `q=created:>YYYY-MM-DD` (最近创建的仓库)
  - `sort=stars`
  - `order=desc`
- **限制**: 需要GitHub Token，有速率限制

### 提取字段
| 字段 | 来源 | 说明 |
|------|------|------|
| `name` | 仓库名称 | 完整的仓库名（owner/repo） |
| `description` | 仓库描述 | 项目简介 |
| `language` | 编程语言 | 主要编程语言 |
| `stars` | 星标数 | 当前星标数量 |
| `forks` | Fork数 | 当前Fork数量 |
| `today_stars` | 今日星标 | 今日新增星标数 |
| `url` | 仓库链接 | GitHub仓库URL |
| `built_by` | 贡献者 | 主要贡献者列表 |

### 过滤条件
- **语言过滤**: Python, JavaScript, TypeScript, Rust, Go等
- **主题过滤**: AI, LLM, Agent, GPT, Claude, model, transformer, neural, deep-learning
- **质量过滤**: stars > 100 或 today_stars > 50

### 采集流程
1. 请求GitHub Trending页面
2. 解析HTML提取仓库信息
3. 应用过滤条件
4. 去重处理（基于仓库名称）
5. 保存到`knowledge/raw/github-trending-{YYYY-MM-DD}.json`

## 2. Hacker News Top Stories 采集

### API端点
- **Top Stories**: `https://hacker-news.firebaseio.com/v0/topstories.json`
- **Story详情**: `https://hacker-news.firebaseio.com/v0/item/{id}.json`

### 采集流程
1. 获取Top Stories ID列表（取前100）
2. 逐条获取详情
3. 过滤：仅保留标题包含相关关键词的条目
4. 目标：筛选出10-15条相关文章

### 提取字段
| 字段 | 来源 | 说明 |
|------|------|------|
| `id` | `id` | HN文章ID |
| `title` | `title` | 文章标题 |
| `url` | `url` | 原文链接 |
| `score` | `score` | HN得分 |
| `comments` | `descendants` | 评论数 |
| `author` | `by` | 作者 |
| `time` | `time` | Unix时间戳 |

### 过滤条件
- **关键词过滤**: AI, LLM, Agent, GPT, Claude, model, transformer, neural, deep-learning, Llama, Mistral
- **时间过滤**: 最近24小时内的文章
- **质量过滤**: score > 10

### 采集流程
1. 请求Top Stories ID列表
2. 逐条获取详情（限制并发数，避免API限流）
3. 应用过滤条件
4. 转换时间格式（Unix时间戳 → ISO 8601）
5. 保存到`knowledge/raw/hackernews-top-{YYYY-MM-DD}.json`

## 3. arXiv 论文采集

### API端点
- **查询端点**: `http://export.arxiv.org/api/query`
- **文档**: https://info.arxiv.org/help/api/user-manual.html

### 查询参数
```
search_query=cat:cs.AI+OR+cat:cs.CL+OR+cat:cs.LG
sortBy=submittedDate
sortOrder=descending
max_results=50
```

### 提取字段
| 字段 | 来源 | 说明 |
|------|------|------|
| `id` | `id` | arXiv ID |
| `title` | `title` | 论文标题 |
| `summary` | `summary` | 摘要 |
| `authors` | `author` | 作者列表 |
| `published` | `published` | 发布时间 |
| `updated` | `updated` | 更新时间 |
| `categories` | `category` | 分类标签 |
| `pdf_url` | `link` | PDF链接 |
| `abs_url` | `link` | 摘要链接 |

### 过滤条件
- **分类过滤**: cs.AI (人工智能), cs.CL (计算语言学), cs.LG (机器学习)
- **时间过滤**: 最近7天内发布的论文
- **关键词过滤**: 标题或摘要包含AI, LLM, Agent, GPT, Claude, model, transformer等

### 采集流程
1. 构建查询参数
2. 请求arXiv API
3. 解析XML响应
4. 应用过滤条件
5. 保存到`knowledge/raw/arxiv-papers-{YYYY-MM-DD}.json`

## 4. Hugging Face 热门内容采集

### API端点
- **热门模型**: `https://huggingface.co/api/models?sort=trending&limit=50`
- **热门数据集**: `https://huggingface.co/api/datasets?sort=trending&limit=50`
- **热门Spaces**: `https://huggingface.co/api/spaces?sort=trending&limit=50`

### 提取字段

#### 模型
| 字段 | 来源 | 说明 |
|------|------|------|
| `id` | `id` | 模型ID |
| `modelId` | `modelId` | 完整模型ID |
| `author` | `author` | 作者 |
| `lastModified` | `lastModified` | 最后修改时间 |
| `tags` | `tags` | 标签列表 |
| `pipeline_tag` | `pipeline_tag` | 任务类型 |
| `downloads` | `downloads` | 下载次数 |
| `likes` | `likes` | 点赞数 |

#### 数据集
| 字段 | 来源 | 说明 |
|------|------|------|
| `id` | `id` | 数据集ID |
| `author` | `author` | 作者 |
| `lastModified` | `lastModified` | 最后修改时间 |
| `tags` | `tags` | 标签列表 |
| `downloads` | `downloads` | 下载次数 |
| `likes` | `likes` | 点赞数 |

#### Spaces
| 字段 | 来源 | 说明 |
|------|------|------|
| `id` | `id` | Space ID |
| `author` | `author` | 作者 |
| `lastModified` | `lastModified` | 最后修改时间 |
| `tags` | `tags` | 标签列表 |
| `sdk` | `sdk` | 开发框架 |
| `likes` | `likes` | 点赞数 |

### 过滤条件
- **模型**: downloads > 1000 或 likes > 100
- **数据集**: downloads > 500 或 likes > 50
- **Spaces**: likes > 50
- **标签过滤**: 包含ai, llm, agent, transformer等标签

### 采集流程
1. 分别请求三个API端点
2. 解析JSON响应
3. 应用过滤条件
4. 合并结果
5. 保存到`knowledge/raw/huggingface-trending-{YYYY-MM-DD}.json`

## 5. 统一数据格式

### 原始数据格式
每个数据源的原始数据保存为JSON数组，每个元素包含以下字段：

```json
{
  "source": "github-trending|hackernews|arxiv|huggingface",
  "source_id": "原始ID",
  "title": "标题",
  "url": "链接",
  "description": "描述",
  "collected_at": "ISO 8601时间戳",
  "metadata": {
    // 数据源特定的元数据
  }
}
```

### 文件命名规范
- GitHub Trending: `knowledge/raw/github-trending-{YYYY-MM-DD}.json`
- Hacker News: `knowledge/raw/hackernews-top-{YYYY-MM-DD}.json`
- arXiv: `knowledge/raw/arxiv-papers-{YYYY-MM-DD}.json`
- Hugging Face: `knowledge/raw/huggingface-trending-{YYYY-MM-DD}.json`

## 6. 错误处理

### 网络错误
- 超时设置：10秒
- 重试次数：3次
- 重试间隔：指数退避（1秒、2秒、4秒）

### API限流
- 检测HTTP 429状态码
- 等待Retry-After头指定的时间
- 记录限流日志

### 数据格式异常
- 验证JSON/XML格式
- 检查必需字段是否存在
- 记录异常数据到`knowledge/raw/errors-{date}.json`

## 7. 采集调度

### 采集频率
- GitHub Trending: 每日一次（UTC 00:00）
- Hacker News: 每日一次（UTC 00:00）
- arXiv: 每周一次（周一UTC 00:00）
- Hugging Face: 每日一次（UTC 00:00）

### 采集顺序
1. GitHub Trending
2. Hacker News
3. Hugging Face
4. arXiv（每周一次）

### 采集脚本
```bash
# 示例采集脚本
#!/bin/bash
DATE=$(date +%Y-%m-%d)
python collectors/github_trending.py --date $DATE
python collectors/hackernews.py --date $DATE
python collectors/huggingface.py --date $DATE
# 每周一采集arXiv
if [ $(date +%u) -eq 1 ]; then
    python collectors/arxiv.py --date $DATE
fi
```

## 8. 监控与日志

### 日志记录
- 采集开始/结束时间
- 成功/失败条目数
- 错误详情
- 采集耗时

### 监控指标
- 采集成功率
- 平均采集时间
- API响应时间
- 错误率

### 告警规则
- 采集失败率 > 50%
- 采集时间 > 30分钟
- API错误率 > 10%