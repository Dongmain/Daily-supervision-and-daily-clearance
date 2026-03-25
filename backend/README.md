# Agent Demo Platform Backend

## Run

### Windows

```powershell
cd .\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### macOS / Linux

```bash
cd ./backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Notes

- 配置文件会按代码文件位置自动定位到 `backend/.env`，不依赖当前终端目录。
- 默认从 `backend/.env` 读取 MiniMax / Qwen 配置。
- `MiniMax` 走 OpenAI 兼容文本接口，适合任务拆解和复盘生成。
- 上传战略图片时，若选择 `Qwen`，可以走图像理解；若选择 `MiniMax`，当前 demo 会回退到内置战略样例。
- 如果项目被复制或改名，不要复用旧的 `backend/.venv`；请删除后重新创建，否则可能出现 `bad interpreter` 或 Windows launcher 路径错误。
