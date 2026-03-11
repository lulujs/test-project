## Context

当前电商业务需要快速搭建后台管理系统，用于用户和订单查询。现有开发方式需要连接真实数据库，开发周期较长。本项目旨在创建一个轻量级的电商后台管理系统，使用 mock 数据模拟数据库返回，无需真实数据库连接即可快速验证业务流程。

## Goals / Non-Goals

**Goals:**
- 创建基于 Python 的电商后台管理系统
- 实现用户查询接口 (`GET /api/users/{user_id}`)
- 实现用户订单查询接口 (`GET /api/users/{user_id}/orders`)
- 使用 mock 数据模拟数据库返回
- 提供 RESTful API 风格的接口设计

**Non-Goals:**
- 不实现用户注册、登录认证功能
- 不实现订单创建、更新、删除功能
- 不连接真实数据库
- 不部署到生产环境

## Decisions

### 1. 选择 FastAPI 框架

**决策**: 使用 FastAPI 作为 Web 框架

**理由**:
- FastAPI 原生支持 OpenAPI (Swagger) 文档自动生成
- 异步支持，性能优秀
- 类型提示支持好，代码可维护性强
- 请求参数验证内置

**备选方案**:
- Flask: 轻量但需要更多手动配置
- Django: 功能完整但过于重量级

### 2. Mock 数据存储方案

**决策**: 使用内存字典存储 mock 数据

**理由**:
- 简单直接，无需额外依赖
- 适合演示和快速开发
- 数据持久化不是本次需求

### 3. 项目结构

**决策**: 采用模块化项目结构

```
ecommerce_backend/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI 应用入口
│   ├── routes/
│   │   ├── __init__.py
│   │   └── users.py     # 用户相关路由
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py      # 用户数据模型
│   │   └── order.py     # 订单数据模型
│   └── data/
│       ├── __init__.py
│       └── mock_data.py # Mock 数据
├── requirements.txt
└── README.md
```

## Risks / Trade-offs

- [风险] Mock 数据量有限 →  Mitigation: 提供足够演示的示例数据
- [风险] 内存存储重启后数据丢失 →  Mitigation: 本次为演示项目，不涉及此问题
- [风险] 缺乏错误处理 →  Mitigation: 实现基本的 HTTP 404/500 错误处理
