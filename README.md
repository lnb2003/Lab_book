# 智能实验室预约系统

面向高校实验室的预约与管理平台。学生可以浏览实验室、提交预约，并通过智能助手查询规则或准备预约。管理员可以维护实验室与设备、审核预约和管理用户。

## 项目声明

本项目根据 B 站教学视频学习编写，并在学习的基础上结合个人想法进行了修改和扩展。感谢原视频作者的教学分享。

学习视频：[B 站教学视频（BV13hbP6zEUd）](https://www.bilibili.com/video/BV13hbP6zEUd)

![系统首页，个人信息已遮挡](docs/images/home.png)

> 首页截图来自实际运行页面，姓名和账号区域已遮挡。截图已裁去包含预约人信息的表格。

## 功能概览

| 使用场景 | 功能 |
| --- | --- |
| 学生 | 浏览开放实验室与设备，提交预约，查看和取消符合条件的预约 |
| 管理员 | 管理实验室、设备与用户，审核预约 |
| 智能助手 | 检索实验室知识文档、查询数据库中的实验室和设备，确认后调用预约工具 |
| 系统 | JWT 登录认证、分页查询、预约时间与冲突校验、预约过期扫描 |

## 系统架构

![系统架构图](docs/images/architecture.svg)

前端使用 Vue 3、TypeScript、Element Plus、Pinia 和 Vue Router。后端使用 FastAPI、SQLAlchemy 和 MySQL。智能体通过 LangGraph 编排模型与工具调用，使用 SSE 将状态和文本增量传给前端。知识库使用 Sentence Transformers 生成向量，并通过 Chroma 检索 Markdown 文档。

## 设计思路

- **业务与智能体分层**。预约规则集中在后端服务层，页面和智能体工具均调用业务服务。
- **检索与数据库分工**。规则文档通过向量检索获取，实验室与设备的实时信息从关系数据库查询。
- **确认后提交**。智能体提示词要求先复述实验室、日期和时段，得到用户确认后才调用创建预约工具。预约提交后仍需管理员审核。
- **流式交互**。前端通过 Fetch 读取 SSE 事件，展示工具调用状态和逐步生成的回答。Pinia 在路由切换期间保留对话。

## 预约流程

```mermaid
flowchart TD
    A[用户提出预约需求] --> B[智能体查询日期和实验室或设备]
    B --> C[复述预约信息]
    C --> D{用户确认?}
    D -->|修改或取消| B
    D -->|确认| E[调用预约服务]
    E --> F{业务校验通过?}
    F -->|否| G[返回错误信息]
    F -->|是| H[创建待审核预约]
    H --> I[管理员审核]
```

## 页面与演示

### 知识库问答

智能助手检索开放时间和预约规则文档，并整理回答。

![真实知识库对话截图，账号区域已遮挡](docs/images/ai-knowledge.png)

[观看知识库问答演示（WebM）](docs/images/knowledge-demo.webm)

### 智能体预约

助手查询实验室和日期，展示预约信息并等待确认。以下截图停在确认环节，演示采集时未提交预约。

![真实预约确认截图，账号区域已遮挡](docs/images/ai-booking.png)

[观看预约确认流程演示（WebM）](docs/images/agent-booking-demo.webm)

> 视频由真实页面截图编排而成，用于展示关键步骤。模型回答和工具结果可能随数据与配置变化。

## 本地运行

### 环境准备

- Python 3.11 或更高版本，并确保依赖支持所用版本
- MySQL 数据库
- Node.js 满足 frontend/package.json 中的 engines 要求，使用 pnpm
- 可用的大模型服务及 API Key，首次运行知识库时需能够下载嵌入模型

### 1. 启动后端

在 backend 目录创建虚拟环境并安装依赖。

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

创建 `backend/.env`，按自己的环境填写。下面仅为示例，密钥需自行生成或申请。

```dotenv
DATABASE_URL=mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/lab_book?charset=utf8mb4
JWT_SECRET_KEY=替换为随机生成的长密钥
LLM_API_KEY=替换为自己的模型服务密钥
LLM_BASE_URL=替换为模型服务的兼容接口地址
LLM_MODEL=替换为模型名称
```

先在 MySQL 中创建数据库，并确保账号有建表权限。应用启动时会创建缺失的数据表。

```powershell
uvicorn app.main:app --reload
```

接口文档位于 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)。

### 2. 启动前端

在另一个终端执行。

```powershell
cd frontend
pnpm install
pnpm dev
```

打开 [http://localhost:5173](http://localhost:5173)。Vite 开发服务器会将 `/api` 和 `/uploads` 请求代理到本机 8000 端口。如需修改地址，可调整 `frontend/vite.config.ts`。

### 3. 知识库

将 Markdown 文件放在 `backend/data/kb/`。后端启动时会尝试预热知识库，空集合首次加载时会导入文档并保存到 `backend/data/chroma/`。当前实现仅在集合为空时导入，修改文档后需自行重建该本地集合。重建前请备份需要保留的数据。

## 目录结构

```text
Lab_book/
├── backend/
│   ├── app/
│   │   ├── api/          # HTTP 与 SSE 接口
│   │   ├── models/       # SQLAlchemy 模型
│   │   ├── schemas/      # Pydantic 数据结构
│   │   ├── service/      # 业务、智能体工具与知识检索
│   │   └── main.py       # 应用入口
│   ├── data/kb/          # Markdown 知识文档
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api/         # 接口封装
│       ├── views/       # 页面
│       ├── stores/      # Pinia 状态
│       └── router/      # 路由
└── docs/images/         # 架构图与演示素材
```

## 配置与隐私

请勿提交 `.env`、API Key、数据库密码或 JWT 密钥。上传文件、本地向量库和依赖目录已在 Git 忽略规则中排除。演示截图中的账号区域已遮挡。部署到公网前还需检查权限控制、跨域设置和密钥管理。

