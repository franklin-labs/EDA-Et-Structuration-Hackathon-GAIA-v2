import requests
import json

url = "http://localhost:8000/chat"
payload = {
    "message": "donne moi l'actualité agricole du moment sur les aides PAC",
    "context": {"is_first_message": True}   
}

try:
    response = requests.post(url, json=payload)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
except Exception as e:
    print(f"Error: {e}")
