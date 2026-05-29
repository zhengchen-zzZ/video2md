#!/usr/bin/env python3
"""
System Onboarding Report Generator

生成系统熟悉报告的结构化文档。

Usage:
    python generate_report.py --project-name "MyProject" --output-dir ./reports
    python generate_report.py --phase business --output-dir ./reports
    python generate_report.py --full --output-dir ./reports
"""

import argparse
import os
from datetime import datetime
from pathlib import Path


TEMPLATES = {
    "readme": """# {project_name} 系统熟悉报告

> 生成时间：{timestamp}
> 分析工具：system-onboarding skill

---

## 📋 报告结构

| 文档 | 内容 | 状态 |
|-----|------|------|
| [01-business-overview.md](./01-business-overview.md) | 业务概览 | {business_status} |
| [02-technical-architecture.md](./02-technical-architecture.md) | 技术架构 | {tech_status} |
| [03-operations-guide.md](./03-operations-guide.md) | 运维指南 | {ops_status} |
| [04-quick-start.md](./04-quick-start.md) | 快速上手 | {quick_status} |
| [checklist.md](./checklist.md) | 完整Checklist | {checklist_status} |

---

## 🎯 总体进度

- [ ] Phase 1: 业务学习（第1周）
- [ ] Phase 2: 技术学习（第2-3周）
- [ ] Phase 3: 实战上手（第4周起）

---

## 📝 使用说明

1. 按顺序阅读各阶段报告
2. 在 `checklist.md` 中跟踪完成进度
3. 在各报告的「补充信息」区域填写人工确认内容
4. 与对接人确认「待确认项」中的问题

---

## 🔗 相关资源

- 代码仓库：[填写]
- 文档Wiki：[填写]
- 对接人清单：[填写]
""",

    "business": """# {project_name} 业务概览

> 阶段：Phase 1 - 业务学习
> 生成时间：{timestamp}

---

## 1. 系统定位

### 行业与用户

- **行业领域**：[AI分析结果 / 待填写]
- **目标用户**：[AI分析结果 / 待填写]
- **用户规模**：[AI分析结果 / 待填写]

### 核心价值

[AI分析结果 / 待填写]

---

## 2. 功能模块

| 模块 | 路径 | 功能描述 |
|-----|------|---------|
| [模块1] | [路径] | [描述] |
| [模块2] | [路径] | [描述] |

---

## 3. 领域模型

```
[简化的实体关系图]

User ──┬── Order ──── OrderItem
       │
       └── Profile
```

---

## 4. 关键业务流程

### 流程1：[流程名称]

```
[步骤1] → [步骤2] → [步骤3]
```

- **入口**：[文件:函数]
- **核心逻辑**：[文件:函数]
- **数据变更**：[表/集合]

### 流程2：[流程名称]

...

---

## 5. 非功能性需求

### 性能
- **缓存策略**：[描述]
- **连接池**：[描述]

### 安全
- **认证方式**：[描述]
- **授权机制**：[描述]

---

## ❓ 待确认项

> 以下问题需要对接人确认

- [ ] 行业定位是否正确？
- [ ] 核心业务指标有哪些？
- [ ] 未来3-6个月的规划？

---

## 📝 补充信息

> 以下内容由用户/对接人填写

[在此处填写补充信息]

---

*此文档由 system-onboarding skill 自动生成，请根据实际情况补充完善。*
""",

    "technical": """# {project_name} 技术架构

> 阶段：Phase 2 - 技术学习
> 生成时间：{timestamp}

---

## 1. 逻辑架构

### 模块划分

```
项目根目录/
├── core/              # 核心业务逻辑
├── api/               # API层
├── infrastructure/    # 基础设施
├── shared/            # 共享模块
└── tests/             # 测试
```

### 核心接口

| 接口名 | 位置 | 职责 |
|-------|------|-----|
| [接口1] | [文件:行] | [职责] |

---

## 2. 开发架构

### 技术栈

| 类型 | 选型 | 版本 |
|-----|------|-----|
| 语言 | [语言] | [版本] |
| 运行时 | [运行时] | [版本] |
| Web框架 | [框架] | [版本] |
| ORM | [框架] | [版本] |

### 主要依赖

| 依赖 | 用途 |
|-----|------|
| [依赖1] | [用途] |
| [依赖2] | [用途] |

### 中间件

| 类型 | 产品 | 用途 |
|-----|------|-----|
| 消息队列 | [产品] | [用途] |
| 缓存 | [产品] | [用途] |

---

## 3. 运行架构

### 并发模型

[描述并发处理方式]

### 通信方式

| 类型 | 方式 | 场景 |
|-----|------|-----|
| 同步 | [方式] | [场景] |
| 异步 | [方式] | [场景] |

---

## 4. 物理架构

### 部署方式

- **容器化**：[是/否]
- **编排工具**：[K8s/Docker Compose/无]

### 环境列表

| 环境 | 用途 | 访问方式 |
|-----|------|---------|
| dev | 开发 | [说明] |
| test | 测试 | [说明] |
| prod | 生产 | [说明] |

---

## 5. 数据架构

### 存储选型

| 类型 | 产品 | 用途 |
|-----|------|-----|
| 关系型 | [产品] | [用途] |
| 缓存 | [产品] | [用途] |
| NoSQL | [产品] | [用途] |

### 核心表结构

```sql
[主要表的DDL]
```

---

## 6. 运维

### 监控

- **日志框架**：[框架]
- **监控工具**：[工具]
- **链路追踪**：[工具]

### 应急手段

| 手段 | 位置 | 用途 |
|-----|------|-----|
| [手段1] | [文件:行] | [用途] |

---

## ❓ 待确认项

- [ ] 是否有架构设计文档？
- [ ] 历史故障Case有哪些？
- [ ] 高风险时段是什么时候？

---

## 📝 补充信息

[在此处填写补充信息]

---

*此文档由 system-onboarding skill 自动生成*
""",

    "operations": """# {project_name} 运维指南

> 阶段：Phase 2.6 - 系统运维
> 生成时间：{timestamp}

---

## 1. 监控告警

### 监控指标

| 指标类型 | 指标名 | 阈值 | 告警级别 |
|---------|-------|------|---------|
| [类型] | [名称] | [阈值] | [级别] |

### 日志

- **日志框架**：[框架名]
- **日志位置**：[路径]
- **日志级别**：[配置]

### 链路追踪

- **工具**：[Jaeger/Zipkin/无]
- **采样率**：[百分比]

---

## 2. 应急操作

### 开关配置

| 开关名 | 位置 | 用途 | 操作方式 |
|-------|------|-----|---------|
| [开关1] | [位置] | [用途] | [方式] |

### 降级策略

[描述降级策略和触发条件]

### 限流配置

| 接口 | 限流值 | 策略 |
|-----|-------|-----|
| [接口1] | [值] | [策略] |

---

## 3. 高风险时段

| 时段 | 原因 | 注意事项 |
|-----|------|---------|
| [时段1] | [原因] | [注意事项] |

---

## 4. 故障排查

### 常用命令

```bash
# 查看日志
[命令]

# 检查服务状态
[命令]

# 查看资源使用
[命令]
```

### 常见问题

| 问题 | 现象 | 排查步骤 | 解决方案 |
|-----|------|---------|---------|
| [问题1] | [现象] | [步骤] | [方案] |

---

## 5. 历史故障

| 时间 | 故障描述 | 根因 | 解决方案 |
|-----|---------|------|---------|
| [时间] | [描述] | [根因] | [方案] |

---

## ❓ 待确认项

- [ ] 监控大盘链接？
- [ ] 值班联系方式？
- [ ] 升级流程？

---

## 📝 补充信息

[在此处填写补充信息]

---

*此文档由 system-onboarding skill 自动生成*
""",

    "quickstart": """# {project_name} 快速上手

> 阶段：Phase 3 - 实战上手
> 生成时间：{timestamp}

---

## 1. 环境搭建

### 前置要求

| 依赖 | 版本要求 | 检查命令 |
|-----|---------|---------|
| [依赖1] | [版本] | `[命令]` |

### 安装步骤

```bash
# 1. 克隆代码
git clone [repo-url]
cd [project-dir]

# 2. 安装依赖
[安装命令]

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 4. 初始化数据库
[初始化命令]

# 5. 启动服务
[启动命令]
```

### 常见问题

| 问题 | 解决方案 |
|-----|---------|
| [问题] | [方案] |

---

## 2. 核心入口

### 应用入口

| 文件 | 用途 | 启动命令 |
|-----|------|---------|
| `src/index.ts` | 主入口 | `npm start` |

### 测试

| 类型 | 命令 | 覆盖范围 |
|-----|------|---------|
| 单元测试 | `npm test` | [范围] |
| 集成测试 | `npm run test:integration` | [范围] |

---

## 3. 第一个任务

### 推荐任务

**任务**：[任务名称]

**描述**：[任务描述]

**相关文件**：
- `[文件1]` - [说明]

**步骤**：
1. [步骤1]
2. [步骤2]
3. [步骤3]

**验证方法**：[如何验证]

---

## 4. 开发规范

### 代码风格

- [风格说明]

### 提交规范

```
<type>(<scope>): <subject>

type: feat|fix|docs|style|refactor|test|chore
```

### 分支策略

- `main`: 生产分支
- `develop`: 开发分支
- `feature/*`: 功能分支

---

## 5. 学习资源

- [ ] README.md
- [ ] API文档
- [ ] 架构设计文档
- [ ] 内部Wiki

---

## ❓ 待确认项

- [ ] 开发环境权限申请流程？
- [ ] Code Review流程？
- [ ] 发布流程？

---

## 📝 补充信息

[在此处填写补充信息]

---

*此文档由 system-onboarding skill 自动生成*
""",

    "checklist": """# {project_name} 系统熟悉 Checklist

> 使用说明：完成一项后在 `[ ]` 中打 `x` 即可
> 生成时间：{timestamp}

---

## Phase 1: 业务学习（第1周）

### 1.1 行业与用户

- [ ] 了解系统所在行业的基本情况
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`
- [ ] 明确系统的目标用户
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`
- [ ] 了解日常用户规模及高峰期并发量
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`

### 1.2 业务价值

- [ ] 梳理系统的业务价值及核心指标
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`
- [ ] 了解系统未来的发展规划
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`

### 1.3 功能与流程

- [ ] 梳理系统的功能模块清单
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`
- [ ] 整理系统的领域概念与领域模型
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`
- [ ] 梳理 3～5 条关键业务流程
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`
- [ ] 了解系统的非功能性需求
  - AI分析：`___________`
  - 用户确认：`___________`
  - 对接人：`___________`

---

## Phase 2: 技术学习（第2-3周）

### 2.1 逻辑架构

- [ ] 梳理子系统/模块划分及相互关系
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 梳理对外上下游接口列表
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 用序列图还原关键业务流程实现
  - 结果：`___________`
  - 对接人：`___________`

### 2.2 开发架构

- [ ] 找到代码仓库地址，确认分支策略
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 理解包/模块划分方式与分层结构
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 记录使用的主要框架
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 记录使用的工具包
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 记录使用的中间件
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 记录依赖的平台或基础服务
  - 结果：`___________`
  - 对接人：`___________`

### 2.3 运行架构

- [ ] 了解系统正常QPS/峰值QPS
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 梳理与上下游系统的交互方式
  - 结果：`___________`
  - 对接人：`___________`

### 2.4 物理架构

- [ ] 了解系统发布部署流程及环境列表
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 了解机器数量及接入层架构
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 确认是否容器化
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 确认是否多机房部署
  - 结果：`___________`
  - 对接人：`___________`

### 2.5 数据架构

- [ ] 确认使用的关系型数据库类型
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 梳理核心表的E-R图
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 了解数据量级，确认是否分库分表
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 记录使用的NoSQL存储
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 梳理数据同步任务
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 了解大数据框架使用情况
  - 结果：`___________`
  - 对接人：`___________`

### 2.6 系统运维

- [ ] 了解系统高风险时段
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 梳理现有监控项与报警配置
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 了解排查问题的方式
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 了解紧急操作手段
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 回顾历史故障Case
  - 结果：`___________`
  - 对接人：`___________`
- [ ] 了解常见反馈问题
  - 结果：`___________`
  - 对接人：`___________`

---

## Phase 3: 实战上手（第4周起）

- [ ] 本地搭建开发环境，跑通主流程
  - 遇到的问题：`___________`
  - 解决方案：`___________`
  - 对接人：`___________`
- [ ] 阅读核心模块的单测/集成测试
  - 关键发现：`___________`
  - 对接人：`___________`
- [ ] 认领并完成一个小需求
  - 任务描述：`___________`
  - 涉及文件：`___________`
  - 学到的内容：`___________`
  - 对接人：`___________`
- [ ] 独立修复一个Bug
  - Bug描述：`___________`
  - 根因：`___________`
  - 修复方案：`___________`
  - 对接人：`___________`
- [ ] 识别并记录可优化/重构点
  - 优化点1：`___________`
  - 优化点2：`___________`
  - 对接人：`___________`
- [ ] 与TL对齐优化优先级
  - 结论：`___________`
  - 对接人：`___________`

---

## 思考框架

在学习过程中持续追问：

| 问题 | 我的思考 |
|------|---------|
| 为什么要这么设计？ | `___________` |
| 为什么选这个技术栈？ | `___________` |
| 是否有更好的编码方式？ | `___________` |
| 哪些地方存在性能隐患？ | `___________` |
| 如果让我重新设计？ | `___________` |

---

## 完成统计

- Phase 1 完成度：`__ / 9`
- Phase 2 完成度：`__ / 24`
- Phase 3 完成度：`__ / 6`
- **总完成度**：`__ / 39`

---

*此文档由 system-onboarding skill 自动生成*
"""
}


def generate_report(
    project_name: str,
    output_dir: str,
    phase: str = "all",
    status: dict = None
):
    """生成报告文件"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if status is None:
        status = {
            "business": "待填写",
            "tech": "待填写",
            "ops": "待填写",
            "quick": "待填写",
            "checklist": "待填写"
        }
    
    files_generated = []
    
    if phase in ["all", "readme"]:
        content = TEMPLATES["readme"].format(
            project_name=project_name,
            timestamp=timestamp,
            business_status=status.get("business", "待填写"),
            tech_status=status.get("tech", "待填写"),
            ops_status=status.get("ops", "待填写"),
            quick_status=status.get("quick", "待填写"),
            checklist_status=status.get("checklist", "待填写")
        )
        file_path = output_path / "README.md"
        file_path.write_text(content, encoding="utf-8")
        files_generated.append(str(file_path))
    
    if phase in ["all", "business"]:
        content = TEMPLATES["business"].format(
            project_name=project_name,
            timestamp=timestamp
        )
        file_path = output_path / "01-business-overview.md"
        file_path.write_text(content, encoding="utf-8")
        files_generated.append(str(file_path))
    
    if phase in ["all", "technical"]:
        content = TEMPLATES["technical"].format(
            project_name=project_name,
            timestamp=timestamp
        )
        file_path = output_path / "02-technical-architecture.md"
        file_path.write_text(content, encoding="utf-8")
        files_generated.append(str(file_path))
    
    if phase in ["all", "operations"]:
        content = TEMPLATES["operations"].format(
            project_name=project_name,
            timestamp=timestamp
        )
        file_path = output_path / "03-operations-guide.md"
        file_path.write_text(content, encoding="utf-8")
        files_generated.append(str(file_path))
    
    if phase in ["all", "quickstart"]:
        content = TEMPLATES["quickstart"].format(
            project_name=project_name,
            timestamp=timestamp
        )
        file_path = output_path / "04-quick-start.md"
        file_path.write_text(content, encoding="utf-8")
        files_generated.append(str(file_path))
    
    if phase in ["all", "checklist"]:
        content = TEMPLATES["checklist"].format(
            project_name=project_name,
            timestamp=timestamp
        )
        file_path = output_path / "checklist.md"
        file_path.write_text(content, encoding="utf-8")
        files_generated.append(str(file_path))
    
    return files_generated


def main():
    parser = argparse.ArgumentParser(
        description="生成系统熟悉报告"
    )
    parser.add_argument(
        "--project-name",
        default="目标系统",
        help="项目名称"
    )
    parser.add_argument(
        "--output-dir",
        default="./system-onboarding-report",
        help="输出目录"
    )
    parser.add_argument(
        "--phase",
        choices=["all", "business", "technical", "operations", "quickstart", "checklist"],
        default="all",
        help="生成哪个阶段的报告"
    )
    
    args = parser.parse_args()
    
    files = generate_report(
        project_name=args.project_name,
        output_dir=args.output_dir,
        phase=args.phase
    )
    
    print(f"✅ 已生成 {len(files)} 个文件：")
    for f in files:
        print(f"   - {f}")


if __name__ == "__main__":
    main()
