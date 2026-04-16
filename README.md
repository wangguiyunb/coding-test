# 程序员面试题挑战游戏

一个基于 Vue 3 + FastAPI 的程序员面试答题挑战应用，支持多种游戏模式、实时 PK 对战和等级系统。

## 功能特性

- 🎮 **多种游戏模式**: 练习模式、挑战模式、PK 对战
- 📚 **丰富题库**: 涵盖算法、数据库、前端、后端、计算机网络、操作系统等 7 大类，共 210+ 道题目
- 🏆 **等级系统**: 从实习生到架构师，8 个等级晋升
- 📊 **排行榜**: 总分榜、PK 胜场榜、等级榜
- ⚡ **实时对战**: WebSocket 支持的实时 PK 对战
- 🎨 **分享海报**: 答题结果可生成分享图片

## 项目结构

```
coding-test/
├── backend/                 # FastAPI 后端
│   ├── data/               # 数据文件
│   │   ├── questions.json  # 题库 (210+ 题目)
│   │   └── coding_test.db  # SQLite 数据库
│   ├── routers/            # API 路由
│   │   ├── user.py         # 用户接口
│   │   ├── question.py     # 题目接口
│   │   ├── answer.py       # 答题接口
│   │   ├── leaderboard.py  # 排行榜接口
│   │   └── pk.py           # PK 对战接口
│   ├── models.py           # 数据模型
│   ├── database.py         # 数据库配置
│   ├── main.py             # 应用入口
│   ├── tests/              # 测试文件 (29 个测试用例)
│   └── requirements.txt    # Python 依赖
│
└── frontend/               # Vue 3 前端
│   ├── src/
│   │   ├── views/          # 页面组件
│   │   │   ├── Login.vue   # 登录页
│   │   │   ├── Home.vue    # 主页
│   │   │   ├── Game.vue    # 答题页
│   │   │   ├── Result.vue  # 结果页
│   │   │   ├── Leaderboard.vue # 排行榜
│   │   │   └── PK.vue      # PK 对战
│   │   ├── components/     # 公共组件
│   │   ├── store/          # Pinia 状态管理
│   │   ├── api/            # API 调用
│   │   └── assets/styles/  # 样式文件
│   ├── package.json        # Node 依赖
│   └── vite.config.ts      # Vite 配置
```

## 快速开始

### 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # macOS/Linux

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:3000 开始使用。

### 运行测试

```bash
cd backend
source venv/bin/activate
pytest tests/test_api.py -v
```

## API 接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/user/login` | POST | 用户登录/注册 |
| `/api/user/stats/{id}` | GET | 获取用户统计 |
| `/api/questions` | GET | 获取题目列表 |
| `/api/questions/{id}` | GET | 获取单个题目 |
| `/api/answer` | POST | 提交答案 |
| `/api/leaderboard` | GET | 获取排行榜 |
| `/api/pk/create` | POST | 创建 PK 房间 |
| `/api/pk/room/{id}` | GET | 获取房间状态 |

## 等级系统

| 等级 | 分数阈值 | 图标 |
|------|----------|------|
| 实习生 | 0 | 🌱 |
| 初级工程师 | 500 | 🌿 |
| 中级工程师 | 1500 | 🌳 |
| 高级工程师 | 3000 | 🏠 |
| 技术专家 | 5000 | 🏛️ |
| 架构师 | 8000 | 👑 |
| 技术总监 | 12000 | ⚡ |
| CTO | 20000 | 🌟 |

## 技术栈

### 后端
- FastAPI - Python Web 框架
- SQLAlchemy - ORM
- SQLite - 数据库
- WebSocket - 实时通信
- pytest - 测试框架

### 前端
- Vue 3 - JavaScript 框架
- Pinia - 状态管理
- Vue Router - 路由
- TypeScript - 类型支持
- Vite - 构建工具

## License

MIT