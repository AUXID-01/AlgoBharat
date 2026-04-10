import httpx
import json

def test_analyze():
    # Calling the port 8001 backend where we are capturing logs to audit_backend.log
    url = "http://localhost:8001/analyze"
    payload = {
        "user_id": "audit_researcher",
        "query": "Predict RELIANCE stock for 30 days and provide detailed premium analysis."
    }
    print(f"Calling secondary backend for audit analysis: {url}")
    try:
        response = httpx.post(url, json=payload, timeout=60.0)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_analyze()
