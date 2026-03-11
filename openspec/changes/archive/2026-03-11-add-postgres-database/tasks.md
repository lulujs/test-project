## 1. 环境准备

- [ ] 1.1 添加数据库依赖到 requirements.txt (SQLAlchemy, psycopg2-binary, bcrypt, PyYAML)
- [ ] 1.2 创建 docker-compose.yaml 配置 PostgreSQL 服务
- [ ] 1.3 启动 PostgreSQL 容器并验证连接
- [ ] 1.4 创建数据库配置文件 database.yaml

## 2. 数据库层实现

- [ ] 2.1 创建 SQLAlchemy 实体类 (UserEntity, OrderEntity, OrderItemEntity)
- [ ] 2.2 创建数据库连接管理模块 (db/connection.py)
- [ ] 2.3 创建 Session 依赖注入 (db/session.py)
- [ ] 2.4 实现自动创建表 (Base.metadata.create_all)

## 3. 数据仓储层实现

- [ ] 3.1 创建 UserRepository 类实现用户 CRUD 操作
- [ ] 3.2 创建 OrderRepository 类实现订单 CRUD 操作
- [ ] 3.3 实现事务管理确保数据一致性
- [ ] 3.4 添加密码哈希功能 (bcrypt)

## 4. 路由层改造

- [ ] 4.1 修改 users.py 路由使用 UserRepository
- [ ] 4.2 修改 orders.py 路由使用 OrderRepository (如需创建)
- [ ] 4.3 更新依赖注入添加数据库 session
- [ ] 4.4 测试用户查询接口 /api/users/{user_id}
- [ ] 4.5 测试订单查询接口 /api/users/{user_id}/orders

## 5. 测试与验证

- [ ] 5.1 验证数据库连接正常
- [ ] 5.2 插入测试数据到 user 表
- [ ] 5.3 插入测试数据到 order 和 order_items 表
- [ ] 5.4 验证用户查询返回数据库数据
- [ ] 5.5 验证订单查询返回数据库数据
- [ ] 5.6 清理 mock_data.py 中的内存数据引用

## 6. 文档与清理

- [ ] 6.1 更新 README 添加数据库启动说明
- [ ] 6.2 添加数据库配置示例到 .env.example
- [ ] 6.3 验证 docker-compose.yaml 可正常启动
