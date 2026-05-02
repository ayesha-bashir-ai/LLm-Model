"""
Complete system test for Courage Is Calling Chatbot
"""
import requests
import time

BASE_URL = "http://localhost:8000"
UI_URL = "http://localhost:7860"

print("=" * 60)
print("🧪 Testing Courage Is Calling Chatbot")
print("=" * 60)

# 1. Health check
print("\n1. Testing Health Endpoint...")
try:
    r = requests.get(f"{BASE_URL}/health")
    print("   ✅ Health:", r.status_code)
    print("   ", r.json())
except Exception as e:
    print("   ❌ Error:", e)

# 2. Chat test
print("\n2. Testing Chat Endpoint...")
questions = [
    "What is courage?",
    "How to overcome fear?",
]

for q in questions:
    try:
        r = requests.post(
            f"{BASE_URL}/chat",
            json={"message": q, "session_id": None}
        )
        print(f"   Q: {q}")
        print(f"   A: {r.json().get('response','')[:100]}")
        time.sleep(1)
    except Exception as e:
        print("   ❌ Error:", e)

# 3. UI check
print("\n3. Checking UI...")
try:
    r = requests.get(UI_URL, timeout=5)
    print("   ✅ UI running:", r.status_code)
    print("   Open:", UI_URL)
except Exception as e:
    print("   ⚠️ UI not running or blocked:", e)

print("\n✅ Test complete")