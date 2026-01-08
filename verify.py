from fastapi.testclient import TestClient
from main import app
from models import Platform
import os

# Ensure DB is initialized for the test
from database import init_db

def test_flow():
    with TestClient(app) as client:
        # 1. Create Provider
        print("Testing Create Provider...")
        response = client.post(
            "/api/providers",
            json={
                "alias_name": "gpt-4-test",
                "platform": "OpenAI",
                "base_url": "https://api.openai.com/v1",
                "api_key": "sk-dummy-key",
                "real_model_name": "gpt-4"
            }
        )
        if response.status_code != 200:
            print(f"Failed to create provider: {response.text}")
        else:
            print("Provider created:", response.json())

        # 2. List Providers
        print("\nTesting List Providers...")
        response = client.get("/api/providers")
        providers = response.json()
        print("Providers:", providers)
        if len(providers) > 0:
            # Check that api_key is not in the response
            if "api_key" in providers[0]:
                 print("WARNING: api_key leaked in response!")
            else:
                 print("Success: api_key is masked/excluded.")

        # 3. Create Local Key
        print("\nTesting Create Local Key...")
        response = client.post("/api/keys", json={"name": "test-key"})
        if response.status_code != 200:
            print(f"Failed to create key: {response.text}")
            return
        key_data = response.json()
        print("Local Key created:", key_data)
        local_key = key_data["key_string"]

        # 4. Test Gateway (Expect failure due to dummy key, but correct routing)
        print("\nTesting Gateway Proxy...")
        response = client.post(
            "/v1/chat/completions",
            headers={"Authorization": f"Bearer {local_key}"},
            json={
                "model": "gpt-4-test",
                "messages": [{"role": "user", "content": "Hello"}]
            }
        )
        
        print(f"Gateway Response Status: {response.status_code}")
        try:
            print(f"Gateway Response Body: {response.json()}")
        except:
            print(f"Gateway Response Body (text): {response.text}")

if __name__ == "__main__":
    # Clean up old db if exists to start fresh
    if os.path.exists("local_ai_gateway.db"):
        os.remove("local_ai_gateway.db")
    test_flow()
