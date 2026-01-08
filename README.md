# Unified AI API Gateway

**Unified AI API Gateway** is a locally hosted, privacy-focused middleware that allows you to manage multiple LLM providers (Gemini, DeepSeek, OpenAI, etc.) through a single, OpenAI-compatible interface.

## Features

-   **Multi-Provider Support:** Manage Gemini, DeepSeek, SiliconFlow, and OpenAI keys in one place.
-   **OpenAI Compatibility:** Exposes a standard `/v1/chat/completions` endpoint that works with any OpenAI-compatible client (NextChat, Cursor, VS Code, etc.).
-   **Privacy First:** Your keys are stored locally, encrypted with AES-128.
-   **User Isolation:** Multi-user support with isolated provider configurations and access keys.
-   **Request Translation:** Automatically handles provider-specific quirks (e.g., Gemini Native API vs OpenAI format).
-   **Response Normalization:** Ensures all outputs are standard OpenAI JSON, regardless of the upstream provider.
-   **Batch Operations:** Bulk import/export providers via CSV.
-   **Health Monitoring:** Real-time "Alive/Dead" status tracking for all upstream connections.
-   **Docker Ready:** One-click deployment with Docker Compose.

## Quick Start

### Option A: Docker (Recommended)

Run with **Docker Compose** (pre-configured for port 3050):

```bash
# 1. Start the service
docker-compose up -d

# 2. Access Dashboard
# http://localhost:3050
```

## Docker 部署

### 系统要求
- Docker ≥ 24
- Docker Compose v2
- 运行主机需开放 Host 端口 3050（可自定义）

### 安装步骤
1. 克隆项目并进入目录
   ```bash
   git clone https://github.com/your-repo/unified-ai-gateway.git
   cd unified-ai-gateway
   ```
2. 设置环境变量（可通过 docker-compose.yml）
   - MASTER_PASSWORD：用于安全管理器初始化
   - HOST：容器监听地址（默认 0.0.0.0）
   - PORT：服务端口（默认 8000，外部映射到 3050）
3. 构建并启动
   ```bash
   docker-compose up -d --build
   ```
4. 访问服务
   - Dashboard: http://localhost:3050
   - API: http://localhost:3050/v1/chat/completions
   - 健康检查: http://localhost:3050/health

### 配置说明
- 网络：docker-compose 使用 bridge 网络 gateway-net
- 数据卷：将 SQLite 数据库 local_ai_gateway.db 挂载到容器 /app/local_ai_gateway.db 以持久化
- 健康检查：容器定期访问 /health 接口以检查服务存活
- 时区：默认 Asia/Shanghai，可自行调整 TZ
- 安全密钥：通过环境变量 SECRET_KEY 设置 JWT 加密密钥（不要提交到仓库）

### 常用命令
```bash
# 构建镜像
docker-compose build

# 启动服务（后台）
docker-compose up -d

# 查看日志
docker-compose logs -f

# 查看健康状态
docker inspect local-ai-gateway --format '{{json .State.Health}}' | jq

# 停止并移除容器
docker-compose down
```

### API Manager 使用说明
- 本项目提供 OpenAI 兼容的 /v1/chat/completions 接口，可直接用于 API Manager/SDK。
- 每位用户可在“Local Keys”标签页生成 sk-local- 开头的本地访问令牌作为 OpenAI API Key。
- 模型名称使用 Provider 页面配置的 Alias。
- 示例：
  ```bash
  curl http://localhost:3050/v1/chat/completions \
    -H "Authorization: Bearer sk-local-..." \
    -H "Content-Type: application/json" \
    -d '{
      "model": "my-gemini",
      "messages": [{"role": "user", "content": "Hello!"}]
    }'
  ```

### Swagger/OpenAPI
- Swagger UI（交互式文档）：http://localhost:3050/docs
- OpenAPI JSON：http://localhost:3050/openapi.json
- 建议在 API Manager 中直接导入 OpenAPI JSON 进行接口管理与测试。

### 验证流程
1. 本地构建与运行
   ```bash
   docker-compose up -d --build
   curl http://localhost:3050/health
   ```
2. 基本功能测试
   - 登录页面可访问并注册/登录
   - Provider 管理可添加/刷新/导入导出
   - Local Keys 可生成并复制使用
   - Playground 能够通过本地 key 与模型 alias 发起请求
3. 跨浏览器验证
   - Chrome/Edge/Firefox 打开 Dashboard 与 Playground，验证交互一致
4. 文档检查
   - 检查 README Docker 部署章节内容是否完整

## GitHub 推送流程
- .gitignore 建议包含：
  ```
  __pycache__/
  *.log
  .env
  local_ai_gateway.db
  .trae/
  ```
- 提交信息示例：
  ```
  chore(docker): add healthcheck, compose network/volume; update README
  ```
- 推送到主分支或功能分支：
  ```bash
  git checkout -b feat/docker-deploy
  git add -A
  git commit -m "chore(docker): add healthcheck, compose network/volume; update README"
  git push origin feat/docker-deploy
  ```

### Option B: Local Python Setup

1.  **Clone & Install:**
    ```bash
    git clone https://github.com/your-repo/unified-ai-gateway.git
    cd unified-ai-gateway
    pip install -r requirements.txt
    ```

2.  **Run:**
    ```bash
    # Starts on http://0.0.0.0:8000
    python main.py
    ```

## User Guide

### Step 1: Initial Setup & Login
1.  On first access, you will be redirected to the **Login** page.
2.  Click **"Register"** to create a new admin account.
3.  Log in with your new credentials.

### Step 2: Add a Provider
1.  Go to the **"Provider Management"** tab.
2.  Click **"Add New Provider"**.
3.  Fill in the details:
    -   **Alias:** A friendly name (e.g., `gpt-4-turbo`, `my-gemini`). This is what you will use in your client apps as the "Model Name".
    -   **Platform:** Select the provider (e.g., Gemini, DeepSeek).
    -   **Base URL:** The provider's API endpoint (auto-filled for known platforms).
    -   **API Key:** Your actual API key from the provider (stored encrypted).
    -   **Real Model Name:** The actual model ID (e.g., `gemini-1.5-flash`, `deepseek-chat`).
4.  Click **"Save Provider"**. You can test the connection immediately.

### Step 3: Generate a Local Key
1.  Go to the **"Local Keys"** tab.
2.  Click **"Generate New Key"**.
3.  Give it a name (e.g., "Cursor IDE").
4.  Copy the generated key (starts with `sk-local-...`). This acts as your personal "OpenAI API Key" for this gateway.

### Step 4: Batch Operations (Import/Export)
1.  Go to the **"Batch Operations"** tab.
2.  **Import:** Download the template, fill it with your keys (OpenAI, Gemini, etc.), and drag-and-drop the CSV to bulk add them.
3.  **Export:** Click "Export CSV" to backup your configuration (keys are decrypted for backup purposes).

### Step 5: Integration Guide (Example)

To use this gateway with an external app (e.g., **Chatbox**, **NextChat**, or **VS Code**):

1.  **API Host / Base URL:** `http://localhost:3050` (Docker) or `http://localhost:8000` (Python).
2.  **API Key:** Your `sk-local-...` key.
3.  **Model:** Use the **Alias** you defined (e.g., `my-gemini`).

#### Configuration Example (JSON):
```json
{
  "openai_api_base": "http://127.0.0.1:3050/v1",
  "openai_api_key": "sk-local-abc123...",
  "model": "my-gemini"
}
```

#### cURL Example:
```bash
curl http://localhost:3050/v1/chat/completions \
  -H "Authorization: Bearer sk-local-..." \
  -H "Content-Type: application/json" \
  -d '{
    "model": "my-gemini",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```
