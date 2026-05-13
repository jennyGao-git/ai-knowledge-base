# 数据采集方案总结

## 完成的工作

### 1. 分析Hacker News采集流程
- **API端点**: `https://hacker-news.firebaseio.com/v0/topstories.json`
- **采集流程**: 获取前100个ID → 逐条获取详情 → 过滤AI相关文章
- **过滤条件**: 标题包含AI/LLM/Agent/GPT/Claude/model等关键词，score > 10，最近24小时
- **目标**: 筛选10-15条相关文章

### 2. 补充Hugging Face采集方案
- **API端点**:
  - 热门模型: `https://huggingface.co/api/models?sort=trending&limit=50`
  - 热门数据集: `https://huggingface.co/api/datasets?sort=trending&limit=50`
  - 热门Spaces: `https://huggingface.co/api/spaces?sort=trending&limit=50`
- **提取字段**: id、author、lastModified、tags、downloads、likes等
- **过滤条件**: downloads > 1000 或 likes > 100

### 3. 创建完整采集方案文档
- **文件**: `specs/data-collection.md`
- **内容**: 包含四个数据源的完整采集方案
- **数据源**: GitHub Trending、Hacker News、arXiv、Hugging Face

### 4. 设计统一数据格式和字段
- **知识条目格式**: 包含id、title、source、url、collected_at、summary、tags、relevance_score
- **模板文件**: `knowledge/articles/template.json`
- **文件命名规范**: `{source}-{YYYY-MM-DD}.json`

### 5. 创建采集脚本模板
- **Hacker News采集器**: `collectors/hackernews_collector.py`
- **GitHub Trending采集器**: `collectors/github_trending_collector.py`
- **主采集脚本**: `collectors/main_collector.py`
- **依赖管理**: `requirements.txt`

### 6. 测试验证
- **测试脚本**: `test_collectors.py`
- **测试结果**: 所有测试通过
- **验证内容**: API连接、数据解析、过滤逻辑、格式化输出

## 项目结构

```
v1-skeleton/
├── AGENTS.md                          # 项目文档
├── .env.example                       # 环境变量模板
├── requirements.txt                   # Python依赖
├── specs/
│   └── data-collection.md            # 数据采集方案
├── collectors/
│   ├── hackernews_collector.py       # Hacker News采集器
│   ├── github_trending_collector.py  # GitHub Trending采集器
│   └── main_collector.py             # 主采集脚本
├── knowledge/
│   ├── raw/                          # 原始数据目录
│   └── articles/
│       └── template.json             # 知识条目模板
└── test_collectors.py                # 测试脚本
```

## 使用方法

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行测试
```bash
python test_collectors.py
```

### 运行采集
```bash
# 采集所有数据源
python collectors/main_collector.py --date 2026-05-12

# 采集特定数据源
python collectors/main_collector.py --sources github hackernews

# 单独运行采集器
python collectors/hackernews_collector.py --date 2026-05-12
python collectors/github_trending_collector.py --date 2026-05-12
```

## 下一步工作

### 1. 实现剩余采集器
- arXiv采集器
- Hugging Face采集器

### 2. 完善Agent定义文件
- `.opencode/agents/collector.md`
- `.opencode/agents/analyzer.md`
- `.opencode/agents/organizer.md`

### 3. 创建Skill定义文件
- `.opencode/skills/github-trending/SKILL.md`
- `.opencode/skills/tech-summary/SKILL.md`

### 4. 实现Analyzer和Organizer
- 数据分析和评分
- 知识条目整理和格式化

### 5. 设置自动化调度
- 定时任务
- 监控和告警

## 注意事项

1. **API限流**: 注意GitHub和Hacker News API的速率限制
2. **网络代理**: Hugging Face API可能需要代理访问
3. **数据质量**: 确保过滤条件合理，避免噪声数据
4. **错误处理**: 实现完善的错误处理和重试机制
5. **日志记录**: 记录详细的采集日志，便于排查问题