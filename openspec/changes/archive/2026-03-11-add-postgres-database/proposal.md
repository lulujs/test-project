## Why

当前电商后端系统使用内存中的 mock 数据模拟用户和订单数据，无法持久化数据且无法支持多实例部署。将数据层替换为 PostgreSQL 数据库，实现数据的持久化存储，为后续业务扩展奠定基础。

## What Changes

- 引入 PostgreSQL 数据库作为数据存储后端
- 使用 Docker 容器运行 PostgreSQL 服务
- 创建 user 表和 order 表，包含完整的业务字段
- 实现数据库连接池和 CRUD 操作
- 移除 mock_data.py 中的内存数据
- 更新数据模型层使用 SQLAlchemy ORM

## Capabilities

### New Capabilities
- `database-schema`: 定义 user 和 order 表的数据库 schema，包含所有必要字段和索引
- `database-connection`: 数据库连接配置管理，支持连接池
- `user-repository`: 用户数据仓储层，实现用户的增删改查
- `order-repository`: 订单数据仓储层，实现订单的增删改查

### Modified Capabilities
- `user-query`: 修改为从数据库读取用户数据，而非 mock 数据
- `order-query`: 修改为从数据库读取订单数据，而非 mock 数据

## Impact

- 新增依赖：SQLAlchemy、psycopg2-binary、数据库连接池
- 配置文件：database.yaml 用于数据库连接配置
- Docker 配置：docker-compose.yaml 用于启动 PostgreSQL
- 现有代码：models、routes 需要适配新的数据库操作
- 测试：需要更新测试用例使用测试数据库
