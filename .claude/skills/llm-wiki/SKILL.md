---
name: llm-wiki
description: "将原始素材编译为结构化可查询的wiki知识库，支持查询和维护。命令：/llm-wiki"
---

# LLM Wiki

将原始素材编译为结构化、可查询的知识 wiki。基于 [llm wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)。

---

## 不做什么

- 不修改原始素材（素材不可变，LLM 只读）
- 不写入无逐字引用的声明（零幻觉）
- 不将 3+ 个子主题塞进同一页面（拆分而非填塞）
- 不创建 <15 行的空壳概念页（充实而非稀释）
- 不使用 AI 腔调（破折号、孔雀词、编辑语 → 百科语调）
- 不建立单向链接（A→B 则 B 必须引用 A）
- 不假装 wiki 覆盖某主题（覆盖率评估必须诚实）
- 不在 SKILL.md 重复 references 中的详细流程

## 命令路由

| 命令 | 用途 | 输入 |
|:--|:--|:--|
| init | 初始化 wiki 结构 | 目录路径 |
| absorb | 编译素材到 wiki | 源目录、可选日期范围 |
| query | 查询知识库 | 自然语言问题 |
| lint | 健康检查 + 缺口发现 | --gaps / --fix / --full |

未匹配时推断：问号 → query，编译 → absorb，检查 → lint，初始化 → init。

## 核心架构

| 层 | 位置 | 维护者 | 可变性 |
|:--|:--|:--|:--|
| **原始素材** | 各领域目录下 .md 文件 | 人类 | **不可变** — LLM 只读 |
| **Wiki** | `wiki/` (summaries, concepts, queries) | **LLM** | LLM 创建、更新、维护 |
| **Schema** | `AGENTS.md` | 人类 + LLM 共同演进 | 随领域成熟演进 |

```
<root>/
├── [原始文档.md]          ← IMMUTABLE
├── wiki/
│   ├── index.md           ← 知识库索引（含 Dataview 动态查询）
│   ├── log.md             ← 操作日志（逆序）
│   ├── concepts/          ← 概念页（跨来源合成）
│   ├── summaries/         ← 摘要页（一来源一文件）
│   ├── queries/           ← 查询输出归档
│   └── output/            ← 渲染产物（slides 等）
└── AGENTS.md              ← Wiki schema
```

## 环境检测

命令启动时检测工具链，不可用则降级：

```bash
qmd --version 2>/dev/null && echo "QMD_OK" || echo "QMD_NA"
npx @marp-team/marp-cli@latest --version 2>/dev/null && echo "MARP_OK" || echo "MARP_NA"
```

**qmd 中文搜索限制**：BM25 分词器不支持中文自动分词，调用 `qmd search` 时自动将中文查询拆分为空格分隔的词。

---

## init

1. Glob 确认 .md 文件存在 → Read 抽样识别主题范围
2. 生成 AGENTS.md → 创建 `wiki/` 目录结构
3. 生成 `wiki/index.md` 含 Dataview 动态查询块（模板见 [agents-template.md](references/agents-template.md)）
4. `qmd` 可用 → `qmd collection add` + `qmd embed`
5. 执行首次 absorb

完成标志：`wiki/index.md` 含 Dataview 块 + 至少 1 个概念域条目

## absorb

将素材路由到所属领域 wiki → 发现并阅读素材 → 编译为摘要和概念页。

关键规则：
- 素材路由到所属领域 wiki，非固定 wiki（路由逻辑见 [commands.md](references/commands.md)）
- 检测 Web Clipper frontmatter（`source:` + URL），提取为 `web_source:` 字段
- 每篇摘要 3-7 要点 + 逐字引用区
- 概念页跨来源合成，非逐篇聚合

完成标志：log 新增 absorb 条目，index 更新

详细流程见 [references/commands.md](references/commands.md)。

## query

评估 wiki 覆盖率 → 深度阅读提取引用 → 网络搜索补充（按需）→ 合成答案并归档。

关键规则：
- 覆盖评估：SUFFICIENT（3+ 来源）/ PARTIAL（1-2）/ INSUFFICIENT（无）
- PARTIAL/INSUFFICIENT 时触发网络搜索，标记 `[web]`
- 有合成价值的内容归档到 `wiki/queries/`，快速事实查询不归档
- 覆盖标签：🟢 Wiki-Grounded / 🟡 Partially / 🔴 Web-Supplemented / ⚪ Unresolved

完成标志：答案输出 + 覆盖标签明确 + 有合成价值的内容归档

详细流程见 [references/commands.md](references/commands.md)。

## lint

运行 `wiki_status.py` + `rebuild_backlinks.py` → 检查孤儿页、缺失链接、frontmatter、过时声明 → 建议新问题和来源。

| 检查项 | 方法 | --fix 时 |
|:--|:--|:--|
| 缺失交叉链接 | rebuild_backlinks.py | 自动补充 |
| 孤儿页 | wiki_status.py | 自动重连 |
| 不完整 frontmatter | Read 检查 | 自动补全 |
| 过时声明 | 摘要 vs 最新素材对比 | 标记建议 |
| 矛盾声明 | 跨页面对比 | 仅标记 |

完成标志：检查报告输出 + log 新增 lint 条目

详细检查项和健康报告格式见 [references/commands.md](references/commands.md)。

---

## 参考

按需加载：

- **[references/commands.md](references/commands.md)** — 各命令详细流程（灵活点、交互点、工具集成、输出格式）
- **[references/agents-template.md](references/agents-template.md)** — AGENTS.md 模板 + Dataview 查询块
- **[references/compilation-methodology.md](references/compilation-methodology.md)** — 编译方法论、写作规范、反模式详解、百科语调规则
