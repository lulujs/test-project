## 1. 项目初始化

- [x] 1.1 创建项目目录结构 `ecommerce_backend/`
- [x] 1.2 创建 `requirements.txt` 并添加 FastAPI、uvicorn 依赖
- [x] 1.3 创建 Python 包初始化文件 `app/__init__.py`

## 2. 数据模型定义

- [x] 2.1 创建用户数据模型 `app/models/user.py`
- [x] 2.2 创建订单数据模型 `app/models/order.py`
- [x] 2.3 创建模型包初始化文件 `app/models/__init__.py`

## 3. Mock 数据实现

- [x] 3.1 创建 mock 数据模块 `app/data/mock_data.py`
- [x] 3.2 添加至少 5 个 mock 用户数据
- [x] 3.3 添加至少 10 个 mock 订单数据
- [x] 3.4 创建数据模块初始化文件 `app/data/__init__.py`

## 4. API 路由实现

- [x] 4.1 创建用户路由模块 `app/routes/users.py`
- [x] 4.2 实现 GET `/api/users/{user_id}` 端点
- [x] 4.3 实现 GET `/api/users/{user_id}/orders` 端点
- [x] 4.4 添加用户不存在和订单为空的处理逻辑
- [x] 4.5 创建路由包初始化文件 `app/routes/__init__.py`

## 5. 应用入口

- [x] 5.1 创建 FastAPI 应用入口 `app/main.py`
- [x] 5.2 注册路由到应用
- [x] 5.3 配置 API 文档

## 6. 测试与验证

- [x] 6.1 启动 FastAPI 开发服务器
- [x] 6.2 验证用户查询接口 `/api/users/1`
- [x] 6.3 验证订单查询接口 `/api/users/1/orders`
- [x] 6.4 验证用户不存在场景 (404)
- [x] 6.5 验证空订单列表场景
