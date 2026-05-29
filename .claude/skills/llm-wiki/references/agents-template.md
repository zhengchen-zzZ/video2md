# AGENTS.md 模板与 Dataview 查询块

## AGENTS.md 模板

```markdown
# [Wiki Name] — Schema

## Scope

本 wiki 覆盖 [领域描述]。来源包括 [来源类型]。
范围外：[排除内容]。

## Directory Structure

- 原始素材: [用户指定目录] — IMMUTABLE
- Wiki 输出: `wiki/` — LLM domain
- Schema: `AGENTS.md`

## Page Conventions

### Frontmatter (所有 wiki 页面)

- `title:` — 页面标题
- `created:` — ISO 日期
- `tags:` — 小写，连字符分隔
- `source:` — 原始文件 wikilink（摘要专用）
- `concepts:` — 概念页 wikilinks（摘要专用）
- `related:` — 相关概念 wikilinks（概念页专用）
- `web_source:` — 原始 URL（网页采集素材专用）

### 摘要页

- 一句话提炼 + 3-7 要点 + "原文精华" 引用区

### 概念页

- `[!NOTE]` 核心论点 + 跨来源合成 + 对比表

## Naming Conventions

- 摘要: `Summary - [Source Title].md`
- 概念: `[Descriptive Concept Name].md`
- 查询: `[topic]-[type].md`
- 幻灯片: `<topic>-slides.md`（output/ 目录下）

## Log Format

- 逆序（最新在上）
- 前缀: `## [YYYY-MM-DD] operation | Title`
- 操作: ingest, query, lint, enhance, breakdown
```

---

## Dataview 查询块模板

init 命令生成的 `wiki/index.md` 中包含以下 Dataview 动态查询块。按需增减。

### 摘要页列表

```markdown
## 摘要页
\`\`\`dataview
TABLE file.cday AS "创建日期", source AS "来源"
FROM "wiki/summaries"
SORT file.cday DESC
\`\`\`
```

### 概念页（按被引用量排序）

```markdown
## 概念页
\`\`\`dataview
TABLE length(file.inlinks) AS "被引用", length(file.outlinks) AS "引用"
FROM "wiki/concepts"
SORT length(file.inlinks) DESC
\`\`\`
```

### 查询归档

```markdown
## 查询归档
\`\`\`dataview
LIST FROM "wiki/queries"
SORT file.cday DESC
LIMIT 20
\`\`\`
```

### 按标签浏览（可选）

```markdown
## 按标签
\`\`\`dataview
LIST FROM "wiki/"
WHERE length(file.tags) > 0
FLATTEN file.tags AS tag
GROUP BY tag
SORT length(rows) DESC
\`\`\`
```

### 最近更新（可选）

```markdown
## 最近更新
\`\`\`dataview
TABLE file.mday AS "更新日期"
FROM "wiki/"
SORT file.mday DESC
LIMIT 15
\`\`\`
```

---

## Web Clipper 输出模板

Obsidian Web Clipper 浏览器扩展使用的 frontmatter 模板。在 Web Clipper 设置中配置：

```yaml
---
title: "{{title}}"
source: "{{url}}"
created: "{{date|YYYY-MM-DD}}"
tags: [web-clip]
---
{{content}}
```

absorb 命令检测到 `source:` 字段含 URL 时，自动识别为网页采集素材，提取 URL 存入摘要的 `web_source:` 字段。
