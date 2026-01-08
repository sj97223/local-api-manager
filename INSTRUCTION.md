# Deployment & Technical Instructions

This document covers how to deploy the Unified AI API Gateway as a background service and important technical details.

## Security Warning ⚠️

**This tool is designed for LOCAL USE.**

-   **HTTP Only:** By default, the server runs on HTTP. Do not expose this port directly to the public internet.
-   **Encryption:** API keys are encrypted in the database (`local_ai_gateway.db`) using a key derived from the `MASTER_PASSWORD`.
-   **Production:** If you must expose this to the internet, you **MUST** run it behind a Reverse Proxy (Nginx/Caddy) with SSL/TLS termination and strict firewall rules.

## Environment Variables

| Variable | Description | Default |
| :--- | :--- | :--- |
| `MASTER_PASSWORD` | Used to derive the AES encryption key for the database. **Set this to a strong secret in production.** | `local_gateway_default_secret` |
| `PORT` | The port the server listens on. | `8000` |
| `HOST` | The host interface to bind to. | `0.0.0.0` |

## Deployment Options

### Option 1: Systemd Service (Linux)

Create a service file at `/etc/systemd/system/ai-gateway.service`:

```ini
[Unit]
Description=Unified AI API Gateway
After=network.target

[Service]
User=your_user
WorkingDirectory=/path/to/unified-ai-gateway
ExecStart=/path/to/venv/bin/python main.py
Environment="MASTER_PASSWORD=your_secure_random_string_here"
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable ai-gateway
sudo systemctl start ai-gateway
```

### Option 2: Docker (Recommended)

You can run the gateway using Docker. This ensures all dependencies are isolated.

#### A. Using Docker Compose (Simplest)

We have included a `docker-compose.yml` configured to run on port **3050** (as requested).

1.  Edit `docker-compose.yml` to set your `MASTER_PASSWORD`.
2.  Run:
    ```bash
    docker-compose up -d
    ```
3.  Access the dashboard at: `http://localhost:3050`

#### B. Using Docker CLI

If you prefer the command line or want to map a custom port manually:

1.  **Build the image:**
    ```bash
    docker build -t ai-gateway .
    ```

2.  **Run with Port Mapping:**
    To map host port **3050** to container port **8000**:
    ```bash
    docker run -d \
      --name ai-gateway \
      -p 3050:8000 \
      -e MASTER_PASSWORD="your_secure_password" \
      -v $(pwd)/local_ai_gateway.db:/app/local_ai_gateway.db \
      ai-gateway
    ```

### Accessing the API

Once running on port 3050:
-   **Dashboard:** `http://localhost:3050`
-   **API Endpoint:** `http://localhost:3050/v1/chat/completions`

## Troubleshooting

### 1. Connection Refused / 404 Not Found
-   **Cause:** The external app is using the wrong Base URL.
-   **Fix:** Ensure the app is pointing to `http://localhost:8000/v1` (some apps need `/v1` at the end, some don't).
-   **Fix:** Check if the `model` parameter matches your **Alias** exactly.

### 2. "Invalid API Key" Error
-   **Cause:** You are using the *Provider's* raw API key instead of the *Gateway's* local key.
-   **Fix:** Use the `sk-local-...` key generated in the Dashboard -> Local Keys tab.

### 3. Database Errors / Missing Columns
-   **Cause:** Schema mismatch after an update.
-   **Fix:** Stop the server, delete `local_ai_gateway.db`, and restart. The database will be re-initialized automatically.

### 4. 502 Bad Gateway (Upstream Error)
-   **Cause:** The upstream provider (e.g., Gemini) is rejecting the request.
-   **Fix:** Go to the Dashboard, edit the provider, and click **"Test Connection"**. Check if your raw API key is valid and has quota.
