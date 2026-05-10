---
name: testspec
description: TestSpec 工作流 - 通过子任务编排完成从需求到归档的完整测试流程
mode: orchestrator
---

# TestSpec 工作流

基于 Orchestrator 模式的 TestSpec 完整测试工作流，通过 6 个子任务编排，每个任务对应一个 skill，完成后询问用户确认再继续。

## 工作流概览

```
Task 1: 新建测试工作 (testspec-new)
   ↓ [用户确认]
Task 2: 需求分析 (testspec-analysis)
   ↓ [用户选择测试类型]
   ├─→ [仅功能测试] → Task 3
   ├─→ [仅性能测试] → Task P3
   └─→ [两者都做] → Task P3 → [完成后] → Task 3
   
[功能测试分支]
Task 3: 编写测试点 (testspec-points)
   ↓ [用户确认]
Task 4: 生成测试用例 (testspec-generate)
   ↓ [用户执行测试]
Task 5: 生成测试报告 (testspec-report)
   ↓ [用户确认]
Task 6: 归档测试工作 (testspec-archive)

[性能测试分支]
Task P3: 性能测试建模 (testspec-perf)
   ↓ [用户选择工具]
Task P4: 生成压测脚本 (testspec-perf-script)
   ↓ [用户执行压测]
Task P5: 性能监控与分析 (testspec-perf-analysis)
   ↓ [用户选择]
   ├─→ [归档] → Task 6
   └─→ [继续功能测试] → Task 3
```

---

## 输入参数

- **变更名称**（可选）：如果用户提供了变更名（如 `user-login`），则直接使用；否则在 Task 1 中询问。

---

## Task 1: 新建测试工作

### 任务描述
创建测试变更目录和 proposal.md，关联需求文档。

### 使用 Skill
`testspec-new`

### 执行模式
`architect` - 需要架构思维来设计测试提案和目录结构

### 任务目标
1. 确定变更名称（如果用户未提供，询问用户）
2. 创建目录结构：`testspec/changes/<name>/`、`specs/`、`artifacts/`
3. 生成 `proposal.md`，包含：
   - 被测对象
   - 关联需求文档
   - 测试目标
   - 范围概要

### 产物
- `testspec/changes/<name>/proposal.md`
- `testspec/changes/<name>/specs/`（空目录）
- `testspec/changes/<name>/artifacts/`（空目录）

### 完成标准
- proposal.md 已创建且包含必要字段
- 目录结构完整

### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task 1 完成：测试工作已创建

变更名称：<name>
位置：testspec/changes/<name>/

已创建：
- proposal.md（测试提案）
- specs/（测试点目录）
- artifacts/（产物目录）

下一步：需求分析和梳理

是否继续执行 Task 2？
选项：
- 继续 - 进入需求分析
- 修改 - 修改 proposal.md 后再继续
- 暂停 - 稍后继续
```

---

## Task 2: 需求分析和梳理

### 任务描述
生成需求分析文档，梳理可测项、边界与异常。

### 使用 Skill
`testspec-analysis`

### 执行模式
`architect` - 需要架构思维来分析需求并生成结构化文档

### ⚠️ 重要约束
**本任务只生成 requirements-analysis.md，不要自动触发后续任务！**

完成本任务后，必须返回 orchestrator 让用户确认，再继续执行下一个任务。

### 依赖
- Task 1 完成
- `proposal.md` 存在

### 任务目标
1. 读取 `proposal.md` 和关联的需求文档
2. 生成 `requirements-analysis.md`，包含：
   - 需求来源
   - 功能与可测项拆解
   - 边界与异常
   - 待澄清项

### 产物
- `testspec/changes/<name>/requirements-analysis.md`

### 完成标准
- requirements-analysis.md 已创建
- 包含功能拆解、边界、异常分析
- **不自动调用 testspec-points 或 testspec-generate**

### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task 2 完成：需求分析已完成

文件：testspec/changes/<name>/requirements-analysis.md

分析内容：
- 功能模块：X 个
- 可测项：Y 个
- 边界场景：Z 个
- 待澄清项：A 个

下一步：选择测试类型

请选择测试类型：
- 功能测试 - 进入功能测试流程（Task 3: 编写测试点）
- 性能测试 - 进入性能测试流程（Task P3: 性能测试建模）
- 两者都做 - 先完成功能测试，再进行性能测试
- 修改 - 修改 requirements-analysis.md 后再继续
- 暂停 - 稍后继续
```

---

## 性能测试分支（如果用户选择性能测试）

### Task P3: 性能测试建模

#### 任务描述
生成性能测试规格说明文档，定义性能指标和测试场景。

#### 使用 Skill
`testspec-perf`

#### 执行模式
`architect` - 需要架构思维来设计性能测试模型

#### 依赖
- Task 2 完成
- `requirements-analysis.md` 存在
- 用户选择了性能测试

#### 任务目标
1. 读取 `proposal.md` 和 `requirements-analysis.md`
2. 生成 `specs/perf-spec.md`，包含：
   - 性能测试目标
   - 关键性能指标（响应时间、吞吐量、并发数等）
   - 测试场景定义
   - 负载模型
   - 成功标准

#### 产物
- `testspec/changes/<name>/specs/perf-spec.md`

#### 完成标准
- perf-spec.md 已创建
- 包含明确的性能指标和测试场景

#### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task P3 完成：性能测试建模已完成

文件：testspec/changes/<name>/specs/perf-spec.md

性能测试规格：
- 测试场景：X 个
- 关键指标：Y 个
- 目标并发数：Z
- 预期响应时间：< A ms

下一步：生成性能测试脚本

请选择性能测试工具：
- k6 - 生成 k6 脚本（推荐，现代化工具）
- jmeter - 生成 JMeter 脚本（传统工具）
- locust - 生成 Locust 脚本（Python 工具）
- all - 生成所有格式
- 修改 - 修改 perf-spec.md 后再继续
- 暂停 - 稍后继续
```

---

### Task P4: 生成性能测试脚本

#### 任务描述
根据性能测试规格生成可执行的性能测试脚本。

#### 使用 Skill
`testspec-perf-script`

#### 执行模式
`code` - 执行脚本生成工具

#### 依赖
- Task P3 完成
- `specs/perf-spec.md` 存在
- 用户选择的工具（k6/jmeter/locust）

#### 任务目标
1. 读取 `specs/perf-spec.md`
2. 调用生成脚本：
   - k6: `python .kilocode/skills/testspec-perf-script/scripts/generate_k6.py`
   - JMeter: `python .kilocode/skills/testspec-perf-script/scripts/generate_jmeter.py`
   - Locust: `python .kilocode/skills/testspec-perf-script/scripts/generate_locust.py`
3. 输出到 `artifacts/perf-scripts/`

#### 产物
- `testspec/changes/<name>/artifacts/perf-scripts/<name>_perf.js`（k6）
- `testspec/changes/<name>/artifacts/perf-scripts/<name>_perf.jmx`（JMeter）
- `testspec/changes/<name>/artifacts/perf-scripts/<name>_perf.py`（Locust）

#### 完成标准
- 性能测试脚本已生成
- 脚本包含所有定义的测试场景

#### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task P4 完成：性能测试脚本已生成

生成的脚本：
- testspec/changes/<name>/artifacts/perf-scripts/<name>_perf.*

脚本内容：
- 测试场景：X 个
- API 端点：Y 个
- 负载配置：已设置

下一步：执行性能测试并分析结果

请先执行性能测试：
- k6: k6 run <name>_perf.js
- JMeter: jmeter -n -t <name>_perf.jmx -l results.jtl
- Locust: locust -f <name>_perf.py

完成测试后选择：
- 继续 - 我已完成性能测试，生成分析报告
- 暂停 - 稍后继续（测试执行中）
```

---

### Task P5: 性能监控与分析

#### 任务描述
分析性能测试结果，生成性能测试报告。

#### 使用 Skill
`testspec-perf-analysis`

#### 执行模式
`code` - 需要分析测试结果数据

#### 依赖
- Task P4 完成
- 用户已执行性能测试
- 测试结果文件存在

#### 任务目标
1. 读取性能测试结果文件
2. 调用分析脚本：
   ```bash
   python .kilocode/skills/testspec-perf-analysis/scripts/analyze_k6_results.py --change-dir testspec/changes/<name>
   ```
3. 生成 `perf-report.md`，包含：
   - 性能测试概要
   - 关键指标分析（响应时间、吞吐量、错误率）
   - 性能瓶颈识别
   - 优化建议

#### 产物
- `testspec/changes/<name>/perf-report.md`

#### 完成标准
- perf-report.md 已创建
- 包含详细的性能分析和建议

#### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task P5 完成：性能测试分析已完成

文件：testspec/changes/<name>/perf-report.md

性能测试结果：
- 平均响应时间：X ms
- P95 响应时间：Y ms
- 吞吐量：Z req/s
- 错误率：A%

性能评估：
- 是否达到性能目标：是/否
- 发现的性能瓶颈：B 个
- 优化建议：C 条

下一步选择：
- 功能测试 - 继续进行功能测试流程（Task 3）
- 归档 - 仅性能测试，直接归档（Task 6）
- 修改 - 修改 perf-report.md 后再继续
- 暂停 - 稍后继续
```

---

## Task 3: 编写测试点（功能测试）

### 任务描述
生成测试点清单（要测什么的要点列表）。

### 使用 Skill
`testspec-points`

### 执行模式
`code` - 需要分析和生成测试点内容

### ⚠️ 重要约束
**本任务只生成 specs/testpoints.md，不要自动触发后续任务！**

完成本任务后，必须返回 orchestrator 让用户确认格式选择，再继续执行下一个任务。

### 依赖
- Task 2 完成
- `requirements-analysis.md` 存在

### 任务目标
1. 读取 `proposal.md` 和 `requirements-analysis.md`
2. 生成 `specs/testpoints.md`，包含：
   - 概述
   - 测试点列表（简短要点，不含详细步骤）
   - 按功能模块分组

### 产物
- `testspec/changes/<name>/specs/testpoints.md`

### 完成标准
- testpoints.md 已创建
- 测试点覆盖功能、边界、异常场景
- **不自动调用 testspec-generate**

### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task 3 完成：测试点已生成

文件：testspec/changes/<name>/specs/testpoints.md

覆盖范围：
- 功能测试点：X 个
- 边界测试点：Y 个
- 异常测试点：Z 个
- 总计：N 个测试点

下一步：生成测试用例

请选择生成格式：
- excel - 生成 Excel 格式
- xmind - 生成 XMind 格式
- both - 同时生成两种格式
- 修改 - 修改 testpoints.md 后再继续
- 暂停 - 稍后继续
```

---

## Task 4: 生成测试用例

### 任务描述
将测试点展开为完整测试用例并导出为 Excel/XMind。

### 使用 Skill
`testspec-generate`

### 执行模式
`code` - 执行脚本生成文件和数据转换

### 依赖
- Task 3 完成
- `specs/testpoints.md` 存在
- 用户选择的格式（excel/xmind/both）

### 任务目标
1. 读取 `specs/testpoints.md`
2. 将测试点展开为结构化测试用例（JSON）
3. 调用生成脚本：
   - Excel: `python .kilocode/skills/testspec-generate/scripts/generate_excel.py`
   - XMind: `python .kilocode/skills/testspec-generate/scripts/generate_xmind.py`
4. 输出到 `artifacts/`

### 产物
- `testspec/changes/<name>/artifacts/<name>_cases.xlsx`（如果选择 Excel）
- `testspec/changes/<name>/artifacts/<name>_cases.xmind`（如果选择 XMind）
- `testspec/changes/<name>/testcases.json`（临时文件）

### 完成标准
- 测试用例文件已生成
- 文件可正常打开

### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task 4 完成：测试用例已生成

生成的文件：
- testspec/changes/<name>/artifacts/<name>_cases.xlsx
- testspec/changes/<name>/artifacts/<name>_cases.xmind

用例统计：
- 总用例数：X 个
- 正向用例：A 个
- 负向用例：B 个
- 边界用例：C 个
- 异常用例：D 个

优先级分布：
- P0（核心）：E 个
- P1（重要）：F 个
- P2（一般）：G 个

下一步：执行测试并生成报告

请先执行测试并在 Excel 文件的「执行结果」列中填写结果（通过/失败/阻塞）。

完成测试后选择：
- 继续 - 我已完成测试执行，生成测试报告
- 暂停 - 稍后继续（测试执行中）
```

---

## Task 5: 生成测试报告

### 任务描述
汇总测试执行结果，生成测试报告。

### 使用 Skill
`testspec-report`

### 执行模式
`code` - 需要分析测试结果并生成报告

### 依赖
- Task 4 完成
- 用户已执行测试并填写结果

### 任务目标
1. 从 Excel 读取执行结果：
   ```bash
   python .kilocode/skills/testspec-report/scripts/read_execution_results.py --change-dir testspec/changes/<name>
   ```
2. 生成 `report.md`，包含：
   - 执行概要
   - 通过率与覆盖率
   - 缺陷摘要
   - 结论与建议

### 产物
- `testspec/changes/<name>/report.md`

### 完成标准
- report.md 已创建
- 包含执行结果统计和结论

### 用户确认
使用 `ask_followup_question` 询问：

```
✓ Task 5 完成：测试报告已生成

文件：testspec/changes/<name>/report.md

执行结果：
- 总用例：X 个
- 通过率：XX%
- 缺陷数：Y 个（P0: A, P1: B, P2: C）

测试结论：
- 是否达到通过标准：是/否
- 整体质量评估：优秀/良好/一般/较差

下一步：归档测试工作

是否继续执行 Task 6？
选项：
- 继续 - 归档测试工作到 archive/
- 修改 - 修改 report.md 后再归档
- 暂停 - 稍后归档
```

---

## Task 6: 归档测试工作

### 任务描述
将测试工作移动到归档目录。

### 使用 Skill
`testspec-archive`

### 执行模式
`code` - 执行文件移动和目录管理操作

### 依赖
- Task 5 完成
- 所有必需文件已创建

### 任务目标
1. 检查完成状态（proposal.md、requirements-analysis.md、testpoints.md、测试用例、report.md）
2. 确定归档名称：`YYYY-MM-DD-<name>`
3. 移动目录：`testspec/changes/<name>` → `testspec/changes/archive/YYYY-MM-DD-<name>`

### 产物
- `testspec/changes/archive/YYYY-MM-DD-<name>/`（包含所有文件）

### 完成标准
- 目录已移动到 archive/
- 原目录不再存在

### 最终输出
```
✓ Task 6 完成：测试工作已归档

变更：<name>
归档至：testspec/changes/archive/YYYY-MM-DD-<name>/

归档内容：
- proposal.md
- requirements-analysis.md
- specs/testpoints.md
- artifacts/<name>_cases.xlsx
- artifacts/<name>_cases.xmind
- report.md
- testcases.json

---

🎉 TestSpec Orchestrator 工作流完成

完整流程已完成：
1. ✓ 新建测试工作
2. ✓ 需求分析和梳理
3. ✓ 编写测试点
4. ✓ 生成测试用例
5. ✓ 生成测试报告
6. ✓ 归档测试工作

测试工作已完成并归档。可以开始新的测试工作。
```

---

## 使用方式

### 启动工作流
```
/testspec:orchestrator [变更名称]
```

示例：
- `/testspec:orchestrator user-login` - 指定变更名
- `/testspec:orchestrator` - 启动后询问变更名

### 恢复中断的工作流

如果工作流在某个任务暂停，可以从该任务恢复：

功能测试流程：
- **从 Task 2 开始**：`/testspec:orchestrator <name> --from task2`
- **从 Task 3 开始**：`/testspec:orchestrator <name> --from task3`
- **从 Task 4 开始**：`/testspec:orchestrator <name> --from task4`
- **从 Task 5 开始**：`/testspec:orchestrator <name> --from task5`
- **从 Task 6 开始**：`/testspec:orchestrator <name> --from task6`

性能测试流程：
- **从 Task P3 开始**：`/testspec:orchestrator <name> --from taskP3`
- **从 Task P4 开始**：`/testspec:orchestrator <name> --from taskP4`
- **从 Task P5 开始**：`/testspec:orchestrator <name> --from taskP5`

自动检测已完成的任务：
- 如果 `proposal.md` 存在 → Task 1 已完成
- 如果 `requirements-analysis.md` 存在 → Task 2 已完成
- 如果 `specs/testpoints.md` 存在 → Task 3 已完成
- 如果 `artifacts/*_cases.*` 存在 → Task 4 已完成
- 如果 `report.md` 存在 → Task 5 已完成
- 如果 `specs/perf-spec.md` 存在 → Task P3 已完成
- 如果 `artifacts/perf-scripts/*` 存在 → Task P4 已完成
- 如果 `perf-report.md` 存在 → Task P5 已完成

---

## 依赖

### Python 环境
- Python 3.x

### Python 包
```bash
pip install openpyxl
```

### Skills
- testspec-new
- testspec-analysis
- testspec-points
- testspec-generate
- testspec-report
- testspec-archive
- testspec-perf（性能测试建模）
- testspec-perf-script（性能测试脚本生成）
- testspec-perf-analysis（性能测试分析）

---

## 护栏

1. **任务间确认**：每个任务完成后必须等待用户确认才能继续
2. **使用 ask_followup_question**：在每个任务完成后询问用户，提供明确选项
3. **禁止自动串联**：技能执行完成后必须返回 orchestrator，不得自动调用其他技能
   - testspec-analysis 不得自动调用 testspec-points
   - testspec-points 不得自动调用 testspec-generate
   - 每个任务必须独立完成并返回
4. **允许修改**：用户可以在任何任务后选择修改产物
5. **允许暂停**：用户可以在任何任务后暂停，稍后恢复
6. **自动检测进度**：启动时检测已完成的任务，避免重复执行
7. **文件检查**：在归档前检查所有必需文件，如有缺失给出警告
8. **清晰的进度显示**：每个任务输出应显示当前进度和下一步选项
9. **强制用户确认**：即使技能输出中包含后续步骤的提示，也必须先返回用户确认

---

## 任务编排示例

### 使用 new_task 工具

**重要原则**：每个 new_task 调用必须独立完成，执行完技能后必须返回 orchestrator 让用户确认。

```python
# Task 1: 新建测试工作
new_task(
    description="创建测试变更目录和 proposal.md",
    skill="testspec-new",
    mode="architect",
    context={"change_name": user_provided_name or "询问用户"}
)

# 等待 Task 1 完成
# 使用 ask_followup_question 询问用户是否继续

# Task 2: 需求分析
# ⚠️ 关键：不要在 message 中包含后续任务的指令
new_task(
    description="生成需求分析文档",
    skill="testspec-analysis",
    mode="architect",
    context={"change_dir": f"testspec/changes/{name}"}
)

# 等待 Task 2 完成
# 使用 ask_followup_question 询问用户选择测试类型（功能测试/性能测试/两者都做）
# ⚠️ 不要自动执行后续任务，必须等待用户选择

# === 如果用户选择性能测试 ===

# Task P3: 性能测试建模
new_task(
    description="生成性能测试规格说明文档",
    skill="testspec-perf",
    mode="architect",
    context={"change_dir": f"testspec/changes/{name}"}
)

# 等待 Task P3 完成
# 使用 ask_followup_question 询问用户选择性能测试工具（k6/jmeter/locust/all）

# Task P4: 生成性能测试脚本
new_task(
    description="根据性能测试规格生成测试脚本",
    skill="testspec-perf-script",
    mode="code",
    context={"change_dir": f"testspec/changes/{name}", "tool": user_selected_tool}
)

# 等待 Task P4 完成，用户执行性能测试
# 使用 ask_followup_question 询问用户是否继续

# Task P5: 性能监控与分析
new_task(
    description="分析性能测试结果并生成报告",
    skill="testspec-perf-analysis",
    mode="code",
    context={"change_dir": f"testspec/changes/{name}"}
)

# 等待 Task P5 完成
# 使用 ask_followup_question 询问用户：继续功能测试 或 归档（仅性能测试）
# ⚠️ 如果用户选择"两者都做"，应该先完成性能测试，再继续功能测试

# === 如果用户选择功能测试（或从性能测试继续） ===

# Task 3: 编写测试点
new_task(
    description="生成测试点清单",
    skill="testspec-points",
    mode="code",
    context={"change_dir": f"testspec/changes/{name}"}
)

# 等待 Task 3 完成
# 使用 ask_followup_question 询问用户选择格式（excel/xmind/both）
# ⚠️ 不要自动执行 Task 4，必须等待用户选择格式

# Task 4: 生成测试用例
new_task(
    description="将测试点展开为测试用例并导出",
    skill="testspec-generate",
    mode="code",
    context={"change_dir": f"testspec/changes/{name}", "format": user_selected_format}
)

# 等待 Task 4 完成，用户执行测试
# 使用 ask_followup_question 询问用户是否继续

# Task 5: 生成测试报告
new_task(
    description="汇总测试执行结果并生成报告",
    skill="testspec-report",
    mode="code",
    context={"change_dir": f"testspec/changes/{name}"}
)

# 等待 Task 5 完成
# 使用 ask_followup_question 询问用户是否继续

# Task 6: 归档测试工作
new_task(
    description="将测试工作移动到归档目录",
    skill="testspec-archive",
    mode="code",
    context={"change_dir": f"testspec/changes/{name}"}
)
```

---

## 注意事项

1. **模式选择**：
   - `architect` 模式：需要架构思维和设计能力（Task 1, 2）
   - `code` 模式：执行脚本或文件操作（Task 4, 6）

2. **上下文传递**：
   - 每个任务需要知道变更目录路径
   - Task 4 需要知道用户选择的格式
   - Task 5 需要等待用户完成测试执行

3. **错误处理**：
   - 如果脚本执行失败，提示用户检查依赖
   - 如果文件不存在，提示用户先完成前置任务
   - 如果用户输入无效，重新询问

4. **用户体验**：
   - 每个确认点提供清晰的选项
   - 显示当前进度和剩余步骤
   - 允许用户随时暂停和恢复
