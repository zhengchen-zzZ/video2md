# 技术学习阶段详细指南

> **时间建议**：第 2～3 周  
> **核心目标**：理解系统"怎么设计、怎么运行、怎么维护"

---

## 五视图分析框架

### 2.1 逻辑架构分析

**关注点**：模块划分、接口定义、领域模型细化

**AI执行**：
- [ ] 使用 `lsp_symbols` 获取各模块符号概览
- [ ] 分析 import/require 依赖关系
- [ ] 识别核心接口/抽象类
- [ ] 绘制模块依赖图

**工具使用**：
```typescript
// 获取符号概览
lsp_symbols(filePath="src/index.ts", scope="document")

// 搜索接口定义
grep pattern="(interface|abstract class|protocol)" 
  include="*.ts,*.java,*.go,*.py"

// 分析依赖关系
grep pattern="(import|require|from|use)"
```

**输出模板**：
```markdown
## 逻辑架构

### 子系统/模块划分
\`\`\`
[模块层次图]
├── core/          # 核心业务
├── api/           # API层
├── infrastructure/ # 基础设施
└── shared/        # 共享模块
\`\`\`

### 核心接口
| 接口名 | 位置 | 职责 | 实现数 |
|-------|------|-----|-------|
| [接口1] | [文件:行] | [职责] | [N] |

### 关键序列图
[2-3个核心流程的序列描述]
```

---

### 2.2 开发架构分析

**关注点**：代码结构、框架选型、中间件、第三方依赖

**AI执行**：
- [ ] 读取 package.json / pom.xml / go.mod / Cargo.toml
- [ ] 读取 tsconfig.json / .eslintrc / checkstyle.xml 等配置
- [ ] 分析目录结构和分层方式
- [ ] 识别使用的中间件

**工具使用**：
```typescript
// 读取依赖配置
read(filePath="package.json")
read(filePath="go.mod")

// 分析目录结构
glob(pattern="src/*")

// 识别框架
grep pattern="(spring|express|fastapi|django|react|vue)"
```

**输出模板**：
```markdown
## 开发架构

### 语言与运行时
- **主要语言**：[TypeScript/Java/Go/Python...]
- **运行时版本**：[Node 18/JDK 17/Go 1.21...]

### 主要框架
| 类型 | 框架 | 版本 | 用途 |
|-----|------|-----|-----|
| Web框架 | [框架名] | [版本] | [用途] |
| ORM | [框架名] | [版本] | [用途] |

### 工具库
| 库名 | 用途 | 使用频率 |
|-----|------|---------|

### 中间件
| 类型 | 产品 | 用途 |
|-----|------|-----|
| 消息队列 | [RabbitMQ/Kafka] | [用途] |
| 缓存 | [Redis/Memcached] | [用途] |
| 搜索 | [ES/Solr] | [用途] |

### 代码结构
\`\`\`
[目录树及说明]
\`\`\`
```

---

### 2.3 运行架构分析

**关注点**：并发能力、同步/异步通信、线程模型

**AI执行**：
- [ ] 搜索 async/await, Promise, goroutine, thread 相关代码
- [ ] 分析消息队列使用方式
- [ ] 识别定时任务/调度器
- [ ] 分析连接池配置

**工具使用**：
```typescript
// 搜索异步模式
grep pattern="(async|await|Promise|goroutine|go func)"
grep pattern="(subscribe|consume|listener)"

// 搜索定时任务
grep pattern="(cron|schedule|timer|interval)"
```

**输出模板**：
```markdown
## 运行架构

### 并发模型
- **主要模式**：[事件循环/线程池/协程]
- **并发安全机制**：[锁/CAS/Channel]

### 通信方式
| 交互类型 | 方式 | 协议 | 场景 |
|---------|------|-----|-----|
| 同步调用 | [HTTP/RPC] | [协议] | [场景] |
| 异步消息 | [MQ类型] | [协议] | [场景] |

### 定时任务
| 任务名 | 调度规则 | 功能 |
|-------|---------|-----|

### 性能配置
- **QPS估算**：[从配置推断]
- **超时设置**：[各层超时]
```

---

### 2.4 物理架构分析

**关注点**：部署方式、机器规模、高可用策略

**AI执行**：
- [ ] 读取 Dockerfile, docker-compose.yml
- [ ] 读取 Kubernetes 配置（deployment, service, configmap）
- [ ] 读取 CI/CD 配置（.github/workflows, Jenkinsfile）
- [ ] 分析环境配置（.env.example, config/）

**工具使用**：
```typescript
// 读取部署配置
glob(pattern="**/Dockerfile*")
glob(pattern="**/docker-compose*.yml")
glob(pattern="**/*.yaml") // k8s configs

// 读取CI配置
glob(pattern=".github/workflows/*.yml")
glob(pattern="**/Jenkinsfile")
```

**输出模板**：
```markdown
## 物理架构

### 部署方式
- **容器化**：[Docker/K8s/无]
- **编排工具**：[K8s/Docker Compose/无]

### 环境列表
| 环境 | 用途 | 访问方式 |
|-----|------|---------|
| dev | 开发 | [说明] |
| test | 测试 | [说明] |
| staging | 预发 | [说明] |
| prod | 生产 | [说明] |

### 高可用策略
- **多实例**：[是/否]
- **多机房**：[是/否]
- **容灾方案**：[描述]

### CI/CD
- **构建工具**：[Jenkins/GitHub Actions/...]
- **部署流程**：[描述]
```

---

### 2.5 数据架构分析

**关注点**：存储选型、数据模型、数据流转

**AI执行**：
- [ ] 读取数据库配置和连接字符串
- [ ] 分析 schema/migration 文件
- [ ] 搜索 ORM model 定义
- [ ] 识别缓存使用模式

**工具使用**：
```typescript
// 搜索数据库配置
grep pattern="(mysql|postgres|mongodb|redis|elasticsearch)"
  include="*.json,*.yaml,*.env*,*.toml"

// 搜索模型定义
glob(pattern="**/models/**")
glob(pattern="**/entities/**")
glob(pattern="**/schema/**")

// 搜索数据迁移
glob(pattern="**/migrations/**")
```

**输出模板**：
```markdown
## 数据架构

### 存储选型
| 类型 | 产品 | 用途 | 数据量级 |
|-----|------|-----|---------|
| 关系型 | [MySQL/PG] | [主业务数据] | [估算] |
| 缓存 | [Redis] | [热点数据] | [估算] |
| 搜索 | [ES] | [全文检索] | [估算] |

### 核心表结构
\`\`\`sql
[主要表的DDL或ER图]
\`\`\`

### 数据流转
- **写入路径**：[描述]
- **读取路径**：[描述]
- **同步任务**：[描述]

### 分库分表
- **是否分库分表**：[是/否]
- **分片策略**：[描述]
```

---

### 2.6 系统运维分析

**关注点**：高风险时段、监控报警、应急手段、历史坑

**AI执行**：
- [ ] 搜索日志配置（log4j, winston, zap）
- [ ] 搜索监控相关代码（metrics, prometheus, datadog）
- [ ] 搜索 feature flag / circuit breaker / rate limiter
- [ ] 读取 CHANGELOG, TODO, FIXME 注释

**工具使用**：
```typescript
// 搜索日志配置
grep pattern="(logger|logging|log4j|winston|zap)"

// 搜索监控
grep pattern="(prometheus|datadog|metrics|trace)"

// 搜索应急手段
grep pattern="(circuit.?breaker|rate.?limit|feature.?flag|toggle)"

// 搜索TODO/FIXME
grep pattern="(TODO|FIXME|HACK|XXX)"
```

**输出模板**：
```markdown
## 系统运维

### 监控告警
- **日志框架**：[框架名]
- **日志位置**：[路径]
- **监控工具**：[Prometheus/Datadog/...]
- **链路追踪**：[Jaeger/Zipkin/...]

### 应急手段
| 手段 | 实现位置 | 用途 |
|-----|---------|-----|
| 开关配置 | [文件:行] | [用途] |
| 降级策略 | [文件:行] | [用途] |
| 限流 | [文件:行] | [用途] |

### 已知问题
| 类型 | 描述 | 位置 |
|-----|------|-----|
| TODO | [描述] | [文件:行] |
| FIXME | [描述] | [文件:行] |

### 高风险时段
[从代码或文档推断]
```

---

## 完整 Checklist（可打印版）

### 2.1 逻辑架构
- [ ] 梳理子系统/模块划分及相互关系
- [ ] 梳理对外上下游接口列表
- [ ] 用序列图还原关键业务流程实现

### 2.2 开发架构
- [ ] 找到代码仓库地址，确认分支策略
- [ ] 理解包/模块划分方式与分层结构
- [ ] 记录使用的主要框架
- [ ] 记录使用的工具包
- [ ] 记录使用的中间件
- [ ] 记录依赖的平台或基础服务

### 2.3 运行架构
- [ ] 了解系统正常QPS/峰值QPS
- [ ] 梳理与上下游系统的交互方式

### 2.4 物理架构
- [ ] 了解系统发布部署流程及环境列表
- [ ] 了解机器数量及接入层架构
- [ ] 确认是否容器化
- [ ] 确认是否多机房部署

### 2.5 数据架构
- [ ] 确认使用的关系型数据库类型
- [ ] 梳理核心表的E-R图
- [ ] 了解数据量级，确认是否分库分表
- [ ] 记录使用的NoSQL存储
- [ ] 梳理数据同步任务
- [ ] 了解大数据框架使用情况

### 2.6 系统运维
- [ ] 了解系统高风险时段
- [ ] 梳理现有监控项与报警配置
- [ ] 了解排查问题的方式
- [ ] 了解紧急操作手段
- [ ] 回顾历史故障Case
- [ ] 了解常见反馈问题

---

## 第 2～3 周产出物

- [ ] **技术架构文档**
  - 五视图概要
  - 关键代码路径说明
- [ ] **运维手册初稿**
  - 监控指标清单
  - 应急操作指南
