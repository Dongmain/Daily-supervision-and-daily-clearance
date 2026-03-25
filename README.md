# 智能体平台 Demo

基于 `FastAPI + LangGraph + LangChain + React` 的前后端分离演示项目，围绕“招聘经理”岗位展示三条智能体业务链路：

- 战略导入与日任务生成
- 自然语言复盘与智能验证
- 多因子算分价值看板

## 技术栈

- 后端：Python 3.9、FastAPI、LangGraph、LangChain、OpenAI Compatible API
- 前端：React、TypeScript、Vite、React Router
- 模型：可以支持 `MiniMax` 与 `Qwen`，统一走后端模型适配层

## 目录结构

```text
meirirenwu
├── backend
│   ├── app
│   ├── uploads
│   ├── .env
│   └── requirements.txt
├── frontend
│   ├── src
│   └── package.json
├── scripts
│   └── windows
│       ├── start_backend.bat
│       ├── start_frontend.bat
│       ├── start_demo.bat
│       ├── start_backend.ps1
│       ├── start_frontend.ps1
│       └── start_demo.ps1
├── .vscode
│   └── tasks.json
└── README.md
```

## 环境要求

- Python `3.9+`
- Node.js `18+`
- npm `9+`

建议：

- Windows 优先使用 `Python 3.10+`
- VS Code 终端优先使用 `PowerShell`

## 启动方式

### Windows 一键启动

项目已新增 Windows 友好的脚本：

- `scripts\windows\start_backend.bat`
- `scripts\windows\start_frontend.bat`
- `scripts\windows\start_demo.bat`
- `scripts\windows\start_backend.ps1`
- `scripts\windows\start_frontend.ps1`
- `scripts\windows\start_demo.ps1`

最简单的方式：

```powershell
cd D:\path\to\meirirenwu
powershell -ExecutionPolicy Bypass -File .\scripts\windows\start_demo.ps1
```

或者双击：

```text
scripts\windows\start_demo.bat
```

这会分别拉起：

- 后端 `http://localhost:8000`
- 前端 `http://localhost:5173`

脚本行为：

- 首次运行会自动创建 `backend\.venv`
- 如依赖已存在，会跳过重复安装
- 后端和前端会在独立窗口中启动

### Windows 手动启动

#### 1. 启动后端

```powershell
cd D:\path\to\meirirenwu\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. 启动前端

```powershell
cd D:\path\to\meirirenwu\frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

前端默认地址：`http://localhost:5173`

后端默认地址：`http://localhost:8000`

### macOS / Linux 启动

#### 1. 启动后端

```bash
cd ./backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. 启动前端

```bash
cd ./frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

## VS Code 使用

Windows 下已补好任务文件 `.vscode/tasks.json`。

如果当前 PowerShell 拒绝执行本地脚本，可以先在当前窗口执行：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

在 VS Code 中：

1. 打开命令面板 `Ctrl + Shift + P`
2. 搜索 `Tasks: Run Task`
3. 运行以下任一任务：
4. `Windows: Start Backend`
5. `Windows: Start Frontend`
6. `Windows: Start Demo`

其中 `Windows: Start Demo` 会直接启动两个独立 PowerShell 窗口。

Unix / macOS 任务：

- `Unix: Start Backend`
- `Unix: Start Frontend`

这两项会使用相对路径进入 `backend/` 和 `frontend/`，不依赖你从哪个目录打开 VS Code。

## 模型配置(未完成)

后端配置文件位于：

- `backend/.env`
- `backend/.env.example`

前端开发环境可选配置位于：

- `frontend/.env.example`

当前已预置 `MiniMax` API Key，并默认使用 `MiniMax-M2.5`。

路径与地址策略：

- 后端会自动按文件位置定位 `backend/.env`，不依赖你从哪个目录启动
- Vite 配置文件会按自身文件位置加载前端环境变量，不依赖当前终端目录
- 前端默认请求相对路径 `/api`
- Vite 开发服务器会把 `/api` 代理到 `http://127.0.0.1:8000`
- 如需自定义后端地址，可在前端环境变量中设置 `VITE_BACKEND_PROXY_TARGET`

如果你要切换到 `Qwen`，只需要在 `backend/.env` 中补充：

```env
QWEN_API_KEY=你的QwenKey
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen-plus
QWEN_VISION_MODEL=qwen-vl-ocr-latest
```

## 常见问题

### 项目复制或改名后，`.venv` 失效

如果你把项目从一个目录复制到另一个目录，例如：

- 从 `meirirenwu` 复制到 `meirirenwu2.0`

旧虚拟环境里的 `pip`、`uvicorn`、激活脚本可能还指向旧路径。常见报错包括：

- macOS / Linux: `bad interpreter`
- Windows: `Fatal error in launcher`、脚本仍指向旧目录、激活后依赖不可用

处理原则：

- 不要继续复用旧的 `backend/.venv`
- 删除后重新创建虚拟环境
- 启动时优先使用 `python -m pip` 和 `python -m uvicorn`

macOS / Linux 处理方式：

```bash
deactivate 2>/dev/null || true
cd ./backend
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Windows PowerShell 处理方式：

```powershell
Set-Location .\backend
if (Test-Path .venv) { Remove-Item -Recurse -Force .venv }
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

如果前端也是复制过来的，并且出现依赖异常或启动异常，也建议重装前端依赖：

macOS / Linux：

```bash
cd ./frontend
rm -rf node_modules
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

Windows PowerShell：

```powershell
Set-Location .\frontend
if (Test-Path node_modules) { Remove-Item -Recurse -Force node_modules }
npm install
npm run dev -- --host 0.0.0.0 --port 5173
换成
npx vite --host 0.0.0.0 --port 5173
```

## 页面说明

### 1. 首页

展示三条业务链路入口，可跳转到各独立页面。

### 2. 任务生成页

- 上传战略文件
- 选择 `MiniMax / Qwen / Mock`
- 调用 LangGraph 工作流生成标准化任务表

说明：

- `Qwen` 可处理战略图片输入
- `MiniMax` 当前 demo 主要走文本能力；当上传图片时会自动回退到内置战略样例，保证演示可继续

### 3. 复盘校验页

- 填写自然语言汇报
- 上传多附件
- 系统根据任务语义和文件名进行凭证校验，并输出阻断或通过结果

### 4. 价值看板页

- 根据复盘结果自动计算单任务分值
- 自动生成员工当日排行

## 演示建议顺序

1. 先进入“任务生成”页生成李明今日任务
2. 再进入“复盘校验”页测试缺附件阻断场景
3. 补全《面试评价表》后再次提交
4. 最后进入“价值看板”页查看 `206` 分结果
