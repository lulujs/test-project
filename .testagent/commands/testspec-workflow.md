TestSpec 完整测试工作流 - 从需求到归档的一站式测试流程。

**输入**：可选择指定变更名称（例如，`/testspec:workflow user-login`）。如果省略，将在第一步询问。

**流程概览**

```
1. 新建测试工作 → 创建变更目录和 proposal.md
   ↓ [确认继续]
2. 需求分析 → 生成 requirements-analysis.md
   ↓ [选择测试类型]
   ┌──────────────────────────────────────────────────┐
   │  用户选择：功能测试 / 性能测试 / 两者都做        │
   └──────────────────────────────────────────────────┘
   │                          │                       │
   │ [仅功能测试]             │ [仅性能测试]          │ [两者都做]
   │                          │                       │
   │                          ▼                       ▼
   │                     P3 性能测试建模          P3 性能测试建模
   │                     → specs/perf-spec.md     → specs/perf-spec.md
   │                          │                       │
   │                          ▼                       ▼
   │                     P4 生成压测脚本          P4 生成压测脚本
   │                     → artifacts/perf-scripts/    → artifacts/perf-scripts/
   │                          │                       │
   │                     [用户执行压测]          [用户执行压测]
   │                          │                       │
   │                          ▼                       ▼
   │                     P5 性能监控与分析        P5 性能监控与分析
   │                     → perf-report.md         → perf-report.md
   │                          │                       │
   │                          ▼                       ▼
   │                     → 步骤 6（归档）         → 步骤 3（功能测试）
   ▼                                                  │
3. 编写测试点 → specs/testpoints.md  ◄────────────────┘
   ↓ [确认继续]
4. 生成测试用例 → 导出 Excel/XMind 到 artifacts/
   ↓ [用户执行测试并填写结果]
5. 生成测试报告 → 生成 report.md
   ↓ [确认继续]
6. 归档测试工作 → 移动到 archive/
```

---

## 步骤 1：新建测试工作

**目标**：创建测试变更目录并编写测试提案

### 执行

1. **确定变更名**
   - 如果用户已提供，使用该名称
   - 否则询问："您想要测试什么功能或模块？"
   - 将名称规范为 kebab-case（如：`user-login`）

2. **创建目录结构**
   ```bash
   mkdir -p testspec/changes/<name>/specs
   mkdir -p testspec/changes/<name>/artifacts
   ```

3. **编写 proposal.md**

   在 `testspec/changes/<name>/proposal.md` 创建：

   ```markdown
   # 测试提案：<标题>

   ## 被测对象
   - 功能/模块/版本：（简要描述）
   - 关联需求或 OpenSpec：（如有）路径或链接

   ## 测试目标
   - 为什么做这次测试（发布前验证、回归、新功能等）
   - 期望达成的结果（如：核心流程覆盖、接口契约验证）

   ## 范围概要
   - 在范围内：（一两句话）
   - 不在范围内：（如有）
   ```

### 输出

```
## ✓ 步骤 1 完成：测试工作已创建

**变更：** <name>
**位置：** testspec/changes/<name>/

### 已创建
- proposal.md（测试提案）
- specs/（测试点目录）
- artifacts/（产物目录）
```

### 确认继续

使用 **AskUserQuestion tool** 询问：

> **步骤 1 已完成。**
> 
> 已创建测试提案和目录结构。
> 
> **下一步：需求分析和梳理**
> 
> 选项：
> - `继续` - 进入步骤 2（需求分析）
> - `暂停` - 稍后继续
> - `修改` - 修改 proposal.md 后再继续

如果选择"继续"，进入步骤 2。否则停止并告知如何恢复。

---

## 步骤 2：需求分析和梳理

**目标**：生成需求分析文档，梳理可测项

### 执行

1. **读取上下文**
   - 读取 `testspec/changes/<name>/proposal.md`
   - 如果 proposal 中引用了需求文档，也读取该文档

2. **生成 requirements-analysis.md**

   在 `testspec/changes/<name>/requirements-analysis.md` 创建：

   ```markdown
   # 需求分析：<标题>

   ## 需求来源
   - 需求文档/PRD/用户故事：路径或摘要

   ## 功能与可测项拆解

   ### 功能模块 1
   - 可测项 1.1：描述
   - 可测项 1.2：描述

   ### 功能模块 2
   - 可测项 2.1：描述
   - 可测项 2.2：描述

   ## 边界与异常

   ### 边界值
   - 边界 1：最大值/最小值/空值等
   - 边界 2：...

   ### 异常场景
   - 异常 1：错误输入、网络异常等
   - 异常 2：...

   ### 依赖条件
   - 依赖 1：前置状态、外部服务等
   - 依赖 2：...

   ## 待澄清项
   - 问题 1：需与产品/开发确认的问题
   - 问题 2：...
   ```

### 输出

```
## ✓ 步骤 2 完成：需求分析已完成

**文件：** testspec/changes/<name>/requirements-analysis.md

### 分析内容
- 功能模块：X 个
- 可测项：Y 个
- 边界场景：Z 个
- 待澄清项：A 个
```

### 确认继续

使用 **AskUserQuestion tool** 询问：

> **步骤 2 已完成。**
> 
> 已完成需求分析，识别了 X 个功能模块和 Y 个可测项。
> 
> **下一步选择：**
> 
> 选项：
> - `功能测试` - 进入步骤 3（编写功能测试点）
> - `性能测试` - 进入步骤 P3（性能测试建模），完成后直接归档
> - `两者都做` - 先进行性能测试建模和分析，再进入功能测试流程
> - `暂停` - 稍后继续
> - `修改` - 修改 requirements-analysis.md 后再继续

如果选择"功能测试"，进入步骤 3。
如果选择"性能测试"，进入步骤 P3，完成性能分支后跳转到步骤 6（归档）。
如果选择"两者都做"，进入步骤 P3，完成性能分支后继续步骤 3（功能测试）。

---

## 步骤 P3：性能测试建模（可选分支）

**目标**：基于需求分析生成性能测试规格，将业务需求转化为可度量的负载模型

### 执行

1. **读取上下文**
   - 读取 `testspec/changes/<name>/requirements-analysis.md`（必须）
   - 读取 `testspec/changes/<name>/proposal.md`（了解业务背景）

2. **业务场景筛选**

   从需求分析中识别需要性能测试的场景：
   - **高频核心路径**：如登录、下单、支付、搜索
   - **高资源消耗点**：如大数据量查询、复杂计算、文件上传
   - **入口流量点**：系统对外的第一个触点（如网关、首页）

3. **构建负载模型**

   根据业务场景构建负载模型：
   - **单一模型**：针对某个具体接口的极限压力测试
   - **混合模型**：模拟真实用户行为（如：30% 浏览，50% 搜索，20% 下单）
   - **压力曲线**：阶梯压力、震荡压力、恒定压力

4. **生成 perf-spec.md**

   在 `testspec/changes/<name>/specs/perf-spec.md` 创建：

   ```markdown
   # 性能测试规格：<标题>

   ## 1. 压测目标
   - 验证系统在 X 并发下的稳定性
   - 关键链路：<引用需求分析中的可测项>

   ## 2. 负载模型 (Workload Model)
   | 接口名称 | 调用比例 | 目标 TPS | 响应时间要求 |
   |---------|---------|---------|-------------|
   | /api/v1/login | 20% | 200 | < 100ms |
   | /api/v1/search | 80% | 800 | < 300ms |

   ## 3. 资源规格
   - 压测机配置：8C 16G (x3)
   - 数据库状态：已铺底 500W 条记录
   - 缓存状态：冷启动/热加载

   ## 4. 判定标准 (SLA)
   - 核心链路 RT P99 < 500ms
   - CPU 利用率 < 70%
   - 无 OOM 或明显的内存泄漏
   ```

   详细模板见：`.kiro/skills/testspec-perf/reference/perf-spec-template.md`

### 输出

```
## ✓ 步骤 P3 完成：性能测试规格已生成

**文件：** testspec/changes/<name>/specs/perf-spec.md

### 性能建模内容
- 关键性能场景：X 个
- 负载模型类型：混合模型/单一模型
- 目标 TPS：Y/s
- 核心接口响应时间要求：< Z ms
```

### 确认继续

使用 **AskUserQuestion tool** 询问：

> **步骤 P3 已完成。**
> 
> 已生成性能测试规格，定义了负载模型和性能指标。
> 
> **下一步：生成压测脚本**
> 
> 选项：
> - `locust` - 生成 Locust 压测脚本（Python）
> - `k6` - 生成 K6 压测脚本（JavaScript，推荐）
> - `jmeter` - 生成 JMeter 压测脚本（JMX）
> - `暂停` - 稍后继续
> - `修改` - 修改 perf-spec.md 后再继续

选择工具后，进入步骤 P4（生成压测脚本）。

---

## 步骤 P4：生成压测脚本（性能测试分支）

**目标**：根据 perf-spec.md 生成可执行的压测脚本

### 执行

1. **读取性能规格**
   - 读取 `testspec/changes/<name>/specs/perf-spec.md`
   - 提取接口信息、负载模型、性能指标

2. **调用脚本生成器**

   根据用户选择的工具：

   **K6（推荐）：**
   ```bash
   python skills/testspec-perf-script/scripts/generate_k6.py \
     --spec-file testspec/changes/<name>/specs/perf-spec.md \
     --output testspec/changes/<name>/artifacts/perf-scripts/load_test.js
   ```

   **Locust：**
   ```bash
   python skills/testspec-perf-script/scripts/generate_locust.py \
     --spec-file testspec/changes/<name>/specs/perf-spec.md \
     --output testspec/changes/<name>/artifacts/perf-scripts/locust_test.py
   ```

   **JMeter：**
   ```bash
   python skills/testspec-perf-script/scripts/generate_jmeter.py \
     --spec-file testspec/changes/<name>/specs/perf-spec.md \
     --output testspec/changes/<name>/artifacts/perf-scripts/test_plan.jmx
   ```

### 输出

```
## ✓ 步骤 P4 完成：压测脚本已生成

**文件：** testspec/changes/<name>/artifacts/perf-scripts/
**工具：** K6 / Locust / JMeter

### 生成内容
- 压测脚本文件
- 包含负载模型和性能阈值
- 可直接执行
```

### 确认继续

使用 **AskUserQuestion tool** 询问：

> **步骤 P4 已完成。**
> 
> 压测脚本已生成。请执行压测并将结果文件放到 artifacts/ 目录下。
> 
> **执行方式示例：**
> - K6：`k6 run --out json=artifacts/k6-results.json load_test.js`
> - Locust：`locust -f locust_test.py --host=http://target --csv=artifacts/locust-stats`
> - JMeter：`jmeter -n -t test_plan.jmx -l artifacts/results.jtl`
> 
> **选项：**
> - `继续` - 我已完成压测执行，进入性能分析
> - `暂停` - 稍后继续（压测执行中）

如果选择"继续"，进入步骤 P5（性能监控与分析）。

---

## 步骤 P5：性能监控与分析（性能测试分支）

**目标**：解析压测结果，与 SLA 规格对比，生成性能分析报告

### 前置条件

- 已完成步骤 P3（性能测试建模）
- 已完成步骤 P4（生成压测脚本）
- 用户已执行压测并将结果文件放到 artifacts/ 目录

### 执行

1. **检测压测结果文件**

   按优先级检测以下文件：
   - `artifacts/k6-results.json`（K6 结果，推荐）
   - `artifacts/locust-stats.json`（Locust 结果）
   - `artifacts/results.jtl`（JMeter 结果）

   如果未找到结果文件，询问用户：
   - 是否已完成压测执行
   - 结果文件的具体路径
   - 或提供手动输入性能数据的选项

2. **读取性能规格**

   读取 `testspec/changes/<name>/specs/perf-spec.md`，提取：
   - 目标 TPS/RPS
   - 响应时间阈值（P95/P99）
   - 错误率限制
   - 资源利用率要求

3. **解析压测数据**

   根据检测到的文件格式，调用对应的分析脚本：

   **K6 结果分析（推荐）：**
   ```bash
   python skills/testspec-perf-analysis/scripts/analyze_k6_results.py \
     --spec-file testspec/changes/<name>/specs/perf-spec.md \
     --results-file testspec/changes/<name>/artifacts/k6-results.json \
     --output testspec/changes/<name>/perf-report.md
   ```

   **其他格式：**
   - Locust：解析 CSV 或 JSON 统计数据
   - JMeter：解析 JTL 文件

4. **SLA 对比分析**

   将实际指标与 perf-spec.md 中的目标进行对比：
   - 响应时间是否满足 P95/P99 要求
   - TPS 是否达到目标值
   - 错误率是否低于阈值
   - 资源利用率是否在合理范围

5. **质量门禁判定**

   - **PASS**：所有 P0 指标达标
   - **WARNING**：P1 指标不达标但 P0 达标
   - **FAIL**：任一 P0 指标不达标

6. **生成性能分析报告**

   在 `testspec/changes/<name>/perf-report.md` 创建：

   ```markdown
   # 性能测试分析报告：<标题>

   ## 执行概要
   - 执行时间：YYYY-MM-DD HH:MM:SS
   - 压测工具：K6 / Locust / JMeter
   - 测试环境：<环境信息>
   - 压测时长：X 分钟
   - 并发用户数：X

   ## 质量门禁结果

   ### 整体判定：✅ PASS / ⚠️ WARNING / ❌ FAIL
   - P0 指标：✅ 全部通过 / ❌ 存在不通过
   - P1 指标：✅ 全部通过 / ❌ 存在不通过
   - P2 指标：✅ 全部通过 / ❌ 存在不通过

   ## 性能指标对比

   ### 响应时间分析
   | 接口名称 | 目标 P95 | 实际 P95 | 目标 P99 | 实际 P99 | 状态 |
   |---------|---------|---------|---------|---------|------|
   | 用户登录 | < 100ms | 85ms | < 150ms | 120ms | ✅ PASS |
   | 状态检查 | < 50ms | 65ms | < 80ms | 95ms | ❌ FAIL |

   ### 吞吐量分析
   | 指标 | 目标值 | 实际值 | 达成率 | 状态 |
   |------|--------|--------|--------|------|
   | 总 TPS | 500/s | 480/s | 96% | ⚠️ WARNING |

   ### 错误率分析
   | 错误类型 | 目标值 | 实际值 | 状态 |
   |---------|--------|--------|------|
   | HTTP 4xx | < 0.1% | 0.05% | ✅ PASS |
   | HTTP 5xx | < 0.05% | 0.02% | ✅ PASS |
   | 总错误率 | < 0.1% | 0.07% | ✅ PASS |

   ## 性能瓶颈分析

   ### 响应时间分布
   - 90% 请求 < 100ms
   - 95% 请求 < 150ms
   - 99% 请求 < 300ms

   ### 系统资源使用
   - CPU 峰值：68%（目标 < 70%）✅
   - 内存峰值：75%（目标 < 80%）✅

   ## 优化建议

   ### 立即优化（P0）
   无

   ### 建议优化（P1）
   1. **状态检查接口优化**
      - 添加 Redis 缓存
      - 优化 SQL 查询
      - 预计提升：响应时间减少 30%

   ### 长期优化（P2）
   1. **数据库连接池调优**
   2. **负载均衡策略优化**

   ## 附录

   ### 测试数据统计
   - 总请求数：1,440,000
   - 成功请求：1,438,992
   - 失败请求：1,008
   - 平均响应时间：45ms
   ```

7. **生成结构化数据**

   同时生成 `perf-analysis.json` 用于 CI/CD 集成：

   ```json
   {
     "overall_status": "WARNING",
     "p0_passed": true,
     "p1_passed": false,
     "p2_passed": true,
     "failed_metrics": [
       {
         "interface": "状态检查",
         "metric": "p95_response_time",
         "expected": 50,
         "actual": 65,
         "priority": "P1"
       }
     ],
     "total_requests": 1440000,
     "interface_count": 3
   }
   ```

### 输出

```
## ✓ 步骤 P5 完成：性能分析报告已生成

**文件：** testspec/changes/<name>/perf-report.md
**结构化数据：** testspec/changes/<name>/perf-analysis.json

### 质量门禁结果
- 整体状态：✅ PASS / ⚠️ WARNING / ❌ FAIL
- P0 指标：通过/不通过
- 总请求数：X 个
- 平均响应时间：X ms

### 不达标项（如有）
- 接口名称：指标类型 - 目标值 vs 实际值
```

### 确认继续

根据步骤 2 中用户的选择决定下一步：

**如果用户选择了"性能测试"（仅性能）：**

使用 **AskUserQuestion tool** 询问：

> **步骤 P5 已完成。**
> 
> 性能分析报告已生成，质量门禁状态：[PASS/WARNING/FAIL]
> 
> **下一步：归档**
> 
> 选项：
> - `归档` - 归档性能测试工作
> - `暂停` - 稍后继续
> - `修改` - 修改 perf-report.md 后再继续

如果选择"归档"，跳转到步骤 6。

**如果用户选择了"两者都做"：**

使用 **AskUserQuestion tool** 询问：

> **步骤 P5 已完成。**
> 
> 性能分析报告已生成，质量门禁状态：[PASS/WARNING/FAIL]
> 
> **下一步：进入功能测试流程**
> 
> 选项：
> - `继续` - 进入步骤 3（编写功能测试点）
> - `暂停` - 稍后继续
> - `修改` - 修改 perf-report.md 后再继续

如果选择"继续"，进入步骤 3。

---

## 步骤 3：编写测试点

**目标**：生成测试点清单（要测什么的要点列表）

### 执行

1. **读取上下文**
   - 读取 `testspec/changes/<name>/proposal.md`
   - 读取 `testspec/changes/<name>/requirements-analysis.md`

2. **生成 testpoints.md**

   在 `testspec/changes/<name>/specs/testpoints.md` 创建：

   ```markdown
   # 测试点：<标题>

   ## 概述
   本变更要验证的范围和目标（一两段话）

   ## 测试点列表

   ### 功能模块 1
   - 测试点 1：简短描述要验证什么
   - 测试点 2：验收方向
   - 测试点 3：覆盖要点

   ### 功能模块 2
   - 测试点 4：...
   - 测试点 5：...

   ### 边界与异常
   - 边界点 1：...
   - 边界点 2：...
   - 异常点 1：...
   - 异常点 2：...
   ```

   **注意**：每条测试点是简短要点（1 行），不写详细步骤、预期结果、优先级。

### 输出

```
## ✓ 步骤 3 完成：测试点已生成

**文件：** testspec/changes/<name>/specs/testpoints.md

### 覆盖范围
- 功能测试点：X 个
- 边界测试点：Y 个
- 异常测试点：Z 个
- 总计：N 个测试点
```

### 确认继续

使用 **AskUserQuestion tool** 询问：

> **步骤 3 已完成。**
> 
> 已生成 N 个测试点，覆盖功能、边界和异常场景。
> 
> **下一步：生成测试用例**
> 
> 选项：
> - `excel` - 生成 Excel 格式测试用例
> - `xmind` - 生成 XMind 格式测试用例
> - `both` - 同时生成两种格式
> - `暂停` - 稍后继续
> - `修改` - 修改 testpoints.md 后再继续

如果选择格式，进入步骤 4。

---

## 步骤 4：生成测试用例

**目标**：将测试点展开为完整测试用例并导出

### 执行

1. **读取上下文**
   - 读取 `testspec/changes/<name>/specs/testpoints.md`
   - 读取 `testspec/changes/<name>/requirements-analysis.md`（用于优先级）
   - 读取 `testspec/changes/<name>/proposal.md`（用于背景）

2. **从测试点提取测试用例**

   将每个测试点展开为结构化测试用例：
   - 功能/模块
   - 用例名称
   - 类型：正向 / 负向 / 边界 / 异常
   - 前置条件
   - 测试步骤（详细操作步骤）
   - 预期结果
   - 优先级：P0 / P1 / P2

3. **生成 testcases.json**

   在 `testspec/changes/<name>/testcases.json` 创建临时文件：

   ```json
   [
     {
       "feature": "用户登录",
       "name": "正常登录-有效账号密码",
       "type": "正向",
       "preconditions": "系统已启动，用户已注册",
       "steps": "1. 打开登录页\n2. 输入正确账号密码\n3. 点击登录",
       "expected_result": "登录成功，跳转首页",
       "priority": "P0"
     }
   ]
   ```

4. **调用生成脚本**

   根据用户选择的格式：

   **Excel：**
   ```bash
   python .kilocode/skills/testspec-generate/scripts/generate_excel.py \
     --input testspec/changes/<name>/testcases.json \
     --output testspec/changes/<name>/artifacts/<name>_cases.xlsx
   ```

   **XMind：**
   ```bash
   python .kilocode/skills/testspec-generate/scripts/generate_xmind.py \
     --input testspec/changes/<name>/testcases.json \
     --output testspec/changes/<name>/artifacts/<name>_cases.xmind \
     --title "测试用例"
   ```

### 输出

```
## ✓ 步骤 4 完成：测试用例已生成

**生成的文件：**
- testspec/changes/<name>/artifacts/<name>_cases.xlsx
- testspec/changes/<name>/artifacts/<name>_cases.xmind

### 用例统计
- 总用例数：X 个
- 正向用例：A 个
- 负向用例：B 个
- 边界用例：C 个
- 异常用例：D 个

### 优先级分布
- P0（核心）：E 个
- P1（重要）：F 个
- P2（一般）：G 个
```

### 确认继续

使用 **AskUserQuestion tool** 询问：

> **步骤 4 已完成。**
> 
> 已生成 X 个测试用例并导出为 Excel/XMind 格式。
> 
> **下一步：执行测试并生成报告**
> 
> 请先执行测试并在 Excel 文件的「执行结果」列中填写结果（通过/失败/阻塞）。
> 
> 选项：
> - `继续` - 我已完成测试执行，生成测试报告
> - `暂停` - 稍后继续（测试执行中）

如果选择"继续"，进入步骤 5。

---

## 步骤 5：生成测试报告

**目标**：汇总测试执行结果，生成测试报告

### 执行

1. **收集执行结果**

   **优先从 Excel 读取：**

   检查 `testspec/changes/<name>/artifacts/*_cases.xlsx` 是否存在

   如果存在，执行脚本读取「执行结果」列：
   ```bash
   python .kilocode/skills/testspec-report/scripts/read_execution_results.py \
     --change-dir testspec/changes/<name>
   ```

   脚本输出 JSON：
   ```json
   {
     "total": 50,
     "passed": 45,
     "failed": 3,
     "blocked": 1,
     "not_executed": 1,
     "by_module": {
       "用户登录": {"total": 20, "passed": 18, "failed": 2}
     }
   }
   ```

   **如果 Excel 不存在或脚本失败：**
   - 询问用户提供执行结果
   - 或搭好报告结构，留待用户补充

2. **生成 report.md**

   在 `testspec/changes/<name>/report.md` 创建：

   ```markdown
   # 测试报告：<标题>

   ## 执行概要
   - 执行时间：YYYY-MM-DD ~ YYYY-MM-DD
   - 测试环境：（开发/测试/预发布环境）
   - 总用例数：X 个
   - 通过：Y 个
   - 失败：Z 个
   - 阻塞：A 个
   - 未执行：B 个

   ## 通过率与覆盖率

   ### 整体通过率
   - 通过率：Y/X = XX%

   ### 按模块通过率
   | 模块 | 总数 | 通过 | 失败 | 阻塞 | 通过率 |
   |------|------|------|------|------|--------|
   | 模块1 | 20 | 18 | 2 | 0 | 90% |

   ### 需求覆盖情况
   - 已覆盖需求：X 个
   - 未覆盖需求：Y 个（如有）

   ## 缺陷摘要

   ### 按严重程度
   - 严重（P0）：X 个
   - 一般（P1）：Y 个
   - 轻微（P2）：Z 个

   ### 缺陷列表
   1. [P0] 缺陷描述 - 影响范围
   2. [P1] 缺陷描述 - 影响范围

   ## 结论与建议

   ### 测试结论
   - 是否达到通过标准：是/否
   - 整体质量评估：优秀/良好/一般/较差

   ### 遗留风险
   - 风险点 1：描述及影响

   ### 后续建议
   - 建议 1：...
   ```

### 输出

```
## ✓ 步骤 5 完成：测试报告已生成

**文件：** testspec/changes/<name>/report.md

### 执行结果
- 总用例：X 个
- 通过率：XX%
- 缺陷数：Y 个（P0: A, P1: B, P2: C）

### 测试结论
- 是否达到通过标准：是/否
- 整体质量评估：优秀/良好/一般/较差
```

### 确认继续

使用 **AskUserQuestion tool** 询问：

> **步骤 5 已完成。**
> 
> 测试报告已生成，通过率 XX%，发现 Y 个缺陷。
> 
> **下一步：归档测试工作**
> 
> 选项：
> - `继续` - 归档测试工作到 archive/
> - `暂停` - 稍后归档
> - `修改` - 修改 report.md 后再归档

如果选择"继续"，进入步骤 6。

---

## 步骤 6：归档测试工作

**目标**：将测试工作移动到归档目录

### 执行

1. **检查完成状态**

   检查以下文件是否存在：
   - `proposal.md` ✓
   - `requirements-analysis.md` ✓
   - `specs/perf-spec.md` ✓（如果执行了性能测试分支）
   - `perf-report.md` ✓（如果执行了性能分析）
   - `artifacts/perf-scripts/*` ✓（如果生成了压测脚本）
   - `specs/testpoints.md` ✓（如果执行了功能测试分支）
   - `artifacts/*_cases.xlsx` 或 `*_cases.xmind` ✓（如果生成了测试用例）
   - `report.md` ✓（如果执行了功能测试报告）

   如果有缺失，显示警告但允许继续。

2. **确定归档名称**

   使用当前日期：`YYYY-MM-DD-<name>`

   示例：`2025-02-11-user-login`

3. **检查目标是否已存在**

   如果 `testspec/changes/archive/YYYY-MM-DD-<name>/` 已存在：
   - 提示用户重命名或删除现有归档
   - 停止执行

4. **执行归档**

   ```bash
   mkdir -p testspec/changes/archive
   mv testspec/changes/<name> testspec/changes/archive/YYYY-MM-DD-<name>
   ```

### 输出

```
## ✓ 步骤 6 完成：测试工作已归档

**变更：** <name>
**归档至：** testspec/changes/archive/YYYY-MM-DD-<name>/

### 归档内容
- proposal.md
- requirements-analysis.md
- specs/perf-spec.md（如有）
- perf-report.md（如有）
- perf-analysis.json（如有）
- artifacts/perf-scripts/（如有）
- specs/testpoints.md（如有）
- artifacts/<name>_cases.xlsx（如有）
- artifacts/<name>_cases.xmind（如有）
- report.md（如有）
- testcases.json（如有）

---

## 🎉 TestSpec 工作流完成

**完整流程已完成：**
1. ✓ 新建测试工作
2. ✓ 需求分析和梳理
P3. ✓ 性能测试建模（如有）
P4. ✓ 生成压测脚本（如有）
P5. ✓ 性能监控与分析（如有）
3. ✓ 编写测试点（如有）
4. ✓ 生成测试用例（如有）
5. ✓ 生成测试报告（如有）
6. ✓ 归档测试工作

测试工作已完成并归档。可以开始新的测试工作（使用 `/testspec:workflow`）。
```

---

## 恢复中断的工作流

如果工作流在某个步骤暂停，可以从该步骤恢复：

- **从步骤 2 开始**：`/testspec:workflow <name> --from analysis`
- **从步骤 P3 开始**：`/testspec:workflow <name> --from perf`
- **从步骤 P4 开始**：`/testspec:workflow <name> --from perf-script`
- **从步骤 P5 开始**：`/testspec:workflow <name> --from perf-analysis`
- **从步骤 3 开始**：`/testspec:workflow <name> --from points`
- **从步骤 4 开始**：`/testspec:workflow <name> --from generate`
- **从步骤 5 开始**：`/testspec:workflow <name> --from report`
- **从步骤 6 开始**：`/testspec:workflow <name> --from archive`

检测已完成的步骤：
- 如果 `proposal.md` 存在 → 步骤 1 已完成
- 如果 `requirements-analysis.md` 存在 → 步骤 2 已完成
- 如果 `specs/perf-spec.md` 存在 → 步骤 P3 已完成
- 如果 `artifacts/perf-scripts/*` 存在 → 步骤 P4 已完成
- 如果 `perf-report.md` 存在 → 步骤 P5 已完成
- 如果 `specs/testpoints.md` 存在 → 步骤 3 已完成
- 如果 `artifacts/*_cases.*` 存在 → 步骤 4 已完成
- 如果 `report.md` 存在 → 步骤 5 已完成

---

## 依赖

- **Python 3.x**
- **openpyxl**（用于 Excel 生成和读取）：
  ```bash
  pip install openpyxl
  ```

---

## 护栏

- 每个步骤完成后必须等待用户确认才能继续
- 使用 **AskUserQuestion tool** 进行确认，提供明确的选项
- 允许用户在任何步骤暂停或修改
- 如果用户选择"修改"，等待用户完成修改后再询问是否继续
- 如果用户选择"暂停"，告知如何恢复工作流
- 自动检测已完成的步骤，避免重复执行
- 在归档前检查所有必需文件，如有缺失给出警告
- 每个步骤的输出应清晰显示进度和下一步选项
