# 命令详细流程

各命令的灵活点、交互点、工具集成细节。SKILL.md 定义核心流程，本文档提供完整上下文。

---

## init 详细流程

### 灵活点

- AGENTS.md 模板为基础配置，LLM 根据素材特征调整字段（如多语言 wiki 增加 `language:` 字段）
- 概念域数量由素材量决定：<10 篇 3-5 域，10-30 篇 5-8 域，>30 篇 8-12 域
- 用户可指定子目录作为素材范围
- Dataview 查询块可按 wiki 规模增减（小 wiki 仅保留摘要和概念两个块）

### 交互点

- 生成 AGENTS.md 前向用户展示识别到的主题范围，确认后写入
- 首次 absorb 的概念域划分完成后，展示给用户确认再写入概念页

### 工具集成步骤

| 步骤 | 工具 | 命令 | 不可用时降级 |
| :--- | :--- | :--- | :--- |
| qmd 索引 | qmd | `qmd collection add "<wiki-dir>" --name <name> && qmd embed` | 跳过，后续用 Grep |
| Dataview 块 | Obsidian Dataview | 写入 index.md 的代码块 | 纯 Markdown 列表替代 |

---

## absorb 详细流程

### 路由逻辑（Phase 0）

absorb 将素材归档到素材所属领域的 wiki，非固定 wiki：

1. 从源目录路径提取领域：匹配 `<root>/docs/blog/02_AREAS/<领域>/` 模式
2. 检查该领域是否已有 wiki 结构（`<领域>/AGENTS.md` + `<领域>/wiki/`）
3. 已有 → 使用该 wiki 作为目标
4. 没有 → 提示用户：先 `init` 该领域 wiki，或选择归档到已有 wiki
5. 子目录有独立 AGENTS.md（如 `Tech/Java并发/AGENTS.md`）→ 使用子目录 wiki；否则用父级 wiki

示例：
- 源 `Tech/软件设计/《A Philosophy of Software Design》` → 目标 `Tech/wiki/`
- 源 `AI/AI编程/karpathy AI Coding Insight` → 目标 `AI/wiki/`
- 源 `Tech/Java并发/xxx` → 目标 `Tech/Java并发/wiki/`（有独立 AGENTS.md）或 `Tech/wiki/`

跨域引用：素材与多个领域相关时，主摘要归到所属领域 wiki，其他领域 wiki 的 index.md 和概念页可添加跨域引用说明。

### 灵活点

- **单源 vs 批量**：默认单源处理（读一篇 → 与用户讨论要点 → 写入 wiki → 触及 10-15 页），用户可指定批量模式（减少交互，LLM 自主处理）
- **增量 vs 全量**：已有 wiki 时默认增量（仅处理新增/变更素材），用户指定 `--full` 时全量重编译
- **概念域边界**：LLM 根据素材实际内容决定域划分，不必拘泥于预设数量
- **摘要粒度**：长文可拆分为多个摘要（按章节），短文可合并摘要（同主题多篇）
- **Checkpoint 频率**：每 15 条操作后自检，但素材量小时可合并为最终一次自检

### 交互点

- 单源模式下：读完素材后先与用户讨论关键收获，确认后再写入 wiki
- 概念域提取完成后，列出域名称和对应素材数，让用户确认或调整
- 文章 > 150 行时提示拆分建议，等待用户确认

### 工具集成步骤

| 步骤 | 工具 | 命令 | 不可用时降级 |
| :--- | :--- | :--- | :--- |
| 搜索已有概念页 | qmd | `qmd search "<概念>" --json -c <name>` | Grep 关键词搜索 |
| 重建索引 | 内置脚本 | `python scripts/rebuild_index.py <wiki-dir>` | 无降级 |
| 更新 qmd 索引 | qmd | `qmd update` | 跳过 |

### Web Clipper 素材处理

检测 frontmatter 中含 `source:` + URL 的文件为网页采集素材：
1. 提取原始 URL → 存入摘要 frontmatter 的 `web_source:` 字段
2. 正常执行摘要和概念页编译流程
3. 若内容含内联图片引用，记录到 `wiki/log.md` 供用户后续下载

---

## query 详细流程

### Phase 0: 需求对齐

确认三个维度（可省略，问题明确时跳过）：
- **意图**：决策 / 学习 / 检索 / 创作
- **深度**：概述 / 细节
- **输出期望**：要点 / 文章 / 对比表 / slides / 图表

### Phase A: 覆盖评估

搜索策略（按工具可用性选择）：

**qmd 可用时**：
```bash
qmd query "<问题>" --json -n 15 -c <wiki-name>
```
优势：BM25 + 向量搜索 + LLM 重排序，语义匹配优于关键词。

**qmd 不可用时**：
```
Grep(pattern="<关键词>", path="wiki/")
Glob(pattern="wiki/concepts/*.md")
```

覆盖率判定：
- **SUFFICIENT** (3+ 直接来源) → Phase B → Phase D
- **PARTIAL** (1-2 间接来源) → Phase B → Phase C → Phase D
- **INSUFFICIENT** (无相关来源) → Phase C → Phase D

### Phase B: 深度阅读与引用提取

Read 相关概念页和关键文档 → 提取逐字引用到证据缓冲区。

规则：
- 复制原文，不意译
- 保留原始语言（中文素材不翻译为英文）
- 每条引用 1-3 句上下文
- 无法找到引用的声明标记 `[web]` 或撤回

### Phase C: 网络搜索（条件触发）

仅在 PARTIAL 或 INSUFFICIENT 时：
1. 定位精确缺口（不是"关于 X"而是"X 的 [具体子主题]"）
2. 2-3 次目标搜索
3. 标记所有网络来源为 `[web]`
4. 搜索也失败 → 标记 ⚪ Unresolved

### Phase D: 答案合成

逐字引用格式：`> "原文片段" — [[Summary: Source X]]`

**输出格式详细规范**：

| 格式 | 适用场景 | 产出位置 |
| :--- | :--- | :--- |
| 文章 | 深度分析、综述 | `wiki/queries/<topic>-analysis.md` |
| 对比表 | 方案选型、差异对比 | `wiki/queries/<topic>-comparison.md` |
| slides (Marp) | 演示、汇报 | `wiki/output/<topic>-slides.md` |
| 图表 (Mermaid) | 关系、流程、架构 | 嵌入文章或独立页面 |
| 要点 | 快速问答 | 直接输出到对话 |

**Marp slides 生成规范**：
```markdown
---
marp: true
theme: default
paginate: true
---

# 标题

内容...

---

# 第二页

内容...
```

若 Marp CLI 可用，额外导出：`npx @marp-team/marp-cli@latest <file>.md --pdf --output-dir wiki/output/`

### 灵活点

- Phase 0 可省略，问题明确时直接 Phase A
- 覆盖等级可降级：用户要求仅 wiki 内容时，INSUFFICIENT 也不触发网络搜索
- 归档可跳过：快速事实查询且无合成价值时不归档

### 归档后

- 更新相关概念页（如有新合成内容）
- 更新 `wiki/index.md`

---

## lint 详细流程

### 灵活点

- **检查范围可组合**：`--gaps` 和 `--fix` 可单独使用，也可组合为 `--full`
- **缺口分析深度**：根据 wiki 规模调整，小 wiki（<30 篇）全量扫描，大 wiki 可抽样
- **修复策略**：`--fix` 时 LLM 可根据问题严重程度决定是自动修复还是标记建议
- **缺口可网络补充**：发现数据缺口时，可建议通过 web search 补充（标记 `[web-suggested]`）

### 交互点

- `--fix` 执行前展示修复计划，确认后批量执行
- 缺口分析结果作为建议呈现，不自动创建新页面

### 工具集成步骤

| 步骤 | 工具 | 命令 | 不可用时降级 |
| :--- | :--- | :--- | :--- |
| 统计概览 | 内置脚本 | `python scripts/wiki_status.py <wiki-dir>` | 无降级 |
| 重建链接 | 内置脚本 | `python scripts/rebuild_backlinks.py <wiki-dir>` | 无降级 |
| 索引一致性 | qmd | `qmd status`，对比 wiki 文件数与索引条目数 | 跳过 |
| 缺口搜索 | qmd | `qmd search "<高频词条>" --files` | Grep |
| 重建 qmd 索引 | qmd | `qmd update` | 跳过 |

### 检查项完整列表

| 检查项 | 方法 | `--fix` 时 | 优先级 |
| :--- | :--- | :--- | :--- |
| 缺失交叉链接 | rebuild_backlinks.py + Grep | 自动补充 | 高 |
| 孤儿页 | wiki_status.py | 自动重连 | 高 |
| 不完整 frontmatter | Read 检查 | 自动补全 | 中 |
| 过时声明 | 对比摘要与最新素材 | 标记 + 建议更新 | 中 |
| 矛盾声明 | 跨页面对比 | 仅标记 | 中 |
| 缺口分析 | Grep/qmd 高频未创建词条 | `--gaps` 时建议 | 低 |
| 新问题/来源建议 | 基于缺口和主题趋势 | 始终建议 | 低 |
| qmd 索引一致性 | qmd status vs 文件数 | qmd update | 低 |

### 健康报告格式

```markdown
---
title: "Health Check - [date]"
created: [date]
tags: [health-check]
---

# Wiki Health Check - [date]

## Summary
X issues found: Y auto-fixed, Z flagged.

## Auto-Fixed (--fix)
- [list of fixes]

## Flagged for Review
### Outdated Claims
- [description with file references]

### Contradictions
- [description with file references]

### Gaps (--gaps)
- [missing coverage areas]

### New Connection Candidates
- [suggested cross-links]

### Suggested New Questions
- [questions to explore next]

### Suggested New Sources
- [sources to look for]

## Wiki Statistics
- Sources: X | Summaries: X | Concepts: X | Queries: X
```
