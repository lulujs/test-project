---
name: testspec-perf-script
description: TestSpec 压测脚本生成 - 根据性能测试规格（perf-spec.md）生成可执行的压测脚本。当用户要生成压测脚本、或执行 testspec-perf-script 时使用。支持 Locust、JMeter、K6 等格式，输出到 artifacts/perf-scripts/ 目录。
---

# testspec-perf-script：压测脚本生成

## 职责

读取当前变更的 `specs/perf-spec.md`（性能测试规格），根据用户指定的格式生成可执行的压测脚本，输出到当前变更的 `artifacts/perf-scripts/` 目录。

## 当前变更目录

- 若用户指定了变更名，使用 `testspec/changes/<name>/`。
- 若未指定且项目下仅有一个非归档变更目录，则默认使用该目录。
- 若有多个未归档变更，询问用户要对哪一个执行。

## 支持的压测工具

- **Locust**：Python 脚本（推荐，易于编写和维护）
- **JMeter**：JMX 配置文件
- **K6**：JavaScript 脚本
- **Gatling**：Scala 脚本（基础支持）

## 执行步骤

1. **确定当前变更目录**（按上规则）
2. **读取性能规格**：读取 `specs/perf-spec.md`（必须存在）
3. **解析负载模型**：提取接口、调用比例、目标 TPS、响应时间要求
4. **生成脚本**：根据用户选择的工具生成对应格式的压测脚本
5. **输出到 artifacts/perf-scripts/**

### 脚本生成命令

**Locust：**
```bash
python skills/testspec-perf-script/scripts/generate_locust.py \
  --spec-file testspec/changes/<name>/specs/perf-spec.md \
  --output testspec/changes/<name>/artifacts/perf-scripts/locust_test.py
```

**K6：**
```bash
python skills/testspec-perf-script/scripts/generate_k6.py \
  --spec-file testspec/changes/<name>/specs/perf-spec.md \
  --output testspec/changes/<name>/artifacts/perf-scripts/k6_test.js
```

**JMeter：**
```bash
python skills/testspec-perf-script/scripts/generate_jmeter.py \
  --spec-file testspec/changes/<name>/specs/perf-spec.md \
  --output testspec/changes/<name>/artifacts/perf-scripts/jmeter_test.jmx
```

### 生成的脚本特性

**Locust 脚本特性：**
- 基于权重的接口调用分配
- 自动处理登录认证和 token 管理
- 用户行为模拟（思考时间）
- 包含运行命令建议

**K6 脚本特性：**
- 内置压力曲线配置（stages）
- 自定义性能指标监控
- 响应时间和错误率阈值设置
- 支持环境变量配置

**JMeter 脚本特性：**
- 完整的 JMX 配置文件
- 权重控制器实现负载分配
- 响应断言和响应时间断言
- 自动生成用户数据文件（users.csv）
- 包含汇总报告和结果树监听器

## 产物

- `testspec/changes/<name>/artifacts/perf-scripts/locust_test.py`（Locust）
- `testspec/changes/<name>/artifacts/perf-scripts/k6_test.js`（K6）
- `testspec/changes/<name>/artifacts/perf-scripts/jmeter_test.jmx`（JMeter）
- `testspec/changes/<name>/artifacts/perf-scripts/users.csv`（JMeter 用户数据文件）

## 运行方式

### Locust
```bash
# Web UI 模式
locust -f locust_test.py --host=http://localhost:8080

# 命令行模式
locust -f locust_test.py --host=http://localhost:8080 -u 500 -r 10 -t 300s --headless
```

### K6
```bash
# 基本运行
k6 run k6_test.js

# 指定参数
k6 run --vus 500 --duration 300s k6_test.js

# 环境变量
k6 run --env BASE_URL=http://your-api.com k6_test.js
```

### JMeter
```bash
# GUI 模式（开发调试）
jmeter -t jmeter_test.jmx

# 命令行模式（正式压测）
jmeter -n -t jmeter_test.jmx -l results.jtl -JUSERS=500 -JDURATION=600
```