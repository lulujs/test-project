---
name: testspec-analysis
description: TestSpec 需求分析和梳理 - 生成或更新 requirements-analysis.md。当用户要做需求分析、梳理可测项、或执行 testspec analysis 时使用。在当前变更目录下产出 requirements-analysis.md（需求拆解、边界与异常、待澄清项），对应流程中的「需求分析和梳理」。
---

# testspec-analysis：需求分析和梳理

## 职责

在当前 TestSpec 变更目录下生成或更新 `requirements-analysis.md`，完成需求分析与可测项梳理，对应流程中的「需求分析和梳理」步骤。

## 当前变更目录

- 若用户指定了变更名，使用 `testspec/changes/<name>/`。
- 若未指定且项目下仅有一个非归档变更目录（即 `testspec/changes/` 下仅有一个非 `archive` 的子目录），则默认使用该目录。
- 若有多个未归档变更，询问用户要对哪一个执行。

## 执行步骤

1. **确定当前变更目录**（按上规则）。
2. **读取上下文**：若存在 `proposal.md`，可读取以保持与提案一致。
3. **生成或更新 requirements-analysis.md**：在变更目录下写入 `requirements-analysis.md`，内容包含：
   - 需求来源：需求文档/PRD/用户故事路径或摘要
   - 功能与可测项拆解：按功能或模块列出可测点
   - 边界与异常：关键边界、异常输入、依赖条件
   - 待澄清项：需与产品/开发确认的问题（如有）
   - 模板与字段说明见：`.kilocode/skills/testspec-analysis/reference/requirements-analysis-template.md`。

4. **告知用户**：文件路径及下一步可执行「测试点」或 testspec-points。

## 产物

- `testspec/changes/<name>/requirements-analysis.md`
