## Context

当前电商后端系统使用内存中的 mock 数据（`app/data/mock_data.py`）提供用户和订单查询接口。这种实现方式存在以下问题：
- 数据无法持久化，重启服务后数据丢失
- 无法支持多实例部署和数据共享
- 无法满足生产环境的数据管理需求

系统当前使用 FastAPI + Pydantic，需要引入数据库层支持持久化存储。

## Goals / Non-Goals

**Goals:**
- 使用 PostgreSQL 数据库替换内存 mock 数据
- 通过 Docker 容器运行 PostgreSQL，实现开箱即用
- 设计合理的数据库 schema，支持用户和订单业务
- 实现数据仓储层，抽象数据库操作
- 保持现有 API 接口不变，平滑迁移

**Non-Goals:**
- 不实现用户认证和权限管理
- 不实现订单创建和更新功能（仅查询）
- 不实现数据迁移工具
- 不部署到 Kubernetes 等容器编排平台

## Decisions

### 1. 数据库选择：PostgreSQL
- **选择理由**：功能完善、支持复杂查询、JSON 类型、ACID 事务
- **替代方案**：MySQL（功能类似，但 PostgreSQL 在复杂查询和扩展性上更好）
- **容器化**：使用官方 PostgreSQL Docker 镜像

### 2. ORM 框架：SQLAlchemy 2.0
- **选择理由**：Python 生态最成熟的 ORM，支持异步、类型安全
- **替代方案**：Django ORM（功能强大但重量级）、Peewee（轻量但功能有限）
- **版本**：使用 SQLAlchemy 2.0，拥抱新的查询 API

### 3. 数据库连接池：SQLAlchemy Pool
- **选择理由**：内置连接池支持，无需额外依赖
- **配置**：最小 5 个连接，最大 20 个连接

### 4. 数据库配置管理
- **选择理由**：使用 YAML 配置文件，与 openspec 规范保持一致
- **替代方案**：环境变量（不适合复杂配置）

### 5. User 表设计
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    password_hash VARCHAR(255) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_status ON users(status);
```

### 6. Order 表设计
```sql
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    order_number VARCHAR(50) UNIQUE NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_order_number ON orders(order_number);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_created_at ON orders(created_at);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL,
    product_name VARCHAR(200) NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL
);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
```

### 7. 目录结构设计
```
ecommerce_backend/
├── app/
│   ├── config/
│   │   └── database.yaml          # 数据库配置
│   ├── db/
│   │   ├── __init__.py
│   │   ├── connection.py         # 数据库连接管理
│   │   └── session.py            # Session 依赖
│   ├── models/
│   │   ├── user.py               # Pydantic 模型
│   │   └── order.py              # Pydantic 模型
│   ├── entities/                  # SQLAlchemy ORM 实体
│   │   ├── __init__.py
│   │   ├── user_entity.py
│   │   └── order_entity.py
│   ├── repositories/              # 数据仓储层
│   │   ├── __init__.py
│   │   ├── user_repository.py
│   │   └── order_repository.py
│   ├── routes/
│   │   ├── users.py              # 更新为使用 repository
│   │   └── orders.py
│   └── data/
│       └── mock_data.py          # 保留用于参考，可删除
├── docker-compose.yaml            # PostgreSQL 服务
├── Dockerfile                     # 应用容器（可选）
└── requirements.txt               # 添加数据库依赖
```

## Risks / Trade-offs

- **[风险] 数据迁移复杂性** → 初期不迁移历史数据，新表从空开始
- **[风险] 连接池耗尽** → 配置合理的连接数，设置超时
- **[风险] SQL 注入** → 使用 SQLAlchemy 参数化查询，避免原始 SQL
- **[权衡] 异步 vs 同步** → 保持同步实现以简化迁移，后续可升级为异步

## Migration Plan

1. **准备阶段**
   - 添加依赖到 requirements.txt
   - 创建数据库配置文件
   - 定义 SQLAlchemy 实体类

2. **实现阶段**
   - 实现数据库连接管理
   - 实现 UserRepository 和 OrderRepository
   - 更新路由层使用 repository

3. **部署阶段**
   - 使用 docker-compose 启动 PostgreSQL
   - 执行数据库初始化脚本创建表
   - 验证 API 功能正常

4. **清理阶段**
   - 移除 mock_data.py 中的数据（可选保留参考）
   - 更新 README 文档
